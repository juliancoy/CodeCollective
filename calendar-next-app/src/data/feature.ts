export const FEATURE_TITLE = 'Baltimore Christmas Week';

const FEATURED_EVENT_URLS = new Set([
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
