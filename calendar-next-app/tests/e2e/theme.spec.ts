import { expect, test, type Locator } from '@playwright/test';

function contrast(foreground: string, background: string) {
  function luminance(color: string) {
    const channels = color.match(/[\d.]+/g)!;
    return [0.2126, 0.7152, 0.0722].reduce((sum, weight, index) => {
      const n = Number(channels[index]) / 255;
      const linear = n <= 0.04045 ? n / 12.92 : ((n + 0.055) / 1.055) ** 2.4;
      return sum + weight * linear;
    }, 0);
  }
  const a = luminance(foreground);
  const b = luminance(background);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

async function readableOn(surface: Locator, text = surface) {
  const background = await surface.evaluate(node => getComputedStyle(node).backgroundColor);
  const foreground = await text.evaluate(node => getComputedStyle(node).color);
  expect(background).toMatch(/^rgb\(/); // All tested surfaces should be opaque.
  expect(contrast(foreground, background)).toBeGreaterThanOrEqual(4.5);
}

for (const mode of ['light', 'dark', 'system'] as const) {
  test(`${mode}: search options stay readable when selected and hovered`, async ({ page, isMobile }) => {
    const dark = mode !== 'light';
    await page.emulateMedia({ colorScheme: dark ? 'dark' : 'light', reducedMotion: 'reduce' });
    await page.addInitScript(theme => localStorage.setItem('cc-theme', theme), mode);
    await page.goto('/?city=baltimore&map=0');
    await expect(page.locator('html')).toHaveCSS('color-scheme', dark ? 'dark' : 'light');
    if (isMobile) {
      await page.getByRole('button', { name: /Search Baltimore events/ }).click();
    } else {
      await page.getByRole('button', { name: /When Any date/ }).click();
    }
    const dialog = page.getByRole('dialog');
    const selected = dialog.getByRole('button', { name: 'Any date', pressed: true });
    const today = dialog.getByRole('button', { name: 'Today', exact: true });
    await expect(selected).toBeVisible();
    await readableOn(selected);
    if (!isMobile) {
      const selectedFill = await selected.evaluate(node => getComputedStyle(node).backgroundColor);
      await selected.hover();
      await expect(selected).not.toHaveCSS('background-color', selectedFill);
      await readableOn(selected);
      const hoverFill = await selected.evaluate(node => getComputedStyle(node).backgroundColor);
      await today.hover();
      await expect(today).not.toHaveCSS('background-color', hoverFill);
      await readableOn(today);
      await page.keyboard.press('Tab');
      const focused = dialog.locator(':focus-visible').first();
      await expect(focused).toHaveCSS('outline-style', 'solid');
    }
    await today.click();
    await expect.poll(() => new URL(page.url()).searchParams.get('when')).toBe('today');
    if (isMobile) await expect(today).toHaveAttribute('aria-pressed', 'true');
  });
}

test('dark agenda and month cells have visible hover colors', async ({ page, isMobile }) => {
  test.skip(isMobile, 'Hover styles are for pointer devices.');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.addInitScript(() => localStorage.setItem('cc-theme', 'dark'));
  await page.goto('/?city=baltimore&map=0');
  const row = page.locator('a[data-event-key]').first();
  await expect(row).toBeVisible();
  const idle = await row.evaluate(node => getComputedStyle(node).backgroundColor);
  await row.hover();
  await expect(row).not.toHaveCSS('background-color', idle);
  await readableOn(row, row.locator('.t-row-title'));
  await readableOn(row, row.locator('.t-row-meta'));

  await page.getByRole('button', { name: 'Month', exact: true }).click();
  const cell = page.locator('.month-cell:not([aria-disabled])').first();
  await expect(cell).toBeVisible();
  const cellIdle = await cell.evaluate(node => getComputedStyle(node).backgroundColor);
  await cell.hover();
  await expect(cell).not.toHaveCSS('background-color', cellIdle);
  await readableOn(cell);
});
