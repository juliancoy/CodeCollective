import { useEffect, useRef, type ReactNode } from 'react';
import type { DaySectionModel } from '../../data/pipeline';
import { useMediaQuery } from '../../app/layoutHooks';
import { DaySection } from './DaySection';

export type AgendaProps = {
  days: DaySectionModel[];
  tz: string;
  todayKey: string;
  selectedKey: string | null;
  flashKey: string | null;
  onOpen: (key: string) => void;
  onHover: (key: string | null) => void;
  /** Called with the topmost visible day, to drive the tide line's active day. */
  onVisibleDayChange: (dayKey: string) => void;
  /**
   * Slotted in after today's section, so today's events stay above the fold
   * and the interlude reads as a break in the list rather than a banner.
   */
  interlude?: ReactNode;
};

/**
 * Every matching event stays in the document. Day sections use
 * `content-visibility: auto` so off-screen days avoid unnecessary layout work
 * without hiding events behind pagination, grouping, or expanders.
 */
export function Agenda({
  days,
  tz,
  todayKey,
  selectedKey,
  flashKey,
  onOpen,
  onHover,
  onVisibleDayChange,
  interlude,
}: AgendaProps) {
  const isPhone = useMediaQuery('(max-width: 767px)');
  const rootRef = useRef<HTMLDivElement | null>(null);

  // Scroll spy: the active day follows the topmost visible day header.
  useEffect(() => {
    const root = rootRef.current;
    if (!root) return;
    const headers = root.querySelectorAll<HTMLElement>('[data-day]');
    if (headers.length === 0) return;

    const io = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        const top = visible[0]?.target.getAttribute('data-day');
        if (top) onVisibleDayChange(top);
      },
      {
        // Only count a day once its header has cleared the sticky chrome.
        rootMargin: '-40% 0px -55% 0px',
      },
    );
    for (const h of headers) io.observe(h);
    return () => io.disconnect();
  }, [days, onVisibleDayChange]);

  return (
    <div ref={rootRef}>
      {days.map((day, i) => (
        <div key={day.dayKey}>
          <DaySection
            day={day}
            tz={tz}
            todayKey={todayKey}
            selectedKey={selectedKey}
            flashKey={flashKey}
            onOpen={onOpen}
            onHover={onHover}
            isPhone={isPhone}
          />
          {/* After today, or after the first day when today has nothing on. */}
          {interlude && (day.dayKey === todayKey || (i === 0 && day.dayKey > todayKey))
            ? interlude
            : null}
        </div>
      ))}
    </div>
  );
}
