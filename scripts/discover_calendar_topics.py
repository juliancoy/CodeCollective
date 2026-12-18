"""Explore event categories from saved feeds with TF-IDF or sentence embeddings and K-means.

Run from the repository root with python -m scripts.discover_calendar_topics.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from calendar_classification import _text

ROOT = Path(__file__).resolve().parents[1]
URL = re.compile(r"https?://\S+", re.IGNORECASE)


def series_template(text):
    return re.sub(r"\d+", "#", URL.sub(" ", text)).casefold().strip()


def discovery_report(events, categories, cluster_count, embedding_model=None, weight_series=True, probes=()):
    from sklearn.cluster import KMeans
    from sklearn.feature_extraction.text import TfidfVectorizer

    alias_index = {
        category['label']: {tag.casefold() for tag in category['matches']}
        for category in categories if category['matches']
    }
    documents = {}
    for event in events:
        title = ' '.join(_text(event.get('name') or event.get('title')).split())
        description = ' '.join(_text(event.get('description')).split()[:120])
        if not title and not description:
            continue
        key = title.casefold(), description.casefold()
        source = event.get('source_url') or event.get('source') or event.get('source_group')
        templates = tuple((source, series_template(text)) for text in (title, description) if source and text)
        _, _, tags, _ = documents.setdefault(key, (title, description, set(), templates))
        tags.update(tag.strip().casefold() for tag in (event.get('tags') or []) if isinstance(tag, str))

    rows = list(documents.values())
    if not rows:
        raise ValueError('No events with text in the selected feeds')
    vectorizer = TfidfVectorizer(
        stop_words='english', ngram_range=(1, 2), sublinear_tf=True,
        token_pattern=r"(?u)\b[^\W\d_]{2,}\b",
    )
    # Weight the title while keeping URLs, organizer fields and category tags
    # out of the training data.
    matrix = vectorizer.fit_transform(
        URL.sub(' ', f'{title}. {title}. {description}') for title, description, _, _ in rows
    )
    usable = matrix.getnnz(axis=1) > 0
    rows = [row for row, keep in zip(rows, usable) if keep]
    matrix = matrix[usable]
    if not 2 <= cluster_count <= len(rows):
        raise ValueError(f'Choose between 2 and {len(rows)} clusters for these feeds')

    counts = Counter(template for _, _, _, templates in rows for template in set(templates))
    weights = [
        1 / max((counts[template] for template in templates), default=1) if weight_series else 1
        for _, _, _, templates in rows
    ]
    text_matrix = matrix
    if embedding_model:
        from sentence_transformers import SentenceTransformer

        encoder = SentenceTransformer(embedding_model, device='cpu')
        matrix = encoder.encode(
            [URL.sub(' ', f'{title}. {description}') for title, description, _, _ in rows],
            normalize_embeddings=True,
        )
    model = KMeans(n_clusters=cluster_count, n_init=10, random_state=42).fit(matrix, sample_weight=weights)
    vocabulary = vectorizer.get_feature_names_out()
    event_categories = [
        {label for label, aliases in alias_index.items() if aliases & tags}
        for _, _, tags, _ in rows
    ]
    baseline = Counter(label for labels in event_categories for label in labels)
    probe_results = {}
    for label, pattern in probes:
        matches = Counter(int(cluster) for row, cluster in zip(rows, model.labels_) if pattern.search(row[0]))
        probe_results[label] = {
            'events': sum(matches.values()),
            'clusters': dict(matches.most_common()),
            'largest_group': max(matches.values(), default=0),
        }
    clusters = []
    for index, centroid in enumerate(model.cluster_centers_):
        members = [i for i, label in enumerate(model.labels_) if label == index]
        if not members:
            continue
        overlap = Counter(label for i in members for label in event_categories[i])
        distances = matrix[members] @ centroid
        nearest = sorted(zip(members, distances), key=lambda item: -item[1])
        examples = dict.fromkeys(rows[i][0] for i, _ in nearest if rows[i][0])
        terms = text_matrix[members].T @ [weights[i] for i in members]
        clusters.append({
            'id': index,
            'events': len(members),
            'top_terms': [vocabulary[i] for i in terms.argsort()[-8:][::-1] if terms[i] > 0],
            'representative_titles': list(examples)[:5],
            'without_existing_category': sum(not event_categories[i] for i in members),
            'category_overlap': [
                {'category': label, 'events': count,
                 'cluster_share': round(count / len(members), 3),
                 'feed_share': round(baseline[label] / len(rows), 3)}
                for label, count in sorted(overlap.items(), key=lambda item: (-item[1], item[0]))
            ],
        })
    return {
        'representation': embedding_model or 'tf-idf',
        'series_weighting': weight_series,
        'effective_event_weight': round(sum(weights), 2),
        'probes': probe_results,
        'input_events': len(events),
        'modeled_events': len(rows),
        'requested_clusters': cluster_count,
        'clusters': sorted(clusters, key=lambda cluster: (-cluster['events'], cluster['id'])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feeds', type=Path, nargs='+', help='Saved calendar JSON feeds')
    parser.add_argument('--clusters', type=int, default=12)
    parser.add_argument('--embedding-model', help='Sentence Transformers model name or local path')
    parser.add_argument('--no-series-weighting', action='store_true', help='Use equal weights for comparison')
    parser.add_argument('--probe', action='append', default=[], metavar='LABEL=REGEX',
                        help='Report clusters containing titles matching a regex')
    args = parser.parse_args()
    try:
        events = []
        for feed in args.feeds:
            rows = json.loads(feed.read_text(encoding='utf-8'))
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise ValueError(f'{feed} must contain a JSON array of event objects')
            events.extend(rows)
        categories = json.loads((ROOT / 'data/category_maps/community_sectors.json').read_text())['categories']
        probes = [(label, re.compile(pattern, re.IGNORECASE))
                  for label, pattern in (probe.split('=', 1) for probe in args.probe)]
        report = discovery_report(events, categories, args.clusters, args.embedding_model,
                                  not args.no_series_weighting, probes)
    except ModuleNotFoundError as error:
        if error.name not in ('sklearn', 'sentence_transformers'):
            raise
        parser.error('Install the optional discovery dependency with python -m pip install scikit-learn sentence-transformers')
    except (ValueError, OSError, re.error) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
