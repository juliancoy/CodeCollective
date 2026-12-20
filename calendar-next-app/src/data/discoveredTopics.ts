import model from './lenses/discovered_topics.json';
import type { CalEvent } from './types';

export type TopicLensId = 'tfidf_topics' | 'acure_topics';

const colors = ['#2563eb', '#963f44', '#377450', '#6c469f', '#976118', '#147988'] as const;
export const topicCategories = [
  ...model.topics.map((topic, i) => ({
    id: topic.id, label: topic.label, color: colors[i % colors.length] ?? colors[0], slugs: new Set<string>(),
  })),
  { id: 'unassigned', label: 'Unassigned', color: '#64748b', slugs: new Set<string>() },
];

const vocabulary = new Map(model.vocabulary.map((term, i) => [term, i]));
const stopWords = new Set(model.stop_words);
const topics = model.topics.map(topic => {
  const center = new Map(topic.center.map(([index, value]) => [index!, value!] as const));
  const terms = topic.terms.map(term => vocabulary.get(term)!);
  return {
    id: topic.id,
    center,
    normSquared: [...center.values()].reduce((sum, value) => sum + value ** 2, 0),
    terms: terms.map(index => [index, center.get(index) ?? 0] as const),
  };
});

function wordCounts(text: string): Map<number, number> {
  const words = (text.replace(/https?:\/\/\S+|<[^>]*>/gi, ' ').toLowerCase().match(/(?<![\p{L}\p{N}_])\p{L}{2,}(?![\p{L}\p{N}_])/gu) ?? [])
    .filter(word => !stopWords.has(word));
  const counts = new Map<number, number>();
  words.forEach((word, i) => {
    for (const term of [word, `${word} ${words[i + 1] ?? ''}`]) {
      const index = vocabulary.get(term);
      if (index !== undefined) counts.set(index, (counts.get(index) ?? 0) + 1);
    }
  });
  return counts;
}

export function discoveredCategories(event: CalEvent, lens: TopicLensId): string[] {
  const description = event.descriptionMd.trim().split(/\s+/).slice(0, 120).join(' ');
  const counts = wordCounts(`${event.title}. ${event.title}. ${description}`);
  if (!counts.size) return ['unassigned'];

  if (lens === 'acure_topics') {
    // The topic signatures are learned from the corpus. Each distinct matching
    // term contributes once, weighted by its prominence in that topic.
    const matches = topics.map(topic => {
      const total = topic.terms.reduce((sum, [, weight]) => sum + weight, 0);
      const present = topic.terms.reduce((sum, [index, weight]) => sum + (counts.has(index) ? weight : 0), 0);
      return { id: topic.id, score: total ? present / total : 0 };
    });
    const best = Math.max(...matches.map(match => match.score));
    return best < 0.25 ? ['unassigned'] : matches
      .filter(match => match.score >= Math.max(0.25, best * 0.75))
      .map(match => match.id);
  }

  const features = [...counts].map(([index, count]) =>
    [index, (1 + Math.log(count)) * model.idf[index]!] as const,
  );
  const norm = Math.sqrt(features.reduce((sum, [, value]) => sum + value ** 2, 0));
  let best = 'unassigned';
  let bestDistance = Infinity;
  for (const topic of topics) {
    const dot = features.reduce((sum, [index, value]) => sum + value * (topic.center.get(index) ?? 0), 0);
    const distance = topic.normSquared - 2 * dot / norm;
    if (distance < bestDistance) {
      best = topic.id;
      bestDistance = distance;
    }
  }
  return [best];
}
