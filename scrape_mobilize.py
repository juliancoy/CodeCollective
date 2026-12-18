"""Read public events owned by a Mobilize organizer."""
from datetime import datetime, timezone
from urllib.parse import urlsplit

from http_client import build_session, polite_get


def _stamp(value):
    try:
        return datetime.fromtimestamp(value, timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _events(items, organization_id, state):
    for item in items:
        if item.get("visibility") != "PUBLIC" or (item.get("sponsor") or {}).get("id") != organization_id:
            continue
        place = item.get("location") or {}
        region = place.get("region") or ""
        virtual = item.get("is_virtual") is True
        if state and region != state and not (virtual and not region):
            continue
        title, url = item.get("title"), item.get("browser_url")
        if not title or not url:
            continue
        location = {"name": "Online"} if virtual else {
            "name": place.get("venue") or "",
            "address": ", ".join(part for part in place.get("address_lines") or [] if part),
            "city": place.get("locality") or "",
            "state": region,
            "postalCode": place.get("postal_code") or "",
        }
        for slot in item.get("timeslots") or []:
            start = _stamp(slot.get("start_date"))
            if not start or not slot.get("id"):
                continue
            yield {
                "id": f"mobilize-{item['id']}-{slot['id']}",
                "name": title,
                "description": item.get("description") or item.get("summary") or "",
                "startDate": start,
                "endTime": _stamp(slot.get("end_date")),
                "url": url,
                "status": "ACTIVE",
                "location": location,
                "imageUrl": item.get("featured_image_url") or "",
            }


def scrape(organization_id, *, state=None):
    path = f"/v1/organizations/{organization_id}/events"
    url = f"https://api.mobilize.us{path}?organization_id={organization_id}&timeslot_start=gte_now"
    session = build_session()
    events = []
    seen = set()
    while url:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != "api.mobilize.us" or parsed.path != path or url in seen:
            raise ValueError("Invalid Mobilize pagination link")
        seen.add(url)
        response = polite_get(session, url, timeout=20)
        response.raise_for_status()
        payload = response.json()
        events.extend(_events(payload["data"], organization_id, state))
        url = payload.get("next")
    return events
