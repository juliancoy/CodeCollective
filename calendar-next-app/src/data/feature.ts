export const FEATURE_TITLE = 'Baltimore Holiday Week';

export const MENORAH_LIGHTING_URL =
  'https://baltimore.org/event/hanukkah-in-the-harbor-mayors-annual-inner-harbor-menorah-lighting-celebration';

const FEATURED_EVENT_URLS = new Set([
  MENORAH_LIGHTING_URL,
  'https://baltimore.org/event/german-american-weekend-at-christmas-village-in-baltimore',
  'https://redemmas.org/events/queer-holiday-swap-w-b-more-dyke-drag',
  'https://www.meetup.com/profs-and-pints-baltimore/events/317402406',
  'https://baltimore.org/event/hearth-and-home',
  'https://luma.com/enr1cx2r',
  'https://www.eventbrite.com/e/baltimore-tech-holiday-happy-hour-2026-tickets-2004030637584',
  'https://www.meetup.com/baltimore-tech/events/317446858',
  'https://www.eventbrite.com/e/merry-murmuration-a-holiday-happy-hour-confluence-of-eco-optimists-tickets-2004957936159',
  'https://luma.com/2frsh7lc',
  'https://lu.ma/yfd1ajxu',
  'https://luma.com/yfd1ajxu',
]);

const FEATURED_EVENT_SOURCES = new Set(['https://luma.com/bmore-on-rails']);

const FEATURED_EVENT_TITLE_PATTERNS = [
  /\bai hikes?\b/i,
  /\bai walks?(?: hackathon)?\b/i,
  /\bb['’]?more on rails\b/i,
];

function canonicalUrl(value: string): string {
  return value.trim().replace(/\/$/, '');
}

export function isFeaturedEvent(url: string, title: string, source: string): boolean {
  return (
    FEATURED_EVENT_URLS.has(canonicalUrl(url)) ||
    FEATURED_EVENT_SOURCES.has(canonicalUrl(source)) ||
    FEATURED_EVENT_TITLE_PATTERNS.some((pattern) => pattern.test(title))
  );
}

export function featuredEventRank(url: string): number {
  return canonicalUrl(url) === MENORAH_LIGHTING_URL ? 0 : 1;
}
