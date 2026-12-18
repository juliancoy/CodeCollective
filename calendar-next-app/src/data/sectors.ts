import communitySectors from '../../../data/category_maps/community_sectors.json';
import type { SectorId } from './types';

export type SectorDef = {
  id: SectorId;
  label: string;
  matches: string[];
};

export const SECTORS: SectorDef[] = communitySectors.categories.map(category => ({
  id: slugifyTag(category.label) as SectorId,
  label: category.label,
  matches: category.matches,
}));

/** Category-map order, used for `sectors[]` and `primarySector`. */
export const MAP_ORDER: SectorId[] = SECTORS.map((s) => s.id);

/**
 * Rail order, mission first rather than by volume. Technology is 4% of the
 * listings but it is why someone opens a calendar branded for technologists.
 */
export const RAIL_ORDER: SectorId[] = [
  'technology', 'entrepreneurship', 'play', 'makerspace', 'education', 'economics',
  'finance', 'health', 'environment', 'art', 'music', 'culture', 'government', 'politics',
  'faith', 'other',
];

export const SECTOR_LABEL: Record<SectorId, string> = Object.fromEntries(
  SECTORS.map((s) => [s.id, s.label]),
) as Record<SectorId, string>;

const rank = new Map(MAP_ORDER.map((id, i) => [id, i]));

/** Sort a set of sector ids into category-map order. */
export function inMapOrder(ids: Iterable<SectorId>): SectorId[] {
  return [...new Set(ids)].sort((a, b) => (rank.get(a) ?? 99) - (rank.get(b) ?? 99));
}

/**
 * Slugify a tag the way the current site does, so the vendored `matches`
 * keep matching: lowercase, & to and, non-alphanumerics to dashes, trim.
 */
export function slugifyTag(tag: string): string {
  return String(tag)
    .toLowerCase()
    .replace(/&/g, 'and')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

const MATCH_INDEX: Array<{ id: SectorId; slugs: Set<string> }> = SECTORS.map((s) => ({
  id: s.id,
  slugs: new Set(s.matches.map(slugifyTag)),
}));

/** Every sector a tag list maps to, in category-map order. `other` when none. */
export function sectorsForTags(tags: readonly string[]): SectorId[] {
  const slugs = tags.map(slugifyTag);
  const hit: SectorId[] = [];
  for (const entry of MATCH_INDEX) {
    if (entry.slugs.size === 0) continue;
    if (slugs.some((s) => entry.slugs.has(s))) hit.push(entry.id);
  }
  return hit.length > 0 ? hit : ['other'];
}

/** Fill gaps when the feed lacks any recognizable Community Sectors tag. */
export function sectorsForEvent(tags: readonly string[], title: string, description: string): SectorId[] {
  const tagged = sectorsForTags(tags);
  if (tagged[0] !== 'other') return tagged;
  const text = `${title}. ${description.slice(0, 600)}`.replace(/https?:\/\/\S+|<[^>]*>/g, ' ');
  const matched = FALLBACK_TOPICS.filter(([, pattern]) => pattern.test(text)).map(([id]) => id);
  return matched.length ? matched : tagged;
}

const FALLBACK_TOPICS: Array<[SectorId, RegExp]> = [
  ['education', /\b(?:mentorship program|training course|learning session|public lecture)\b/i],
  ['entrepreneurship', /\b(?:professional networking|networking event|business mixer|small business meetup|stakeholder management)\b/i],
  ['politics', /\b(?:forward party|democratic socialists of america|working families party|green party|republican party|democratic party)\b/i],
  ['government', /\b(?:congressional data task force|city council hearing|county council hearing|agency public hearing)\b/i],
  ['culture', /\b(?:comedy|holiday social|holiday party|community gathering|neighborhood meetup|vision board|social gathering|talk politics)\b/i],
];

export function isSectorId(v: unknown): v is SectorId {
  return typeof v === 'string' && rank.has(v as SectorId);
}

/** CSS custom-property references, so both themes resolve automatically. */
export function sectorColor(id: SectorId): string {
  return `var(--sector-${id})`;
}
export function sectorTint(id: SectorId): string {
  return `var(--sector-${id}-tint)`;
}
