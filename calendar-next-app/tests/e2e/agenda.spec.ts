import { expect, test } from '@playwright/test';

test('the default agenda displays every matching event without grouping', async ({ page }) => {
  await page.goto('/?city=baltimore');

  const total = page.locator('p[role="status"][aria-live="polite"]');
  await expect(total).toHaveText(/\d+ events?/, { timeout: 60_000 });
  const expected = Number((await total.textContent())!.match(/\d+/)![0]);

  await expect(page.locator('[data-event-key]')).toHaveCount(expected);
  await expect(page.getByRole('button', { name: /^Show \d+ more/ })).toHaveCount(0);
  await expect(page.getByText('Loading more days…')).toHaveCount(0);
});
