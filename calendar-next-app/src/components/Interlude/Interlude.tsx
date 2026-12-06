import { Download } from 'lucide-react';
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
} from 'react';
import { FEATURE_TITLE, featuredEventRank } from '../../data/feature';
import { downloadFeaturedJpeg } from '../../data/featuredJpeg';
import { formatShortDay, formatTime, tideLabels } from '../../data/time';
import type { CalEvent } from '../../data/types';

export type InterludeProps = {
  events: CalEvent[];
  tz: string;
  onOpen: (key: string) => void;
};

function useEdgeHoverScroll() {
  const autoSpeed = 0.035;
  const railRef = useRef<HTMLUListElement>(null);
  const frameRef = useRef<number | null>(null);
  const speedRef = useRef(0);
  const lastTimeRef = useRef(0);

  const stop = useCallback(() => {
    speedRef.current = 0;
    lastTimeRef.current = 0;
    if (frameRef.current !== null) cancelAnimationFrame(frameRef.current);
    frameRef.current = null;
  }, []);

  const reducedMotion = useCallback(
    () => window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    [],
  );

  const tick = useCallback(
    (time: number) => {
      const rail = railRef.current;
      if (!rail || speedRef.current === 0) {
        stop();
        return;
      }
      if (lastTimeRef.current !== 0) {
        const elapsed = Math.min(time - lastTimeRef.current, 32);
        rail.scrollLeft += speedRef.current * elapsed;
        const atEnd = rail.scrollLeft >= rail.scrollWidth - rail.clientWidth - 1;
        if (atEnd && speedRef.current === autoSpeed) rail.scrollLeft = 0;
      }
      lastTimeRef.current = time;
      frameRef.current = requestAnimationFrame(tick);
    },
    [autoSpeed, stop],
  );

  const start = useCallback(
    (speed: number) => {
      if (reducedMotion()) {
        stop();
        return;
      }
      speedRef.current = speed;
      if (frameRef.current === null) frameRef.current = requestAnimationFrame(tick);
    },
    [reducedMotion, stop, tick],
  );

  const resumeAuto = useCallback(() => start(autoSpeed), [autoSpeed, start]);

  const onPointerMove = useCallback(
    (event: ReactPointerEvent<HTMLUListElement>) => {
      if (event.pointerType === 'touch') return;
      const bounds = event.currentTarget.getBoundingClientRect();
      const position = (event.clientX - bounds.left) / bounds.width;
      const edge = 0.24;
      let speed = autoSpeed;
      if (position < edge) speed = -0.8 * (1 - position / edge);
      if (position > 1 - edge) speed = 0.8 * ((position - (1 - edge)) / edge);
      start(speed);
    },
    [autoSpeed, start],
  );

  const onPointerDown = useCallback(
    (event: ReactPointerEvent<HTMLUListElement>) => {
      if (event.pointerType === 'touch') stop();
    },
    [stop],
  );

  const onPointerUp = useCallback(
    (event: ReactPointerEvent<HTMLUListElement>) => {
      if (event.pointerType === 'touch') resumeAuto();
    },
    [resumeAuto],
  );

  useEffect(() => {
    resumeAuto();
    return stop;
  }, [resumeAuto, stop]);

  return { railRef, onPointerMove, onPointerDown, onPointerUp, resumeAuto };
}

/**
 * The poster fallback. Typographic, varies by sector, and never a generic
 * icon: 68% of the feed has an image, so this stands in often enough that a
 * repeated placeholder would define the look of the page.
 */
function Poster({ event, tz }: { event: CalEvent; tz: string }) {
  const { weekday, numeral } = tideLabels(event.dayKey, tz);
  return (
    <span
      aria-hidden
      className="relative flex aspect-[4/3] w-full flex-col justify-between overflow-hidden rounded-[var(--r-image)] p-3"
      style={{
        background: `var(--sector-${event.primarySector}-tint)`,
        color: `var(--sector-${event.primarySector})`,
      }}
    >
      <span
        className="leading-none"
        style={{ fontStretch: '75%', fontWeight: 600, color: 'var(--ink)' }}
      >
        <span className="block" style={{ fontSize: 15, lineHeight: '18px' }}>
          {weekday}
        </span>
        <span className="block" style={{ fontSize: 40, lineHeight: '40px' }}>
          {numeral}
        </span>
      </span>
      <span className="flex items-center gap-2">
        <span
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full"
          style={{
            // Same pairing as the row avatar: the tint carries the sector,
            // ink carries the letters. The inverse measures about 4.3:1.
            background: 'var(--bg)',
            color: 'var(--ink)',
            fontSize: 11,
            fontWeight: 600,
          }}
        >
          {event.initials}
        </span>
        <span className="t-caption truncate" style={{ color: 'var(--ink-2)' }}>
          {event.orgName}
        </span>
      </span>
    </span>
  );
}

function Card({
  event,
  tz,
  onOpen,
}: {
  event: CalEvent;
  tz: string;
  onOpen: (key: string) => void;
}) {
  const [failed, setFailed] = useState(false);
  const place = event.online
    ? 'Online'
    : [event.venue, event.locality].filter(Boolean).join(', ') || 'Location not listed';

  return (
    <li className="w-[232px] shrink-0" style={{ scrollSnapAlign: 'start' }}>
      <a
        href={`?event=${encodeURIComponent(event.key)}`}
        onClick={(e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
          e.preventDefault();
          onOpen(event.key);
        }}
        className="interlude-card focus-inset block rounded-[var(--r-image)] p-3"
        style={{ background: 'var(--gold)', color: 'var(--gold-ink)' }}
      >
        <span className="interlude-frame block overflow-hidden rounded-[var(--r-image)]">
          {event.image && !failed ? (
            <img
              src={event.image}
              alt=""
              loading="lazy"
              decoding="async"
              onError={() => setFailed(true)}
              className="interlude-img aspect-[4/3] w-full object-cover"
              style={{ background: 'var(--bg-soft)' }}
            />
          ) : (
            <Poster event={event} tz={tz} />
          )}
        </span>
        <span
          className="t-caption mt-2 inline-flex rounded-[var(--r-pill)] px-2 py-0.5"
          style={{ background: 'var(--gold-ink)', color: 'var(--gold)' }}
        >
          Featured
        </span>
        <span className="t-caption tnum mt-2 block" style={{ color: 'var(--gold-ink)' }}>
          {formatShortDay(event.dayKey, tz)}
          {event.allDay ? '' : `, ${formatTime(event.start, tz)}`}
        </span>
        <span className="t-row-title clamp-2 mt-0.5 block" style={{ color: 'var(--gold-ink)' }}>
          {event.title}
        </span>
        <span className="t-row-meta mt-0.5 block truncate" style={{ color: 'var(--gold-ink)' }}>
          {place}
        </span>
      </a>
    </li>
  );
}

export function Interlude({
  events,
  tz,
  onOpen,
}: InterludeProps) {
  const featured = useMemo(
    () =>
      events
        .filter((event) => event.featured)
        .sort(
          (a, b) =>
            featuredEventRank(a.url) - featuredEventRank(b.url) ||
            a.start.getTime() - b.start.getTime(),
        ),
    [events],
  );
  const [downloading, setDownloading] = useState(false);
  const { railRef, onPointerMove, onPointerDown, onPointerUp, resumeAuto } =
    useEdgeHoverScroll();

  if (featured.length === 0) return null;

  return (
    <section className="py-5" aria-labelledby="interlude-heading">
      <div className="flex items-baseline justify-between gap-3 px-3">
        <h2 id="interlude-heading" className="t-section" style={{ color: 'var(--ink)' }}>
          {FEATURE_TITLE}
        </h2>
      </div>

      <ul
        ref={railRef}
        onPointerMove={onPointerMove}
        onPointerLeave={resumeAuto}
        onPointerDown={onPointerDown}
        onPointerUp={onPointerUp}
        className="no-scrollbar m-0 mt-3 flex list-none gap-4 overflow-x-auto px-3 pb-1"
      >
        {featured.map((e) => (
          <Card key={e.key} event={e} tz={tz} onOpen={onOpen} />
        ))}
        <li className="w-[232px] shrink-0" style={{ scrollSnapAlign: 'start' }}>
          <button
            type="button"
            disabled={downloading}
            onClick={async () => {
              setDownloading(true);
              try {
                await downloadFeaturedJpeg(featured, tz);
              } catch {
                window.alert('The featured-events JPEG could not be created. Please try again.');
              } finally {
                setDownloading(false);
              }
            }}
            className="focus-inset flex h-full min-h-[310px] w-full flex-col items-center justify-center rounded-[var(--r-image)] p-6 text-center"
            style={{ background: 'var(--brand)', color: 'var(--brand-ink)' }}
          >
            <span
              className="flex size-14 items-center justify-center rounded-full"
              style={{ background: 'var(--gold)', color: 'var(--gold-ink)' }}
            >
              <Download size={26} strokeWidth={1.75} aria-hidden />
            </span>
            <span className="t-row-title mt-5 block">
              {downloading ? 'Creating JPEG…' : 'Download featured events'}
            </span>
            <span className="t-row-meta mt-2 block" style={{ color: 'var(--brand-soft)' }}>
              A tall, shareable image from Code Collective
            </span>
          </button>
        </li>
      </ul>
    </section>
  );
}
