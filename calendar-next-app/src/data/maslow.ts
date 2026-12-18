import definitions from './lenses/maslow_needs.json';
import { slugifyTag } from './sectors';
import type { CalEvent } from './types';

type Vector = Map<string, number>;

function terms(text: string): string[] {
  return text.toLowerCase()
    .replace(/https?:\/\/\S+|<[^>]*>/g, ' ')
    .match(/\p{L}{2,}/gu)
    ?.map(word => word.replace(/ies$/, 'y').replace(/([^s])s$/, '$1')) ?? [];
}

const profiles = definitions.categories.filter(category => category.terms.length > 0)
  .map(category => ({
    id: slugifyTag(category.label),
    features: category.terms.map(phrase => terms(phrase).join(' ')),
  }));
const OTHER = slugifyTag(definitions.categories.find(category => category.terms.length === 0)!.label);
const vocabulary = new Set(profiles.flatMap(profile => profile.features));

function frequencies(words: string[], vector: Vector, weight: number) {
  for (let i = 0; i < words.length; i++) {
    for (let size = 1; size <= 3 && i + size <= words.length; size++) {
      const feature = words.slice(i, i + size).join(' ');
      if (vocabulary.has(feature)) vector.set(feature, (vector.get(feature) ?? 0) + weight);
    }
  }
}

function tfidf(counts: Vector, idf: Vector): Vector {
  const weights = new Map([...counts].map(([term, count]) => [
    term, (1 + Math.log(count)) * (idf.get(term) ?? 1),
  ]));
  const norm = Math.hypot(...weights.values());
  for (const [term, weight] of weights) weights.set(term, weight / norm);
  return weights;
}

const byCorpus = new WeakMap<readonly CalEvent[], ReadonlyMap<string, readonly string[]>>();

/** Learn feature rarity from the city's entire feed and score only event text. */
export function maslowCategories(events: readonly CalEvent[]): ReadonlyMap<string, readonly string[]> {
  const cached = byCorpus.get(events);
  if (cached) return cached;

  const documents = new Map<string, Vector>();
  const documentByEvent = new Map<string, string>();
  const df: Vector = new Map();
  for (const event of events) {
    const title = terms(event.title);
    const description = terms(event.descriptionMd).slice(0, 180);
    const key = `${title.join(' ')}\n${description.join(' ')}`;
    documentByEvent.set(event.key, key);
    if (documents.has(key)) continue;
    const counts: Vector = new Map();
    frequencies(title, counts, 2);
    frequencies(description, counts, 1);
    documents.set(key, counts);
    for (const term of counts.keys()) df.set(term, (df.get(term) ?? 0) + 1);
  }

  const idf: Vector = new Map([...vocabulary].map(term => [
    term, Math.log((1 + documents.size) / (1 + (df.get(term) ?? 0))) + 1,
  ]));
  const vectors = profiles.map(profile => ({
    id: profile.id,
    vector: tfidf(new Map(profile.features.filter(term => df.has(term)).map(term => [term, 1])), idf),
  }));

  const categoriesByDocument = new Map<string, string[]>();
  for (const [key, counts] of documents) {
    const vector = tfidf(counts, idf);
    const scored = vectors.map(profile => {
      let similarity = 0;
      for (const [term, weight] of profile.vector) similarity += weight * (vector.get(term) ?? 0);
      return { id: profile.id, similarity };
    }).sort((a, b) => b.similarity - a.similarity);
    const threshold = Math.max(0.10, (scored[0]?.similarity ?? 0) * 0.7);
    const matches = scored.filter(score => score.similarity >= threshold).map(score => score.id);
    categoriesByDocument.set(key, matches.length ? matches : [OTHER]);
  }

  const results = new Map([...documentByEvent].map(([eventKey, key]) => [
    eventKey, categoriesByDocument.get(key)!,
  ]));
  byCorpus.set(events, results);
  return results;
}
