"""Regression coverage for organizer payloads and published iCalendar durations."""

import json
from datetime import datetime, timezone

import pytest
from icalendar import Calendar

from genCalendar import events_to_ics
from scrape_eventbrite_org import EventbriteScraper


def next_html(props):
    return '<script id="__NEXT_DATA__">' + json.dumps({"props": {"pageProps": props}}) + "</script>"


@pytest.mark.parametrize(
    ("event_id", "day", "start", "correct_end", "start_utc", "end_utc"),
    [
        ("2005417380369", "2027-01-14", "13:00:00", "14:00:00", "18:00:00", "19:00:00"),
        ("2006814800089", "2027-03-20", "10:00:00", "11:30:00", "14:00:00", "15:30:00"),
    ],
)
def test_eventbrite_organizer_same_start_and_end_recovers_real_ics_duration(
    event_id, day, start, correct_end, start_utc, end_utc, monkeypatch, tmp_path
):
    class FixtureClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 15, tzinfo=tz)

    monkeypatch.setattr("scrape_eventbrite_org.datetime", FixtureClock)
    url = f"https://www.eventbrite.com/e/fixture-tickets-{event_id}"
    row = dict(id=event_id, name="Event", url=url + "?tracking=1", timezone="America/New_York",
               start_date=day, end_date=day, start_time=start, end_time=start, is_online_event=True)
    detail = dict(id=event_id, startDate={"utc": f"{day}T{start_utc}Z"},
                  endDate={"utc": f"{day}T{end_utc}Z", "local": f"{day}T{correct_end}"})
    expected_start = datetime.fromisoformat(f"{day}T{start_utc}+00:00")
    expected_end = datetime.fromisoformat(f"{day}T{end_utc}+00:00")
    scraper = EventbriteScraper()

    def fetch(request_url):
        assert request_url == url
        return next_html({"context": {"basicInfo": detail}})

    monkeypatch.setattr(scraper, "_fetch_page", fetch)
    events = scraper._parse_events_from_html(next_html({"upcomingEvents": [row]}))
    assert len(events) == 1
    assert datetime.fromisoformat(events[0]["startDate"]) == expected_start
    assert datetime.fromisoformat(events[0]["endTime"]) == expected_end

    output = tmp_path / "event.ics"
    events_to_ics(events, "baltimore", output)
    raw = output.read_bytes()
    assert f"DTEND:{day.replace('-', '')}T{end_utc.replace(':', '')}Z".encode() in raw
    event, = Calendar.from_ical(raw).walk("VEVENT")
    assert event.decoded("DTSTART") == expected_start
    assert event.decoded("DTEND") == expected_end


@pytest.mark.parametrize("case", ["missing", "earlier", "bad_id", "other_start", "failed", "untrusted", "valid"])
def test_organizer_end_does_not_override_valid_duration_or_remove_listings(case, monkeypatch):
    scraper = EventbriteScraper()
    url = "https://www.eventbrite.com/e/fixture-tickets-123"
    row = dict(id="123", name="Event", url=url, timezone="America/New_York",
               start_date="2099-01-14", end_date="2099-01-14",
               start_time="13:00", end_time="13:00", is_online_event=True)
    if case == "untrusted":
        row["url"] = "https://elsewhere.example/e/fixture-tickets-123"
    if case == "missing":
        row["end_time"] = ""
    if case == "earlier":
        row["end_time"] = "12:00"
    if case == "valid":
        row["end_date"], row["end_time"] = "2099-01-15", "01:00"

    calls = []
    def fetch(request_url):
        calls.append(request_url)
        if case == "failed":
            raise RuntimeError("unavailable")
        return next_html({"context": {"basicInfo": {
            "id": "456" if case == "bad_id" else "123",
            "startDate": {"utc": "2099-01-14T17:00:00Z" if case == "other_start" else "2099-01-14T18:00:00Z"},
            "endDate": {"local": "2099-01-14T14:00:00", "timezone": "America/New_York"},
        }}})

    monkeypatch.setattr(scraper, "_fetch_page", fetch)
    event, = scraper._parse_events_from_html(next_html({"upcomingEvents": [row]}))
    assert event["startDate"] == "2099-01-14T13:00:00-05:00"
    if case == "valid":
        assert calls == []
        assert event["endTime"] == "2099-01-15T01:00:00-05:00"
    elif case in ("missing", "earlier"):
        assert event["endTime"] == "2099-01-14T19:00:00+00:00"
    else:
        assert event["endTime"] is None
    assert calls == ([] if case in ("valid", "untrusted") else [url])


@pytest.mark.parametrize("end", [None, "not a date", "2027-01-14T13:00:00-05:00", "2027-01-14T12:00:00"])
def test_ics_keeps_valid_start_without_making_up_a_duration(end, tmp_path):
    output = tmp_path / "unknown.ics"
    events_to_ics([{"name": "Unknown end", "startDate": "2027-01-14T13:00:00", "endTime": end}],
                  "baltimore", output)
    event, = Calendar.from_ical(output.read_bytes()).walk("VEVENT")
    assert event.decoded("DTSTART") == datetime(2027, 1, 14, 18, tzinfo=timezone.utc)
    assert "DTEND" not in event


def test_ics_ante_meridiem_wrap_and_dst_keep_actual_elapsed_time(tmp_path):
    output = tmp_path / "overnight.ics"
    events_to_ics([{"name": "Overnight", "startDate": "2027-03-13T23:00:00-05:00",
                    "endTime": "2027-03-14T04:00:00-04:00"}], "baltimore", output)
    event, = Calendar.from_ical(output.read_bytes()).walk("VEVENT")
    assert (event.decoded("DTEND") - event.decoded("DTSTART")).total_seconds() == 4 * 3600


def test_ics_preserves_existing_all_day_window(tmp_path):
    output = tmp_path / "all-day.ics"
    events_to_ics([{"name": "All-day", "allDay": True, "startDate": "2027-04-12T04:00:00Z",
                    "endTime": "2027-04-17T03:59:59Z"}], "baltimore", output)
    event, = Calendar.from_ical(output.read_bytes()).walk("VEVENT")
    assert event.decoded("DTSTART") == datetime(2027, 4, 12, 4, tzinfo=timezone.utc)
    assert event.decoded("DTEND") == datetime(2027, 4, 17, 3, 59, 59, tzinfo=timezone.utc)
