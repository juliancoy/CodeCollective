import { Menu } from '@base-ui/react/menu';
import { CalendarPlus, ChevronDown } from 'lucide-react';
import type { ReactNode } from 'react';
import { HarborContours } from './HarborContours';

export type BrandBandProps = {
  city: string;
  /** The search pill stays mounted in the sticky bar. */
  pill: ReactNode;
  onSubscribe: () => void;
};

export function BrandBand({ city, pill, onSubscribe }: BrandBandProps) {
  return (
    <header
      data-calendar-band
      className="calendar-brand-band sticky z-40 w-full"
      style={{ top: 'var(--site-nav-h, 0px)', background: 'var(--brand)', color: 'var(--brand-ink)' }}
    >
      <div className="relative overflow-hidden">
        <HarborContours />
        <div className="relative mx-auto flex max-w-[1440px] items-center justify-center gap-2 px-3 py-2 sm:gap-4 sm:px-6">
          <Menu.Root modal={false}>
            <Menu.Trigger
              aria-label="Calendar views: Agenda"
              className="t-meta flex min-h-11 shrink-0 items-center gap-1 rounded-[var(--r-pill)] bg-[var(--warm)] px-3 font-semibold text-[var(--brand)]"
            >
              Agenda
              <ChevronDown size={14} aria-hidden />
            </Menu.Trigger>
            <Menu.Portal>
              <Menu.Positioner align="start" sideOffset={8} className="z-[80]">
                <Menu.Popup className="min-w-32 rounded-xl border border-[var(--line)] bg-[var(--bg)] p-1 text-[var(--ink)] shadow-lg">
                  {[
                    { label: 'Calendar', path: '/calendar.html', query: '&view=calendar' },
                    { label: 'Cards', path: '/calendar_cards.html', query: '' },
                    { label: 'Simple', path: '/simplecalendar.html', query: '' },
                    { label: 'Agenda', path: '/calendar-next/', query: '' },
                  ].map(({ label, path, query }) => (
                    <Menu.LinkItem
                      key={label}
                      href={`${path}?city=${encodeURIComponent(city)}${query}`}
                      aria-current={label === 'Agenda' ? 'page' : undefined}
                      className="t-meta flex min-h-11 items-center rounded-lg px-3 aria-[current=page]:font-semibold data-[highlighted]:bg-[var(--brand)] data-[highlighted]:text-[var(--brand-ink)]"
                    >
                      {label}
                    </Menu.LinkItem>
                  ))}
                </Menu.Popup>
              </Menu.Positioner>
            </Menu.Portal>
          </Menu.Root>
          <div className="min-w-0 flex-1 sm:max-w-[560px]">{pill}</div>
          <button
            type="button"
            onClick={onSubscribe}
            aria-label="Subscribe"
            className="t-meta flex min-h-11 min-w-11 shrink-0 items-center justify-center gap-2 rounded-[var(--r-pill)] border border-[var(--sky)] px-3 text-[var(--sky)]"
          >
            <CalendarPlus size={16} strokeWidth={1.5} aria-hidden />
            <span className="hidden sm:inline">Subscribe</span>
          </button>
        </div>
      </div>
    </header>
  );
}
