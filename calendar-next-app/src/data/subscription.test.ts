import { expect, it } from 'vitest';
import { EMPTY_FILTERS } from './filters';
import { subscriptionResponse } from './subscription';
import { filteredFeedUrl } from './subscriptionUrl';
import type { RawEvent } from './types';

it('reapplies a saved sector, search, and rolling date filter to updated feed data', async () => {
  const now = new Date('2026-09-25T16:00:00Z');
  const url = new URL(filteredFeedUrl('https://codecollective.us', 'baltimore', {
    ...EMPTY_FILTERS, sectors: ['technology'], datePreset: 'next7', query: 'Ruby',
  }, 'America/New_York'));
  const event = (name: string, date: string, tag: string): RawEvent => ({
    name,
    startDate: `${date}T22:00:00Z`,
    tags: [tag],
    url: 'https://example.com/event',
    description: '',
    status: 'ACTIVE',
    location: '',
    scrapeTime: '',
    source: '',
    source_url: '',
    source_group: '',
    org_name: '',
    orgName: '',
  });
  const rows = [
    event('Ruby meetup', '2026-09-26', 'Software Development'),
    event('Ruby art exhibit', '2026-09-27', 'Art'),
    event('Python conference', '2026-09-28', 'Software Development'),
    event('Ruby conference', '2026-10-20', 'Software Development'),
  ];
  const refresh = () => subscriptionResponse('baltimore', url.searchParams, async () => rows, now);
  const first = await refresh();
  expect(first.headers.get('content-type')).toContain('text/calendar');
  const firstBody = await first.text();
  expect(firstBody).toContain('SUMMARY:Ruby meetup');
  expect(firstBody.match(/BEGIN:VEVENT/g)).toHaveLength(1);
  rows.push(event('New Ruby workshop', '2026-09-29', 'Software Development'));
  const updatedBody = await (await refresh()).text();
  expect(updatedBody).toContain('SUMMARY:New Ruby workshop');
  expect(updatedBody.match(/BEGIN:VEVENT/g)).toHaveLength(2);
});

it('rejects an invalid subscription before loading city data', async () => {
  const response = await subscriptionResponse('baltimore', new URLSearchParams(), async () => {
    throw new Error('Should never read the feed');
  });
  expect(response.status).toBe(400);
});

it('uses text-based Maslow categories in a saved feed', async () => {
  const now = new Date('2026-09-25T16:00:00Z');
  const common = {
    startDate: '2026-09-26T22:00:00Z', url: 'https://example.com/event',
    description: '', status: 'ACTIVE', location: '', scrapeTime: '',
    source: '', source_url: '', source_group: '', org_name: '', orgName: '',
  };
  const rows = [
    { ...common, name: 'Free Food Pantry', tags: ['Technology'] },
    { ...common, name: 'Something unrelated', tags: ['Food'] },
  ];
  const url = new URL(filteredFeedUrl('https://codecollective.us', 'baltimore', {
    ...EMPTY_FILTERS, lens: 'maslow_needs', lensCategories: ['food'], sectors: ['government'],
  }, 'America/New_York'));
  const response = await subscriptionResponse('baltimore', url.searchParams, async () => rows, now);
  const text = await response.text();
  expect(text).toContain('SUMMARY:Free Food Pantry');
  expect(text).not.toContain('SUMMARY:Something unrelated');
});
