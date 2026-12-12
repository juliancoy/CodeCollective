"""Read Pratt's public calendar API, restricted to computer classes."""

import re
from datetime import datetime, timezone

from http_client import build_session, polite_get

FEED_URL = "https://calendar.prattlibrary.org/api/2/events"
COMPUTER_CLASSES_ID = 24058
URL_PREFIX = "https://calendar.prattlibrary.org/event/"


def _iso_utc(value):
    if not value:
        return ""
    try:
        result = datetime.fromisoformat(value)
    except ValueError:
        return ""
    return result.astimezone(timezone.utc).isoformat() if result.tzinfo else ""


def parse_events(payload):
    results = []
    for row in payload["events"]:
        event = row["event"]
        url = event.get("localist_url", "")
        title = (event.get("title") or "").strip()
        if not title or not url.startswith(URL_PREFIX) or event.get("status") not in (None, "live"):
            continue

        venue = event.get("location_name") or ""
        address = event.get("address") or ""
        if not venue and not address and event.get("venue_url") is None:
            venue = "Online" if "virtual" in event.get("urlname", "").lower() else ""
        if venue:
            title = f"{title} at {venue}" if venue != "Online" else f"{title} (online)"

        for row_instance in event.get("event_instances", []):
            instance = row_instance["event_instance"]
            start = _iso_utc(instance.get("start"))
            if not start or not instance.get("id"):
                continue
            results.append({
                "id": f"pratt_{instance['id']}",
                "name": title,
                "startDate": start,
                "endTime": _iso_utc(instance.get("end")),
                "allDay": bool(instance.get("all_day")),
                "description": event.get("description_text") or "",
                "url": url,
                "status": "ACTIVE",
                "location": {"name": venue, "address": address},
                "imageUrl": event.get("photo_url") or "",
                "recurring": False,
                "tags": ["AI"] if re.search(r"\b(?:AI|artificial intelligence)\b", title, re.I) else [],
            })
    return results


def scrape_events():
    session = build_session()
    events = {}
    page = 1
    for _ in range(8):
        response = polite_get(session, FEED_URL, params={
            "type[]": COMPUTER_CLASSES_ID,
            "days": 120,
            "pp": 100,
            "page": page,
        })
        response.raise_for_status()
        payload = response.json()
        events.update((event["id"], event) for event in parse_events(payload))
        next_page = payload.get("page", {}).get("next_page")
        if not next_page or int(next_page) <= page:
            break
        page = int(next_page)
    return list(events.values())
