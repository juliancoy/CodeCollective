"""Regression tests for community-network calendar sources."""

from datetime import datetime
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo

from baltimore.event_sources import sources
from baltimore.scrape_community_networks import (
    BALTIMORE_2600_HANDLE, parse_barc_calendar, parse_baltimore2600_feed,
)

TZ = ZoneInfo("America/New_York")
NOW = datetime(2026, 12, 27, tzinfo=TZ)


def post(text, created="2026-12-22T22:10:00Z", handle=BALTIMORE_2600_HANDLE, rkey="3abc"):
    return {"post": {"author": {"handle": handle},
                     "uri": "at://did:plc:test/app.bsky.feed.post/" + rkey,
                     "record": {"text": text, "createdAt": created}}}


class CommunityNetworkSources(unittest.TestCase):
    def test_barc_list_uses_official_evening_time_not_placeholder_midnight(self):
        html = """
        <article><h3>W3FT BARC Monthly Meeting</h3>
          <div>January 6, 2027 @ 12:00 am - 8:00 pm</div></article>
        <article><h3>Jan VHF</h3><div>January 16, 2027</div></article>
        <article><h3>W3FT BARC Monthly Meeting</h3>
          <div>February 3, 2027 @ 12:00 am - 8:00 pm</div></article>
        <article><h3>CANCELLED W3FT BARC Monthly Meeting</h3>
          <div>March 3, 2027 @ 12:00 am - 8:00 pm</div></article>
        """
        events = parse_barc_calendar(html)
        self.assertEqual([e["startDate"] for e in events],
                         ["2027-01-06T19:00:00-05:00", "2027-02-03T19:00:00-05:00"])
        self.assertEqual(events[0]["endTime"], "2027-01-06T20:00:00-05:00")
        self.assertEqual(events[0]["location"]["name"], "Online (Zoom)")

    def test_bluesky_cross_year_explicit_announcement_and_no_invented_venue(self):
        payload = {"feed": [post("Texting without cell service: our first Baltimore 2600 meeting. "
                                 "Friday, February 5, 5 to 8 PM, place to come.")]}
        events = parse_baltimore2600_feed(payload, now=NOW)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["startDate"], "2027-02-05T17:00:00-05:00")
        self.assertEqual(events[0]["endTime"], "2027-02-05T20:00:00-05:00")
        self.assertIn("venue to be announced", events[0]["location"]["name"])
        self.assertTrue(events[0]["url"].endswith("/post/3abc"))

    def test_bluesky_newest_update_and_cancellation(self):
        older = post("Baltimore 2600 meeting: February 5, 5 to 8 PM, place to come.")
        newer = post("Baltimore 2600 meeting: February 5, 5–8 PM. Venue: Community space.",
                     created="2026-12-26T20:00:00Z")
        events = parse_baltimore2600_feed({"feed": [newer, older]}, now=NOW)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["location"]["name"], "Community space")
        canceled = post("Baltimore 2600 meeting February 5 cancelled.",
                        created="2026-12-27T15:00:00Z")
        self.assertEqual(parse_baltimore2600_feed({"feed": [older, canceled, newer]}, now=NOW), [])

    def test_unrelated_undated_ambiguous_and_reposted_content_is_ignored(self):
        recent = post("Baltimore 2600 meeting February 5, 5 to 8 PM.")
        recent["reason"] = {"$type": "app.bsky.feed.defs#reasonRepost"}
        items = [
            recent,
            post("February 5, 5 to 8 PM meetup", handle="other.bsky.social"),
            post("We meet first Fridays at 5 to 8 PM."),
            post("Meeting January 1 moved to February 5, 5 to 8 PM."),
            post("Meeting February 5, 5 to 8 PM.", created="2026-02-06T20:00:00Z"),
        ]
        self.assertEqual(parse_baltimore2600_feed({"feed": items}, now=NOW), [])

    def test_sources_registered_in_the_daily_calendar(self):
        by_name = {s["name"]: s for s in sources}
        self.assertEqual(by_name["Baltimore Amateur Radio Club"]["source_kind"], "barc_meetings")
        self.assertEqual(by_name["Baltimore 2600"]["source_kind"], "baltimore2600_bluesky")
        self.assertEqual(by_name["Project Waves"]["url"], "https://www.projectwaves.net/")
        self.assertEqual(by_name["Digital Harbor Foundation"]["url"], "https://digitalharbor.org/")
        root = Path(__file__).resolve().parents[1]
        self.assertIn("baltimore.scrape_digitalequitybaltimore",
                      (root / "baltimore/gen_calendar.py").read_text())
        dispatch = (root / "genCalendar.py").read_text()
        self.assertIn('"barc_meetings":', dispatch)
        self.assertIn('"baltimore2600_bluesky":', dispatch)


if __name__ == "__main__":
    unittest.main()
