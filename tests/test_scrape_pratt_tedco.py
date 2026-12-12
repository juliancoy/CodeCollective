from datetime import date

from bs4 import BeautifulSoup

from baltimore import scrape_pratt, scrape_tedco


def test_pratt_keeps_separate_sessions_and_venue():
    event = {
        "title": "AI 101: The Basics",
        "localist_url": "https://calendar.prattlibrary.org/event/ai-101",
        "status": "live",
        "location_name": "Central Library",
        "address": "400 Cathedral Street, Baltimore, MD",
        "event_instances": [
            {"event_instance": {"id": 31, "start": "2027-01-12T10:30:00-05:00", "end": "2027-01-12T12:30:00-05:00"}},
            {"event_instance": {"id": 32, "start": "2027-02-23T10:30:00-05:00", "end": "2027-02-23T12:30:00-05:00"}},
        ],
    }
    parsed = scrape_pratt.parse_events({"events": [{"event": event}, {"event": dict(event, status="canceled")}]})
    assert [e["id"] for e in parsed] == ["pratt_31", "pratt_32"]
    assert [e["startDate"] for e in parsed] == ["2027-01-12T15:30:00+00:00", "2027-02-23T15:30:00+00:00"]
    assert parsed[0]["endTime"] == "2027-01-12T17:30:00+00:00"
    assert parsed[0]["name"] == "AI 101: The Basics at Central Library"
    assert parsed[0]["location"]["address"] == "400 Cathedral Street, Baltimore, MD"
    assert parsed[0]["tags"] == ["AI"]
    non_ai = scrape_pratt.parse_events({"events": [{"event": dict(event, title="Email Basics")}]})
    assert non_ai[0]["tags"] == []


def test_pratt_filters_computer_classes_and_paginates(monkeypatch):
    requests = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"events": [], "page": {"next_page": 2 if len(requests) == 1 else None}}

    def get(session, url, params):
        assert url == scrape_pratt.FEED_URL
        assert params["type[]"] == 24058
        requests.append(params["page"])
        return Response()

    monkeypatch.setattr(scrape_pratt, "polite_get", get)
    assert scrape_pratt.scrape_events() == []
    assert requests == [1, 2]


def test_tedco_future_month_rows_and_next_page():
    soup = BeautifulSoup("""
        <div class="calendar-view-day">
          <time datetime="2026-12-10EST00:00:00">10</time>
          <li class="calendar-view-day__row"><a href="/event/past">Past</a></li>
        </div>
        <div class="calendar-view-day">
          <time datetime="2026-12-16EST00:00:00">16</time>
          <li class="calendar-view-day__row"><a href="/event/forum">Forum</a></li>
          <li class="calendar-view-day__row"><a href="/event/forum">Forum again</a></li>
          <li class="calendar-view-day__row"><a href="https://another.example/event/forum">Another site</a></li>
        </div>
        <li class="pager__next"><a href="?calendar_timestamp=1798779600">January</a></li>
    """, "html.parser")
    links, next_page = scrape_tedco.calendar_links(soup, scrape_tedco.CALENDAR_URL, date(2026, 12, 12))
    assert links == ["https://www.tedcomd.com/event/forum"]
    assert next_page == "https://www.tedcomd.com/events-calendar?calendar_timestamp=1798779600"


def test_tedco_business_event_details_and_utc():
    soup = BeautifulSoup("""
        <main><div class="ckeditor"><p>Talk with the TEDCO team.</p></div></main>
        <script type="application/ld+json">{
          "@graph": [
            {"@type":"WebPage"},
            {"@type":"BusinessEvent", "name":"Investment Open Forum",
              "startDate":"2026-12-16T10:00:00-05:00",
              "endDate":"2026-12-16T11:00:00-05:00",
              "location":{"@type":"Place", "name":"Virtual"},
              "image":{"@type":"ImageObject", "url":"/images/forum.png"}
            }
          ]
        }</script>
    """, "html.parser")
    url = "https://www.tedcomd.com/event/forum"
    event = scrape_tedco.parse_event(soup, url)
    assert event["startDate"] == "2026-12-16T15:00:00+00:00"
    assert event["endTime"] == "2026-12-16T16:00:00+00:00"
    assert event["location"] == {"name": "Virtual", "address": ""}
    assert event["description"] == "Talk with the TEDCO team."
    assert event["imageUrl"] == "https://www.tedcomd.com/images/forum.png"
    assert event["id"] == scrape_tedco.parse_event(soup, url)["id"]


def test_tedco_uses_canonical_ticket_url_for_syndicated_events():
    soup = BeautifulSoup("""
        <main><a href="https://www.eventbrite.com/e/sample-123?aff=abc#venue">Register Now</a></main>
        <script type="application/ld+json">{
          "@type":"BusinessEvent", "name":"Partner event", "startDate":"2027-02-04T08:00:00-05:00",
          "location":{"name":["Campus", "Baltimore County"], "address":{"streetAddress":"1 Main St"}}
        }</script>
    """, "html.parser")
    event = scrape_tedco.parse_event(soup, "https://www.tedcomd.com/event/partner-event")
    assert event["url"] == "https://www.eventbrite.com/e/sample-123"
    assert event["location"] == {"name": "Campus, Baltimore County", "address": "1 Main St"}
