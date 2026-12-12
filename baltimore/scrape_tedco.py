"""Scrape the official TEDCO month view and its event detail pages."""

import hashlib
import json
import logging
from datetime import date, datetime, timezone
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

from http_client import build_session, polite_get

CALENDAR_URL = "https://www.tedcomd.com/events-calendar"
EASTERN = ZoneInfo("America/New_York")
LOGGER = logging.getLogger(__name__)


def _get_page(session, url):
    result = polite_get(session, url, timeout=20)
    result.raise_for_status()
    return BeautifulSoup(result.text, "html.parser")


def calendar_links(soup, url, earliest):
    links = set()
    for day in soup.select(".calendar-view-day"):
        time_element = day.select_one("time[datetime]")
        if not time_element:
            continue
        try:
            day_date = date.fromisoformat(time_element["datetime"][:10])
        except ValueError:
            continue
        if day_date < earliest:
            continue
        for link in day.select(".calendar-view-day__row a[href]"):
            resolved = urljoin(url, link["href"])
            parts = urlsplit(resolved)
            if parts.netloc == urlsplit(CALENDAR_URL).netloc and parts.path.startswith("/event/"):
                links.add(resolved)
    next_page = soup.select_one(".pager__next a[href]")
    return sorted(links), urljoin(url, next_page["href"]) if next_page else None


def _parse_time(value):
    if not value:
        return ""
    try:
        time = datetime.fromisoformat(value)
        if time.tzinfo is None:
            time = time.replace(tzinfo=EASTERN)
        return time.astimezone(timezone.utc).isoformat()
    except ValueError:
        return ""


def _canonical_event_link(soup, source_url):
    # Reuse the canonical ticket URL for events syndicated by TEDCO.
    for link in soup.select("main a[href]"):
        target = urlsplit(link["href"])
        host = target.hostname or ""
        if target.scheme != "https":
            continue
        is_eventbrite = host in {"eventbrite.com", "www.eventbrite.com"} and target.path.startswith("/e/")
        is_luma = host in {"lu.ma", "luma.com"} and target.path.count("/") == 1 and len(target.path) == 9
        if is_eventbrite or is_luma:
            return target._replace(query="", fragment="").geturl()
    return source_url


def parse_event(soup, url):
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            data = json.loads(script.get_text())
        except ValueError:
            continue
        if not isinstance(data, dict):
            continue
        for item in data.get("@graph", [data]):
            if not isinstance(item, dict):
                continue
            kind = str(item.get("@type", ""))
            if not kind.endswith("Event") or not item.get("name"):
                continue
            raw_start = item.get("startDate", "")
            start = _parse_time(raw_start)
            if not start:
                continue
            location = item.get("location") or {}
            if not isinstance(location, dict):
                location = {"name": str(location)}
            location_name = location.get("name") or ""
            if isinstance(location_name, list):
                location_name = ", ".join(str(name) for name in location_name if name)
            address = location.get("address") or ""
            if isinstance(address, dict):
                address = ", ".join(str(address[k]) for k in (
                    "streetAddress", "addressLocality", "addressRegion", "postalCode"
                ) if address.get(k))
            image = item.get("image") or ""
            if isinstance(image, list):
                image = image[0] if image else ""
            if isinstance(image, dict):
                image = image.get("url", "")
            body = soup.select_one("main .ckeditor")
            status = str(item.get("eventStatus", "")).lower()
            return {
                "id": "tedco_" + hashlib.sha256(f"{url}|{start}".encode()).hexdigest()[:20],
                "name": item["name"],
                "startDate": start,
                "endTime": _parse_time(item.get("endDate")),
                "allDay": len(raw_start) == 10,
                "description": item.get("description") or (body.get_text(" ", strip=True) if body else ""),
                "url": _canonical_event_link(soup, url),
                "status": "CANCELLED" if "cancel" in status or "postpon" in status else "ACTIVE",
                "location": {"name": location_name, "address": address},
                "imageUrl": urljoin(url, image) if image else "",
                "recurring": False,
            }
    return None


def scrape_tedco_events(months=2):
    session = build_session()
    earliest = datetime.now(EASTERN).date()
    page_url = CALENDAR_URL
    seen = set()
    events = []
    first_error = None
    for _ in range(months):
        links, next_url = calendar_links(_get_page(session, page_url), page_url, earliest)
        for url in links:
            if url in seen:
                continue
            seen.add(url)
            try:
                event = parse_event(_get_page(session, url), url)
            except requests.RequestException as error:
                first_error = first_error or error
                LOGGER.warning("Could not load TEDCO event %s: %s", url, error)
                continue
            if event:
                events.append(event)
        if not next_url or next_url == page_url:
            break
        page_url = next_url
    if first_error and not events:
        raise first_error
    return events
