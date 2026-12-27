"""Event announcements from Baltimore community networking organizers.

The BARC calendar lists some monthly meetings as starting at midnight, while
its meeting-information page explicitly says 7 PM Eastern. The 2600 organizer
posts explicit dates on Bluesky; don't extrapolate its first-Friday recurrence
or publish a venue before it is announced.
"""

from datetime import datetime, timedelta
from html.parser import HTMLParser
import re
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
BARC_URL = "https://w3ft.com/events/list/"
BARC_MEETING_INFO = "https://w3ft.com/meetings/"
BALTIMORE_2600_PROFILE = "https://bsky.app/profile/baltimore2600.bsky.social"
BALTIMORE_2600_HANDLE = "baltimore2600.bsky.social"
BALTIMORE_2600_API = (
    "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed"
    "?actor=baltimore2600.bsky.social&filter=posts_no_replies&limit=50"
)

_MONTHS = (
    "January February March April May June July August September October November December"
).split()
_DATE = re.compile(
    r"\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2})(?:st|nd|rd|th)?"
    r"(?:,?\s+(20\d{2}))?\b", re.IGNORECASE
)
_BARC_TITLE = re.compile(r"\bW3FT\s+BARC\s+Monthly\s+Meeting\b", re.IGNORECASE)
_TIME_RANGE = re.compile(
    r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*(?:to|[-–—])\s*"
    r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", re.IGNORECASE
)
_CANCEL = re.compile(r"\b(?:cancelled|canceled|canceling|cancelling|postponed|rescheduled)\b", re.I)


class _VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "template"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template") and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden and data.strip():
            self.parts.append(data.strip())


def _date(match, reference):
    month = next(i for i, name in enumerate(_MONTHS, 1) if name.lower() == match[1].lower())
    year = int(match[3]) if match[3] else reference.year
    try:
        result = datetime(year, month, int(match[2]), tzinfo=TZ)
        if not match[3] and result.date() < reference.date():
            # Yearless posts may announce events across New Year's Day.
            result = result.replace(year=year + 1)
        return result
    except ValueError:
        return None


def _event(name, start, end, url, description, location, event_status="ACTIVE"):
    return {
        "name": name,
        "startDate": start.isoformat(),
        "endTime": end.isoformat(),
        "description": description,
        "url": url,
        "status": event_status,
        "location": location,
        "recurring": False,
    }


def parse_barc_calendar(html):
    """Extract explicitly listed meeting dates rather than guessing recurrences."""
    parser = _VisibleText()
    parser.feed(html)
    text = " ".join(parser.parts)
    events = {}
    for title in _BARC_TITLE.finditer(text):
        # Tribe Events list cards render the title immediately before the date.
        after = text[title.end():title.end() + 180]
        date_match = _DATE.search(after)
        if not date_match or not date_match[3] or date_match.start() > 80:
            continue
        if _CANCEL.search(text[max(0, title.start()-25):title.end()] + after[:date_match.end()]):
            continue
        date = _date(date_match, datetime.now(TZ))
        if date is None:
            continue
        start = date.replace(hour=19)
        # The date-specific calendar lists 8 PM as the meeting end.
        events[start.date()] = _event(
            "W3FT BARC Monthly Meeting", start, start + timedelta(hours=1),
            BARC_MEETING_INFO,
            "Baltimore Amateur Radio Club monthly Zoom meeting. Open to nonmembers. "
            "The club's meeting-information page specifies 7 PM Eastern.",
            {"name": "Online (Zoom)", "address": "Online", "city": "Baltimore", "state": "MD", "country": "US"},
        )
    return list(events.values())


def scrape_barc_calendar(source_url=BARC_URL):
    from http_client import build_session, polite_get

    response = polite_get(build_session(), source_url, timeout=30, allow_redirects=True)
    response.raise_for_status()
    return parse_barc_calendar(response.text)


def _hour(value, period):
    number = int(value)
    if not 1 <= number <= 12:
        raise ValueError("invalid clock time")
    return number % 12 + (12 if period.lower() == "pm" else 0)


def parse_baltimore2600_feed(payload, *, now=None):
    """Parse only the organizer's dated meeting posts, preferring newer updates.

    Posts with ambiguous multiple dates or no explicit time range are not event
    announcements. A dated cancellation removes that date. Venue TBA is
    deliberately preserved instead of inventing a location.
    """
    now = now or datetime.now(TZ)
    by_date = {}
    for entry in payload.get("feed", []):
        post = entry.get("post") or {}
        author = post.get("author") or {}
        if author.get("handle") != BALTIMORE_2600_HANDLE or entry.get("reason"):
            continue
        record = post.get("record") or {}
        text = str(record.get("text") or "")
        if not re.search(r"\b(?:meeting|meetup)\b", text, re.I):
            continue
        try:
            posted = datetime.fromisoformat(record["createdAt"].replace("Z", "+00:00")).astimezone(TZ)
        except (KeyError, ValueError, TypeError):
            continue
        dates = [_date(match, posted) for match in _DATE.finditer(text)]
        if not dates or any(date is None for date in dates) or len({date.date() for date in dates}) != 1:
            continue
        date = dates[0]
        if (date.date() < now.date() or date.date() > now.date() + timedelta(days=180)
                or date.date() > posted.date() + timedelta(days=180)):
            continue
        key = date.date()
        if key in by_date and posted <= by_date[key][0]:
            continue
        if _CANCEL.search(text):
            by_date[key] = (posted, None)
            continue
        time_match = _TIME_RANGE.search(text)
        if not time_match:
            continue
        try:
            start = date.replace(hour=_hour(time_match[1], time_match[3] or time_match[6]),
                                 minute=int(time_match[2] or 0))
            end = date.replace(hour=_hour(time_match[4], time_match[6]),
                               minute=int(time_match[5] or 0))
        except ValueError:
            continue
        if end <= start:
            continue
        # Accept a venue only when the organizer explicitly labels it. Follow
        # the announcement for location information in other formats.
        place = re.search(r"\b(?:venue|location)\s*:\s*([^\n.!?]+)", text, re.I)
        venue = place[1].strip() if place else ""
        if not venue or re.search(r"\b(?:tba|tbd|pending|to be announced|to come)\b", venue, re.I):
            venue = "Baltimore, MD — venue to be announced"
        uri = str(post.get("uri") or "")
        rkey = uri.rsplit("/", 1)[-1]
        url = f"{BALTIMORE_2600_PROFILE}/post/{rkey}" if uri.startswith("at://") and rkey else BALTIMORE_2600_PROFILE
        event = _event(
            "Baltimore 2600 Hacker Meetup", start, end, url,
            "Free public technology meetup. Check the organizer's announcement for venue and agenda updates.",
            {"name": venue, "address": "Baltimore, MD", "city": "Baltimore", "state": "MD", "country": "US"},
        )
        by_date[key] = (posted, event)
    return [event for _, event in by_date.values() if event is not None]


def scrape_baltimore2600():
    from http_client import build_session, polite_get

    response = polite_get(build_session(), BALTIMORE_2600_API, timeout=30, allow_redirects=True)
    response.raise_for_status()
    return parse_baltimore2600_feed(response.json())
