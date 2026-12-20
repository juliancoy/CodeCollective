from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest
from icalendar import Calendar, Event

import scrape_ics


@pytest.mark.parametrize("use_fallback", [False, True])
def test_ics_decodes_html_entities_in_event_titles(tmp_path, monkeypatch, use_fallback):
    calendar = Calendar()
    calendar.add("version", "2.0")
    calendar.add("prodid", "-//Code Collective//Calendar test//EN")
    start = datetime.now(timezone.utc) + timedelta(days=2)
    titles = {
        "Food Safety: It&#39;s in Your Hands": "Food Safety: It's in Your Hands",
        "Leukemia, Lymphoma &amp; Myeloma Family Support Group":
            "Leukemia, Lymphoma & Myeloma Family Support Group",
        "Health Q&A": "Health Q&A",
    }
    for index, title in enumerate(titles):
        event = Event()
        event.add("uid", f"test-event-{index}")
        event.add("summary", title)
        event.add("dtstart", start)
        event.add("dtend", start + timedelta(hours=1))
        calendar.add_component(event)

    path = tmp_path / "events.ics"
    path.write_bytes(calendar.to_ical())
    if use_fallback:
        monkeypatch.setattr(scrape_ics.recurring_ical_events, "of", Mock(side_effect=ValueError))

    events = scrape_ics.processICS(path, "", "https://example.org/calendar", preface="UMMC: ")

    assert {event["name"] for event in events} == {f"UMMC: {title}" for title in titles.values()}
