import { Dialog } from '@base-ui/react/dialog';
import { Download, ExternalLink, X } from 'lucide-react';
import {
  googleSubscribeUrl,
  icsFeedUrl,
  webcalSubscribeUrl,
} from '../../data/calendarLinks';
import { isPristine, type FilterState } from '../../data/filters';
import { filteredFeedUrl } from '../../data/subscriptionUrl';
import type { CityId } from '../../data/types';

const rowStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: 12,
  padding: '12px 14px',
  borderRadius: 'var(--r-cell)',
  color: 'var(--ink)',
  minHeight: 44,
  border: '1px solid var(--line)',
};

export function SubscribePopover({
  open,
  onOpenChange,
  city,
  cityLabel,
  filters,
  tz,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  city: CityId;
  cityLabel: string;
  filters: FilterState;
  tz: string;
}) {
  const filtered = !isPristine(filters);
  const feed = filtered ? filteredFeedUrl(window.location.origin, city, filters, tz) : icsFeedUrl(city);
  const google = filtered
    ? `https://calendar.google.com/calendar/u/0/r?cid=${encodeURIComponent(feed)}`
    : googleSubscribeUrl(city);
  const webcal = filtered ? feed.replace(/^https?:/, 'webcal:') : webcalSubscribeUrl(city);
  const localFeed = filtered && ['127.0.0.1', 'localhost', '[::1]'].includes(window.location.hostname);
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Backdrop
          style={{ background: 'var(--scrim)', position: 'fixed', inset: 0, zIndex: 70 }}
        />
        <Dialog.Popup
          style={{
            position: 'fixed',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            zIndex: 71,
            width: 'min(420px, calc(100vw - 32px))',
            background: 'var(--bg)',
            borderRadius: 'var(--r-sheet)',
            boxShadow: 'var(--shadow-sheet)',
            padding: 20,
          }}
        >
          <div className="mb-1 flex items-start justify-between gap-3">
            <Dialog.Title className="t-sheet-title" style={{ color: 'var(--ink)' }}>
              Subscribe to {cityLabel} events
            </Dialog.Title>
            <Dialog.Close
              aria-label="Close"
              className="flex shrink-0 items-center justify-center rounded-full"
              style={{ color: 'var(--ink-2)', minWidth: 44, minHeight: 44 }}
            >
              <X size={20} strokeWidth={1.5} aria-hidden />
            </Dialog.Close>
          </div>

          <Dialog.Description className="t-body" style={{ color: 'var(--ink-2)' }}>
            {filtered
              ? 'This feed updates automatically with events matching the filters saved when you subscribe.'
              : `Every ${cityLabel} event in your calendar app. It updates on its own.`}
          </Dialog.Description>

          <div className="mt-4 flex flex-col gap-2">
            {!localFeed && <a
              href={google}
              target="_blank"
              rel="noopener noreferrer"
              className="calendar-control t-body"
              style={rowStyle}
            >
              <ExternalLink size={18} strokeWidth={1.5} aria-hidden style={{ color: 'var(--ink-2)' }} />
              Google Calendar
            </a>}
            <a href={webcal} className="calendar-control t-body" style={rowStyle}>
              <ExternalLink size={18} strokeWidth={1.5} aria-hidden style={{ color: 'var(--ink-2)' }} />
              Apple Calendar or Outlook
            </a>
            <a href={feed} download className="calendar-control t-body" style={rowStyle}>
              <Download size={18} strokeWidth={1.5} aria-hidden style={{ color: 'var(--ink-2)' }} />
              Download .ics file
            </a>
          </div>

          {filtered && (
            <label className="t-caption mt-4 block" style={{ color: 'var(--ink-2)' }}>
              Feed URL
              <input className="mt-1 w-full rounded border border-[var(--line)] p-2" readOnly value={feed}
                onFocus={event => event.currentTarget.select()} />
            </label>
          )}
        </Dialog.Popup>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
