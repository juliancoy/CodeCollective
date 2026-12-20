import unittest
import json
from unittest.mock import Mock, patch

from genCalendar import collect_west_virginia_events, fetch_events_from_source, _route_multicity_events_to_city


class CalendarSourceFailureTests(unittest.TestCase):
    @patch("scrape_eventbrite.polite_get")
    def test_eventbrite_modern_layout_keeps_future_event_and_cancellation_status(self, get):
        from scrape_eventbrite import parse_eventbrite_event
        event = {'@type': 'SocialEvent', 'name': 'Holiday Happy Hour',
                 'startDate': '2026-12-09T17:00:00-05:00',
                 'endDate': '2026-12-09T20:00:00-05:00',
                 'url': 'https://www.eventbrite.com/e/event-tickets-123',
                 'eventStatus': 'https://schema.org/EventCancelled',
                 'location': {'name': 'Checkerspot', 'address': {'streetAddress': 'Baltimore, MD'}}}
        response = Mock()
        response.text = '<h1 class="new-layout">Holiday Happy Hour</h1>' + '<script type="application/ld+json">' + json.dumps(event) + '</script>'
        get.return_value = response
        events = parse_eventbrite_event(event['url'])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['startDate'], event['startDate'])
        self.assertEqual(events[0]['location']['name'], 'Checkerspot')
        self.assertEqual(events[0]['status'], 'CANCELLED')

    def test_upskilling_feed_is_shared_and_baltimore_event_routes_to_baltimore(self):
        from dc.event_sources import sources as dc_sources
        from multicity.event_sources import sources as shared_sources
        url = 'https://luma.com/theupskillinglabs'
        self.assertEqual(sum(s['url'] == url for s in shared_sources), 1)
        self.assertFalse(any(s['url'] == url for s in dc_sources))
        event = {'name': 'AI Upskilling for Healthcare Careers',
                 'startDate': '2026-12-10T22:00:00Z',
                 'location': {'name': 'University of Maryland BioPark',
                              'address': '801 W Baltimore St, Baltimore, MD 21201, USA'}}
        self.assertEqual(len(_route_multicity_events_to_city([event], 'baltimore')), 1)
        self.assertEqual(_route_multicity_events_to_city([event], 'dc'), [])

    @patch("scrape_1mc.polite_get")
    def test_one_million_cups_app_shell_reports_unavailable_data(self, get):
        response = Mock()
        response.text = '<script src="/s/sfsites/app.js"></script><div>Loading</div>'
        get.return_value = response
        source = {
            "url": "https://www.1millioncups.com/s/account/0014W000039mdtnQAA/baltimore-md",
            "source_kind": "one_million_cups",
        }
        events, unmatched, errors = fetch_events_from_source(source, "baltimore")
        self.assertEqual(events, [])
        self.assertEqual(unmatched, [])
        self.assertEqual(len(errors), 1)
        self.assertIn("event data unavailable", errors[0]["error"])

    @patch("genCalendar.scrape_luma_calendar.scrape")
    def test_regional_luma_source_filters_to_baltimore(self, scrape):
        scrape.return_value = [
            {"name": "Baltimore mixer", "location": {"city": "Baltimore"}},
            {"name": "New York mixer", "location": {"city": "New York"}},
        ]
        source = {
            "url": "https://luma.com/calendar/cal-example",
            "source_kind": "luma_calendar",
            "location_pattern": r"\bBaltimore\b",
        }
        events, unmatched, errors = fetch_events_from_source(source, "baltimore")
        self.assertEqual([event["name"] for event in events], ["Baltimore mixer"])
        self.assertEqual((unmatched, errors), ([], []))

    @patch("genCalendar.scrape_tribe.scrape")
    def test_tribe_source_uses_api_feed_and_public_event_page(self, scrape):
        scrape.return_value = [
            {
                "name": "Community LEAD Conversation",
                "startDate": "2026-07-30T18:00:00-04:00",
            }
        ]
        source = {
            "name": "Young, Gifted & Green Events",
            "url": "https://www.younggiftedgreen.org/events/",
            "feed_url": "https://www.younggiftedgreen.org/wp-json/tribe/events/v1/events?per_page=50",
            "source_kind": "tribe_events",
            "orgImageUrl": "https://www.younggiftedgreen.org/favicon.png",
            "tags": ["Environment", "Safety"],
        }

        events, unmatched, errors = fetch_events_from_source(source, "baltimore")

        scrape.assert_called_once_with(source["feed_url"])
        self.assertEqual(unmatched, [])
        self.assertEqual(errors, [])
        self.assertEqual(events[0]["source_url"], source["url"])
        self.assertEqual(events[0]["source_group"], source["name"])
        self.assertEqual(events[0]["tags"], source["tags"])

    @patch("genCalendar.scrape_ics.fetch_calendar_events", side_effect=RuntimeError("blocked"))
    def test_west_virginia_ics_failure_is_logged_without_aborting(self, _fetch_events):
        error_logger = Mock()

        events = collect_west_virginia_events(error_logger=error_logger)

        self.assertEqual(events, [])
        error_logger.assert_called_once()
        self.assertEqual(error_logger.call_args.args[0], "city_collect")
        self.assertIsInstance(error_logger.call_args.args[1], RuntimeError)
        self.assertEqual(
            error_logger.call_args.kwargs["scraper"],
            "scrape_ics.fetch_calendar_events",
        )


if __name__ == "__main__":
    unittest.main()


def test_organizer_pages_match_aliases_only_for_the_same_session():
    from genCalendar import duplicate_match_score, apply_source_metadata

    event = {"name": "Bmore Tech Week 2027", "url": "https://www.bmoretechweek.com/",
             "startDate": "2027-04-26T04:00:00Z"}
    alias = dict(event, name="Baltimore Tech Week", url="https://bmoretechweek.com",
                 startDate="2027-04-26T00:00:00-04:00")
    assert duplicate_match_score(event, alias) is not None
    assert duplicate_match_score(event, dict(alias, startDate="2027-04-27T04:00:00Z")) is None
    event["name"] = "Rockaway Bound &#038; Forsyth"
    assert apply_source_metadata([event], {})[0]["name"] == "Rockaway Bound & Forsyth"
