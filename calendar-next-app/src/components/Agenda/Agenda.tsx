import type { CSSProperties } from 'react';
import type { DaySectionModel } from '../../data/pipeline';
import { useMediaQuery } from '../../app/layoutHooks';
import { DaySection } from './DaySection';

export type AgendaProps = {
  days: DaySectionModel[];
  tz: string;
  todayKey: string;
  sectorColor: string | null;
  selectedKey: string | null;
  flashKey: string | null;
  onOpen: (key: string) => void;
  onHover: (key: string | null) => void;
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
  sectorColor,
  selectedKey,
  flashKey,
  onOpen,
  onHover,
}: AgendaProps) {
  const isPhone = useMediaQuery('(max-width: 767px)');

  return (
    <div style={sectorColor ? { '--agenda-sector-color': sectorColor } as CSSProperties : undefined}>
      {days.map((day) => (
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
        </div>
      ))}
    </div>
  );
}
