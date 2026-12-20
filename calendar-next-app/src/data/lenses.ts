import communitySectors from '../../../data/category_maps/community_sectors.json';
import maslowNeeds from './lenses/maslow_needs.json';
import techOnly from '../../../data/category_maps/tech_only.json';
import { topicCategories } from './discoveredTopics';
import { slugifyTag } from './sectors';
import type { CalEvent, LensId } from './types';

/**
 * Alternative lenses stay data-driven: they re-group the same events
 * under different headings, so the rail shows colored dots rather than the
 * sector icon set.
 */
type RawLens = {
  id: string;
  label: string;
  categories: Array<{ label: string; color: string; text_color: string; matches?: string[] }>;
};

export type LensCategory = {
  /** Slug of the label, used in the URL. */
  id: string;
  label: string;
  color: string;
  slugs: Set<string>;
};

export type Lens = {
  id: LensId;
  label: string;
  categories: LensCategory[];
};

function toLens(raw: RawLens): Lens {
  return {
    id: raw.id as LensId,
    label: raw.label,
    categories: raw.categories.map((c) => ({
      id: slugifyTag(c.label),
      label: c.label,
      color: c.color,
      slugs: new Set(c.matches?.map(slugifyTag)),
    })),
  };
}

export const LENSES: Record<LensId, Lens> = {
  community_sectors: toLens(communitySectors as RawLens),
  maslow_needs: toLens(maslowNeeds as RawLens),
  tech_only: toLens(techOnly as RawLens),
  tfidf_topics: { id: 'tfidf_topics', label: 'TF-IDF topics', categories: topicCategories },
  acure_topics: { id: 'acure_topics', label: 'aCURE-style topics', categories: topicCategories },
};

export const LENS_LABEL: Record<LensId, string> = {
  community_sectors: 'Community sectors',
  maslow_needs: 'Maslow needs',
  tech_only: 'Tech meetups',
  tfidf_topics: 'TF-IDF topics',
  acure_topics: 'aCURE-style topics',
};

export function isLensId(v: unknown): v is LensId {
  return typeof v === 'string' && Object.hasOwn(LENSES, v);
}

/** Keep the broad tech category for listings with actual technical subject matter. */
export function techCategories(event: CalEvent): string[] {
  const tags = event.tags.map(slugifyTag);
  const tagged = LENSES.tech_only.categories
    .filter(category => tags.some(tag => category.slugs.has(tag)))
    .map(category => category.id);
  if (tagged.length) return tagged;

  // Feed descriptions are formatted with either Markdown or HTML.
  const text = `${event.title}. ${event.descriptionMd.slice(0, 1200)}`
    .replace(/https?:\/\/\S+|<[^>]*>/g, ' ');
  const inferred = Object.entries(TECH_TOPICS)
    .filter(([, pattern]) => pattern.test(text))
    .map(([category]) => category);
  if (/\bAI (?:accelerator|workshop|training|tools|bootcamp|GMP accelerator)\b/i.test(event.title) &&
      !inferred.includes('ai-and-ml')) inferred.unshift('ai-and-ml');
  if (inferred.length) return inferred;
  return tags.some(tag => GENERAL_TECH_TAGS.has(tag)) ? ['general-tech'] : [];
}

const GENERAL_TECH_TAGS = new Set(['technology', 'tech-skills', 'engineering', 'digital-literacy', 'it-training']);
const TECH_TOPICS: Record<string, RegExp> = {
  'ai-and-ml': /\b(?:artificial intelligence|machine learning|language models?|generative AI|AI agents?|ChatGPT)\b/i,
  'data-and-analytics': /\b(?:data analysis|data visualization|data analytics|data science|SQL|Tableau|Power BI|pivot tables?|advanced Excel)\b/i,
  cybersecurity: /\b(?:cybersecurity|information security|capture the flag competition|security operations center)\b/i,
  'cloud-and-devops': /\b(?:cloud computing|cloud infrastructure|DevOps|Kubernetes|Docker containers?|Amazon Web Services)\b/i,
  'software-development': /\b(?:software development|web development|computer programming|coding bootcamp|JavaScript|Python programming|open source software|Ruby on Rails|software engineering)\b/i,
  'design-and-product': /\b(?:UX design|user experience design|digital product design|product management|Figma workshop)\b/i,
  'crypto-and-web3': /\b(?:blockchain|Bitcoin|Ethereum|cryptocurrency|Web3)\b/i,
  'makerspace-and-robotics': /\b(?:makerspace|robotics|3D print(?:er|ing)|laser cutting|shop safety|MIG welding|CNC machining)\b/i,
  'tech-meetups': /\b(?:tech(?:nology)? meetup|tech networking|tech community meetup|technology networking|engineering and business networking)\b/i,
};
