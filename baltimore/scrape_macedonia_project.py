from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup


SOURCE_URL = "https://www.newcreation-md.org/macedonia-project/"
TIMEZONE = ZoneInfo("America/New_York")
IMAGE_URL = "https://codecollective.us/images/macedonia-project.png"
LOCATION = {
    "name": "New Creation Christian Church",
    "address": "5401 Frankford Avenue",
    "city": "Baltimore",
    "state": "MD",
    "postalCode": "21206",
    "country": "US",
}


def _next_occurrence(now: datetime, weekday: int, hour: int) -> datetime:
    days_ahead = (weekday - now.weekday()) % 7
    start = (now + timedelta(days=days_ahead)).replace(hour=hour, minute=0, second=0, microsecond=0)
    if start <= now:
        start += timedelta(days=7)
    return start


def _event(name: str, start: datetime, end_hour: int, description: str, scraped_at: str) -> Dict:
    return {
        "name": name,
        "description": description,
        "startDate": start.isoformat(),
        "endTime": start.replace(hour=end_hour).isoformat(),
        "url": SOURCE_URL,
        "status": "ACTIVE",
        "location": dict(LOCATION),
        "imageUrl": IMAGE_URL,
        "recurring": True,
        "scrapeTime": scraped_at,
    }


def scrape_events(url: str = SOURCE_URL, now: Optional[datetime] = None) -> List[Dict]:
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    response.raise_for_status()
    page_text = " ".join(BeautifulSoup(response.text, "html.parser").get_text(" ", strip=True).split())

    required_text = (
        "Macedonia Project",
        "Monday and Tuesday",
        "11:00 am - 2:00 pm",
        "Tuesdays & Thursdays",
        "11:00 am - 1:00 pm",
        "5401 Frankford Ave",
    )
    missing = [text for text in required_text if text.casefold() not in page_text.casefold()]
    if missing:
        raise ValueError(f"Macedonia Project schedule changed; missing: {', '.join(missing)}")

    current = now or datetime.now(TIMEZONE)
    if current.tzinfo is None:
        current = current.replace(tzinfo=TIMEZONE)
    scraped_at = current.isoformat()

    financial_description = (
        "Appointment required. Emergency assistance of up to $100 toward a remaining BGE or eviction "
        "balance is available to Baltimore City residents in ZIP code 21206 once every 12 months. "
        "Call 410-488-5650."
    )
    pantry_description = (
        "No appointment or ZIP-code restriction. Households may receive food once per month. "
        "Bring photo ID and ring the doorbell at the blue parking-lot door."
    )

    events: List[Dict] = []
    for weekday in (0, 1):
        start = _next_occurrence(current, weekday, 11)
        events.append(_event("Macedonia Project Emergency Financial Assistance", start, 14, financial_description, scraped_at))
    for weekday in (1, 3):
        start = _next_occurrence(current, weekday, 11)
        events.append(_event("Macedonia Project Free Food Pantry", start, 13, pantry_description, scraped_at))

    return sorted(events, key=lambda event: (event["startDate"], event["name"]))


if __name__ == "__main__":
    import json

    print(json.dumps(scrape_events(), indent=2))
