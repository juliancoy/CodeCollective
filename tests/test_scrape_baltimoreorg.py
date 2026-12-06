from datetime import datetime

from baltimore.scrape_baltimoreorg import TIMEZONE, _parse_event_detail


class _Response:
    text = """
        <script>
        var google_info = {
          "name": "Hanukkah in the Harbor",
          "description": "Annual Inner Harbor Menorah Lighting",
          "startDate": "December 6, 2026",
          "endDate": "December 14, 2026"
        }
        jQuery(document).ready(function () {});
        </script>
        <p>December 14, 2026 | 5:00 pm - 7:00 pm</p>
    """

    def raise_for_status(self):
        return None


class _Session:
    def get(self, _url, timeout):
        assert timeout > 0
        return _Response()


def test_date_only_structured_start_keeps_its_date_when_display_supplies_time():
    event = _parse_event_detail("https://example.com/event", _Session(), "scrape-time")

    assert datetime.fromisoformat(event["startDate"]) == datetime(2026, 12, 6, 17, tzinfo=TIMEZONE)
    assert datetime.fromisoformat(event["endTime"]) == datetime(2026, 12, 6, 19, tzinfo=TIMEZONE)
