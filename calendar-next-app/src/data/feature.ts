export const FEATURE_TITLE = 'Baltimore Christmas Week';

const FEATURED_EVENT_URLS = new Set([
  'https://luma.com/enr1cx2r',
  'https://www.eventbrite.com/e/baltimore-tech-holiday-happy-hour-2026-tickets-2004030637584',
  'https://www.meetup.com/baltimore-tech/events/317446858',
  'https://www.meetup.com/profs-and-pints-baltimore/events/317488664',
  'https://www.eventbrite.com/e/merry-murmuration-a-holiday-happy-hour-confluence-of-eco-optimists-tickets-2004957936159',
  'https://mosaicchristian.org/event/24530925-2026-12-12-sleigh-the-lake-a-christmas-5k-the-merry-mile',
  'https://columbiapres.org/events/womens-christmas-brunch',
  'https://redemmas.org/events/heart-hearth-holiday-zine-and-art-market',
]);

const FEATURED_EVENT_TITLES = new Set(['Breakfast with Santa']);

function canonicalUrl(value: string): string {
  return value.trim().replace(/\/$/, '');
}

export function isFeaturedEvent(url: string, title: string): boolean {
  return FEATURED_EVENT_URLS.has(canonicalUrl(url)) || FEATURED_EVENT_TITLES.has(title.trim());
}
