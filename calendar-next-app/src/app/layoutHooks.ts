import { useEffect, useLayoutEffect, useState } from 'react';
import { isDarkNow } from './theme';

export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(() =>
    typeof window === 'undefined' ? false : window.matchMedia(query).matches,
  );
  useEffect(() => {
    const mq = window.matchMedia(query);
    const onChange = () => setMatches(mq.matches);
    onChange();
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, [query]);
  return matches;
}

/**
 * Publishes the measured sticky chrome height so day gutters and focused
 * elements stay clear of the brand and control bars.
 */
export function useChromeHeight() {
  useLayoutEffect(() => {
    const root = document.documentElement;
    const siteNav = document.querySelector<HTMLElement>('[data-site-header]');
    const band = document.querySelector<HTMLElement>('[data-calendar-band]');
    const controls = document.querySelector<HTMLElement>('[data-calendar-controls]');
    const publish = () => {
      const siteNavHeight = siteNav?.getBoundingClientRect().height ?? 0;
      const bandHeight = (band?.getBoundingClientRect().height ?? 64) + siteNavHeight;
      root.style.setProperty('--site-nav-h', `${siteNavHeight}px`);
      const control = controls?.getBoundingClientRect().height ?? 64;
      root.style.setProperty('--band-h', `${bandHeight}px`);
      root.style.setProperty('--control-h', `${control}px`);
      root.style.setProperty('--tide-h', '0px');
      root.style.setProperty('--chrome-h', `${bandHeight + control}px`);
    };
    publish();
    const ro = new ResizeObserver(publish);
    for (const node of [siteNav, band, controls]) if (node) ro.observe(node);
    return () => ro.disconnect();
  }, []);
}

export function useDarkTheme(): boolean {
  const [dark, setDark] = useState(() => (typeof window === 'undefined' ? false : isDarkNow()));
  useEffect(() => {
    const update = () => setDark(isDarkNow());
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    mq.addEventListener('change', update);
    const mo = new MutationObserver(update);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    return () => {
      mq.removeEventListener('change', update);
      mo.disconnect();
    };
  }, []);
  return dark;
}
