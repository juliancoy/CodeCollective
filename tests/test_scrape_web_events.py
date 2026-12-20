import json
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import scrape_web_events


def test_growthzone_registration_uses_published_eastern_times():
    soup = BeautifulSoup('''
      <h1>Introduction to Biopharma Manufacturing</h1>
      <h3>January 12, 2027 9:00 AM - 12:45 PM ( EST )</h3>
      <div><h4>Description</h4><p>A session at the Training Center at Montgomery County is for students.</p></div>
    ''', 'html.parser')
    events = scrape_web_events._extract_events_from_page(soup, 'https://members.mdtechcouncil.com/ap/Events/Register/example')
    assert len(events) == 1
    assert events[0]['startDate'] == '2027-01-12T09:00:00-05:00'
    assert events[0]['endTime'] == '2027-01-12T12:45:00-05:00'
    assert events[0]['location']['name'] == 'Training Center at Montgomery County'


def test_eventive_only_imports_visible_dated_events():
    events = scrape_web_events._normalize_eventive_events({'events': [
        {'id': 'public', 'visibility': 'visible', 'name': 'Creative Tech Summit',
         'start_time': '2026-11-14T15:00:00.000Z', 'end_time': '2026-11-14T20:00:00.000Z',
         'venue': {'name': 'Parkway', 'address': 'Baltimore'}},
        {'id': 'hidden', 'visibility': 'hidden', 'name': 'Private', 'start_time': '2026-12-01'},
        {'id': 'undated', 'visibility': 'visible', 'name': 'Pass'},
    ]}, 'https://parkway.eventive.org/Public_Events_Calendar')
    assert len(events) == 1
    assert events[0]['url'].endswith('/Public_Events_Calendar/public')
    assert events[0]['startDate'] == '2026-11-14T15:00:00.000Z'
    assert events[0]['location']['address'] == 'Baltimore'


def test_builders_announcement_uses_event_days_instead_of_publication_date():
    soup = BeautifulSoup('''
        <h1>Builders Conference 2027 heads to Pittsburgh</h1>
        <time datetime="2026-11-09">November 9, 2026</time>
        <article class="entry"><div class="entry-content">
        <p>Join us May 19–21 in Pittsburgh.</p>
        <p>We will be hosted at Carnegie Mellon University, Pittsburgh.</p>
        </div></article>
    ''', 'html.parser')
    events = scrape_web_events._extract_events_from_page(soup, 'https://technical.ly/entrepreneurship/conference/')
    assert len(events) == 1
    assert events[0]['startDate'] == '2027-05-19'
    assert events[0]['endTime'] == '2027-05-21'
    assert events[0]['allDay'] is True


def test_hcc_calendar_cards_use_explicit_date_and_event_link():
    soup = BeautifulSoup('''
        <div class="post-body">
          <time datetime="2027-01-12 09:00:00 -0500">January 12</time>
          <a href="/a/calendar/2027/1#event-42">view all events</a>
          <div class="post--title"><h2>Office Hours</h2></div>
          <p><strong>Where:</strong> Hagerstown Community College</p>
          <div class="description">Meet an entrepreneur in residence.</div>
        </div>
        <div class="post-body"><h2>Not a calendar event</h2></div>
    ''', 'html.parser')
    events = scrape_web_events._extract_events_from_page(soup, 'https://incubatorhcc.com/events')
    assert len(events) == 1
    assert events[0]['name'] == 'Office Hours'
    assert events[0]['startDate'] == '2027-01-12T09:00:00-05:00'
    assert events[0]['url'] == 'https://incubatorhcc.com/a/calendar/2027/1#event-42'
    assert events[0]['location']['name'] == 'Hagerstown Community College'
    assert events[0]['endTime'] == ''


def test_parses_timezone_aware_ics_event():
    payload = b'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nSUMMARY:Park walk\r\nDTSTART:20991010T140000Z\r\nDTEND:20991010T150000Z\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n'
    events = scrape_web_events._parse_ics_events(payload, 'https://example.org/calendar')
    assert len(events) == 1
    assert events[0]['startDate'] == '2099-10-10T14:00:00+00:00'


def test_parses_wild_apricot_event_in_park_timezone():
    soup = BeautifulSoup('''
        <h1 class="SystemPageTitle">Park walk</h1>
        <li class="eventInfoStartDate"><div class="eventInfoBoxValue">11 Oct 2026</div></li>
        <li class="eventInfoStartTime"><div client-tz-item="America/New_York">11:00 AM - 3:00 PM</div></li>
        <li class="eventInfoLocation"><div class="eventInfoBoxValue">1920 Eagle Dr</div></li>
    ''', 'html.parser')
    events = scrape_web_events._extract_events_from_page(soup, 'https://example.org/event-1')
    assert len(events) == 1
    assert events[0]['startDate'] == '2026-10-11T11:00:00-04:00'
    assert events[0]['endTime'] == '2026-10-11T15:00:00-04:00'
    assert events[0]['location']['address'] == '1920 Eagle Dr'


def test_discovers_tockify_feed_from_embedded_calendar():
    soup = BeautifulSoup(
        '<div data-tockify-calendar="pattersonpark"></div>'
        '<div data-tockify-calendar="pattersonpark"></div>'
        '<div data-tockify-calendar="../invalid"></div>',
        'html.parser',
    )
    _, feeds = scrape_web_events._extract_candidate_links(
        soup, 'https://pattersonpark.com/parkcalendar'
    )
    assert feeds == ['https://tockify.com/api/feeds/ics/pattersonpark']


def test_extracts_wix_events_from_warmup_data():
    source_url = "https://www.blyssbaltimore.com/upcoming"
    payload = {
        "appsWarmupData": {
            "app": {
                "widget": {
                    "events": {
                        "events": [
                            {
                                "id": "event-1",
                                "title": "Park Social",
                                "description": "Come outside and play.",
                                "slug": "park-social-1",
                                "scheduling": {
                                    "config": {
                                        "startDate": "2026-06-27T21:00:00.000Z",
                                        "endDate": "2026-06-28T00:00:00.000Z",
                                    }
                                },
                                "location": {
                                    "name": "Latrobe Park",
                                    "address": "1627 E Fort Ave, Baltimore, MD 21230, USA",
                                    "fullAddress": {
                                        "city": "Baltimore",
                                        "subdivision": "MD",
                                        "postalCode": "21230",
                                        "country": "US",
                                        "geocode": {
                                            "latitude": 39.2669523,
                                            "longitude": -76.5933429,
                                        },
                                    },
                                },
                                "mainImage": {
                                    "url": "https://static.wixstatic.com/media/example.png"
                                },
                            }
                        ]
                    }
                }
            }
        }
    }
    html = (
        '<script type="application/json" id="wix-warmup-data">'
        f"{json.dumps(payload)}"
        "</script>"
    )

    soup = BeautifulSoup(html, "html.parser")
    events = scrape_web_events._extract_events_from_page(soup, source_url)

    assert len(events) == 1
    assert events[0]["name"] == "Park Social"
    assert events[0]["startDate"] == "2026-06-27T21:00:00.000Z"
    assert events[0]["endTime"] == "2026-06-28T00:00:00.000Z"
    assert events[0]["url"] == "https://www.blyssbaltimore.com/event-details/park-social-1"
    assert events[0]["location"]["name"] == "Latrobe Park"
    assert events[0]["location"]["city"] == "Baltimore"
    assert events[0]["imageUrl"] == "https://static.wixstatic.com/media/example.png"


def test_dated_text_does_not_turn_separators_or_buttons_into_events():
    html = """
    <div>October 31, 2026</div><span>|</span><span>10:00 am</span>
    <h1>ZooBOO! Presented by Fulton Bank</h1>
    <h2>LUNG FORCE Walk - New York</h2><div>May 15, 2027</div>
    <a>View Details</a>
    <h2>LUNG FORCE Walk - San Diego</h2><div>May 23, 2027</div>
    <a>View Details</a>
    """
    events = scrape_web_events._extract_events_from_page(
        BeautifulSoup(html, "html.parser"), "https://example.org/events"
    )
    assert all(event["name"] not in {"|", "View Details", "10:00 am"} for event in events)
    assert not any(event["startDate"].startswith("2026-10-31") for event in events)


def test_text_fallback_does_not_cross_into_next_dated_entry():
    soup = BeautifulSoup(
        "<p>May 15, 2027</p><a>View Details</a>"
        "<p>May 23, 2027</p><h2>Community Workshop</h2>",
        "html.parser",
    )
    events = scrape_web_events._extract_simple_dated_events(soup, "https://example.org")
    assert [(event["name"], event["startDate"]) for event in events] == [
        ("Community Workshop", "2027-05-23T00:00:00")
    ]


def test_dated_text_rejects_calendar_empty_messages_and_table_headers():
    soup = BeautifulSoup(
        "<p>December 18, 2026</p>"
        "<p>There were no events found matching your search criteria. Please search again.</p>"
        "<p>December 19, 2026</p><th>Start Date and Time</th><p>Event Name</p>"
        "<p>December 20, 2026</p><h2>Community Workshop</h2>",
        "html.parser",
    )
    events = scrape_web_events._extract_simple_dated_events(soup, "https://example.org")
    assert [event["name"] for event in events] == ["Community Workshop"]


def test_structured_events_prevent_spurious_text_fallback_duplicates():
    payload = {"@type": "Event", "name": "Community Workshop", "startDate": "2027-05-23T10:00:00-04:00"}
    soup = BeautifulSoup(
        f'<script type="application/ld+json">{json.dumps(payload)}</script>'
        '<p>May 23, 2027</p><h2>Community Workshop</h2>',
        "html.parser",
    )
    events = scrape_web_events._extract_events_from_page(soup, "https://example.org")
    assert len(events) == 1
    assert events[0]["startDate"] == payload["startDate"]


def test_nava_utc_range_and_baltimore_scope():
    html = '''<meta property="og:title" content="Open Source Summit: AI Futures | Nava">
    <p>Event Date</p><p>October 14, 2026 at 3:30–11:30 PM UTC</p>
    <p>Location</p><div>Baltimore Museum of Art</div>'''
    events = scrape_web_events._extract_events_from_page(
        BeautifulSoup(html, 'html.parser'), 'https://www.navapbc.com/events/summit')
    assert len(events) == 1
    assert events[0]['startDate'] == '2026-10-14T15:30:00+00:00'
    assert events[0]['endTime'] == '2026-10-14T23:30:00+00:00'
    assert events[0]['name'] == 'Open Source Summit: AI Futures'
    assert scrape_web_events._extract_nava_event(
        BeautifulSoup(html.replace('Baltimore Museum of Art', 'New York'), 'html.parser'),
        'https://www.navapbc.com/events/summit') == []
    assert scrape_web_events._extract_nava_event(
        BeautifulSoup(html.replace('October 14, 2026', 'TBD'), 'html.parser'),
        'https://www.navapbc.com/events/summit') == []


def test_hub_microdata_preserves_explicit_timezone():
    soup = BeautifulSoup('''<article itemscope itemtype="https://schema.org/Event">
    <h1 itemprop="name">AI symposium</h1>
    <meta itemprop="startDate" content="2026-10-27T09:00:00-04:00">
    <meta itemprop="endDate" content="2026-10-27T20:00:00-04:00">
    <div itemprop="location">Bloomberg Student Center</div></article>''', 'html.parser')
    events = scrape_web_events._extract_events_from_page(soup, 'https://hub.jhu.edu/events/example/')
    assert len(events) == 1
    assert events[0]['startDate'] == '2026-10-27T09:00:00-04:00'
    assert events[0]['endTime'] == '2026-10-27T20:00:00-04:00'


def test_location_filter_excludes_other_cities(monkeypatch):
    class Response:
        text = '<script type="application/ld+json">'+json.dumps([
            {'@type':'Event','name':'Local','startDate':'2026-11-12T08:00:00-05:00','location':'Baltimore'},
            {'@type':'Event','name':'Elsewhere','startDate':'2026-11-12T08:00:00-05:00','location':'Washington, DC'},
        ])+'</script>'
        def raise_for_status(self):
            pass
    monkeypatch.setattr(scrape_web_events, 'polite_get', lambda *a, **k: Response())
    from genCalendar import apply_source_metadata

    source = {"url": "https://example.org", "location_pattern": "Baltimore"}
    events = scrape_web_events.parse_web_events_page(source["url"])
    assert [e["name"] for e in apply_source_metadata(events, source)] == ["Local"]
    source["title_pattern"] = "Cybersecurity"
    assert apply_source_metadata(events, source) == []


def test_medtech_week_cards_keep_headings_instead_of_addresses(monkeypatch):
    def fetch(*_args, **_kwargs):
        class Response:
            text = '''
              <div class="added-txt-spacing-div">
                <h1 class="event-list-heading">Anchor Ventures Speaker Series</h1>
                <p class="paragraph">April 14, 2027</p>
                <div class="text-block-2">1812 Ashland Ave., Baltimore</div>
                <a href="/events/anchor-ventures">View event info</a>
              </div>
            '''

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(scrape_web_events, 'polite_get', fetch)
    events = scrape_web_events.parse_web_events_page('https://www.marylandmedtechweek.com/events')
    assert [(event['name'], event['startDate'], event['url']) for event in events] == [
        ('Anchor Ventures Speaker Series', '2027-04-14', 'https://www.marylandmedtechweek.com/events/anchor-ventures'),
    ]


def test_eo_baltimore_reads_published_local_time_and_omits_inconsistent_end():
    soup = BeautifulSoup('''
      <h1>Business Master Class</h1>
      <h2>Time and Place:</h2>
      <h2>January 11, 2027 12:00 pm</h2>
      <h2>End:January 16, 2027 1:00 pm</h2>
      <h2>VIRTUAL</h2>
    ''', 'html.parser')
    [event] = scrape_web_events._extract_events_from_page(soup, 'https://eobaltimore.org/event/business-master-class/')
    assert event['name'] == 'Business Master Class'
    assert event['startDate'] == '2027-01-11T12:00:00-05:00'
    assert event['endTime'] == ''


def test_bsidescharm_runs_on_the_published_days_without_assumed_hours():
    soup = BeautifulSoup("""
      <h4 class="uagb-heading-text">24-25 April 2027&#8203;</h4>
      <p class="uagb-desc-text">Sheraton Baltimore North, Towson, MD</p>
    """, "html.parser")
    [event] = scrape_web_events._extract_bsidescharm(soup, "https://bsidescharm.org/")
    assert (event["name"], event["startDate"], event["endTime"], event["allDay"]) == (
        "BSidesCharm 2027", "2027-04-24", "2027-04-25", True,
    )
