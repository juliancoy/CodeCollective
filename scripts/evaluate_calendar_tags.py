"""Evaluate Play, Art and Music with series-disjoint, out-of-fold predictions."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.model_selection import GroupKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MultiLabelBinarizer

from calendar_classification import classify_event
from scripts.discover_calendar_topics import URL

LABELS = ('Play', 'Art', 'Music')
FIXTURE = Path(__file__).resolve().parents[1] / 'tests/calendar/topic_benchmark.json'
SKATING_GROUPS = {'ice-skating', 'roller-skating', 'santa-skating'}
HYPOTHESES = (
    'A main activity at this event is playing games, playing sports, or taking part in recreation.',
    'A main activity at this event is creating, learning about, or viewing visual art or crafts.',
    'A main activity at this event is performing, making, learning about, or listening to music.',
)


def zero_shot_probabilities(text, model_name):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name).eval()
    labels = {label.casefold(): index for index, label in model.config.id2label.items()}
    scores = []
    with torch.inference_mode():
        for start in range(0, len(text), 8):
            batch = text[start:start + 8]
            inputs = tokenizer(
                [event for event in batch for _ in HYPOTHESES],
                list(HYPOTHESES) * len(batch),
                padding=True, truncation='only_first', max_length=256, return_tensors='pt',
            )
            logits = model(**inputs).logits
            pair = logits[:, [labels['contradiction'], labels['entailment']]]
            scores.extend(pair.softmax(dim=1)[:, 1].tolist())
    return np.array(scores).reshape(len(text), len(LABELS))


def out_of_fold_probabilities(features, expected, groups, *, vectorize=False):
    probabilities = np.zeros(expected.shape)
    for train, test in GroupKFold(n_splits=5).split(features, expected, groups):
        classifier = OneVsRestClassifier(LogisticRegression(class_weight='balanced', max_iter=1000))
        model = make_pipeline(
            TfidfVectorizer(stop_words='english', ngram_range=(1, 2), sublinear_tf=True),
            classifier,
        ) if vectorize else classifier
        model.fit(features[train], expected[train])
        probabilities[test] = model.predict_proba(features[test])
    return probabilities


def evaluate(rows, embedding_model=None, nli_model=None):
    labels = MultiLabelBinarizer(classes=LABELS)
    expected = labels.fit_transform(row['labels'] for row in rows)
    rules = labels.transform([set(classify_event(row)) & set(LABELS) for row in rows])
    text = np.array([
        URL.sub(' ', f"{row['name']}. {row['name']}. {row['description']}") for row in rows
    ])
    event_text = [URL.sub(' ', f"{row['name']}. {row['description']}") for row in rows]
    groups = np.array([row['group'] for row in rows])
    skating = np.isin(groups, list(SKATING_GROUPS))
    print(f'{len(rows)} events, city counts: {dict(Counter(row["city"] for row in rows))}', flush=True)

    embeddings = None
    if embedding_model:
        from sentence_transformers import SentenceTransformer

        embeddings = SentenceTransformer(embedding_model, device='cpu').encode(
            event_text, normalize_embeddings=True, show_progress_bar=False,
        )
    zero_shot = zero_shot_probabilities(event_text, nli_model) if nli_model else None
    for split, fold_groups in (
        ('Series holdout', groups),
        ('All skating held out together', np.where(skating, 'all-skating', groups)),
    ):
        print(f'\n{split}: {len(set(fold_groups))} groups, 5 folds')
        score_sets = {'TF-IDF': out_of_fold_probabilities(text, expected, fold_groups, vectorize=True)}
        if embeddings is not None:
            score_sets['MiniLM embeddings'] = out_of_fold_probabilities(embeddings, expected, fold_groups)
        if zero_shot is not None:
            score_sets['Zero-shot NLI'] = zero_shot

        print('Model                       Tag      Precision  Recall    F1  Support')
        predictions = {'Rules': rules}
        for name, scores in score_sets.items():
            predictions[name] = scores >= 0.5
            predictions[f'Rules + {name}'] = rules | (scores >= 0.65)
        for name, predicted in predictions.items():
            precision, recall, f1, support = precision_recall_fscore_support(expected, predicted, zero_division=0)
            for label, p, r, f, n in zip(LABELS, precision, recall, f1, support):
                print(f'{name:<27} {label:<8} {p:>8.2f} {r:>7.2f} {f:>5.2f} {n:>8}')
            fp = int((predicted[:, 0] & (expected[:, 0] == 0)).sum())
            print(f'{name:<27} macro F1 {np.mean(f1):.3f}; '
                  f'skating {predicted[skating, 0].sum()}/{skating.sum()}; Play false positives {fp}')

        print('\nSkating predictions:')
        for index in np.flatnonzero(skating):
            hits = ', '.join(name for name, predicted in predictions.items() if predicted[index, 0])
            print(f'  {rows[index]["name"]}: {hits or "none"}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--embedding-model', help='Sentence Transformers model name or path')
    parser.add_argument('--nli-model', help='Hugging Face NLI classifier with entailment and contradiction labels')
    args = parser.parse_args()
    evaluate(json.loads(FIXTURE.read_text(encoding='utf-8')), args.embedding_model, args.nli_model)
