import type { ReactNode } from 'react';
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
  interlude,
}: AgendaProps) {
  const isPhone = useMediaQuery('(max-width: 767px)');

  return (
    <div>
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
