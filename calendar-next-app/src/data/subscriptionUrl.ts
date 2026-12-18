import type { FilterState } from './filters';
import type { CityId } from './types';

export function filteredFeedUrl(origin: string, city: CityId, filters: FilterState, tz: string): string {
  const url = new URL(`/api/calendar/${city}.ics`, origin);
  url.searchParams.set('filters', JSON.stringify(filters));
  url.searchParams.set('tz', tz);
  return url.href;
}
