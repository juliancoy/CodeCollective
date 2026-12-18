import { isCityId } from './cities';
import { buildIcsCalendar } from './calendarLinks';
import { buildPredicates, type FilterState } from './filters';
import { isLensId } from './lenses';
import { normalizeEvents } from './normalize';
import { EventSearch } from './search';
import { isSectorId } from './sectors';
import { dayKeyOf, TIME_OF_DAY_ORDER, weekdayInZone } from './time';
import type { CityId, RawEvent, TimeOfDay } from './types';

function parseFilters(value: string | null): FilterState | null {
  if (!value || value.length > 4096) return null;
  try {
    const f = JSON.parse(value) as FilterState;
    const nullable = (value: unknown, pattern: RegExp) =>
      value === null || (typeof value === 'string' && pattern.test(value));
    if (
      !f || !['any', 'today', 'tomorrow', 'weekend', 'next7', 'custom'].includes(f.datePreset) ||
      !nullable(f.from, /^\d{4}-\d{2}-\d{2}$/) || !nullable(f.to, /^\d{4}-\d{2}-\d{2}$/) ||
      !nullable(f.timeStart, /^\d{1,2}:\d{2}$/) || !nullable(f.timeEnd, /^\d{1,2}:\d{2}$/) ||
      !Array.isArray(f.timesOfDay) || !f.timesOfDay.every((v: TimeOfDay) => TIME_OF_DAY_ORDER.includes(v)) ||
      !Array.isArray(f.sectors) || !f.sectors.every(isSectorId) ||
      !isLensId(f.lens) || !Array.isArray(f.lensCategories) ||
      !f.lensCategories.every(v => typeof v === 'string') ||
      typeof f.outsideWorkHours !== 'boolean' || typeof f.query !== 'string' ||
      !Number.isFinite(f.radiusMiles) || f.radiusMiles < 1 || f.radiusMiles > 50 ||
      !(f.nearCoords === null || (f.nearCoords && Number.isFinite(f.nearCoords.lat) &&
        Math.abs(f.nearCoords.lat) <= 90 && Number.isFinite(f.nearCoords.lng) && Math.abs(f.nearCoords.lng) <= 180))
    ) return null;
    return f;
  } catch {
    return null;
  }
}

/** Reapply the saved filters to current event data on each calendar refresh. */
export async function subscriptionResponse(
  city: string,
  params: URLSearchParams,
  loadRows: (city: CityId) => Promise<RawEvent[]>,
  now = new Date(),
): Promise<Response> {
  const state = parseFilters(params.get('filters'));
  const tz = params.get('tz');
  if (!isCityId(city) || !state || !tz || tz.length > 100) {
    return new Response('Invalid calendar subscription', { status: 400 });
  }
  try {
    new Intl.DateTimeFormat('en', { timeZone: tz });
  } catch {
    return new Response('Invalid calendar time zone', { status: 400 });
  }

  let rows: RawEvent[];
  try {
    rows = await loadRows(city);
    if (!Array.isArray(rows)) throw new Error('Invalid calendar feed');
  } catch {
    return new Response('Calendar data unavailable', { status: 503 });
  }

  const events = normalizeEvents(rows, { tz, now });
  const query = state.query.trim();
  const keys = query ? new EventSearch(events).matchKeys(query) : null;
  const p = buildPredicates(state, { tz, todayKey: dayKeyOf(now, tz), todayWeekday: weekdayInZone(now, tz) }, events);
  const matching = events.filter(event =>
    p.date(event) && p.time(event) && p.sector(event) && p.distance(event) && (keys === null || keys.has(event.key)),
  );
  return new Response(buildIcsCalendar(matching, now), {
    headers: {
      'Content-Type': 'text/calendar; charset=utf-8',
      'Content-Disposition': `inline; filename="${city}-filtered.ics"`,
      'Cache-Control': 'no-store',
    },
  });
}
