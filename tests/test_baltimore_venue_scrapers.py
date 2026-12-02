from baltimore.event_sources import sources as baltimore_sources
from baltimore.extra_event_sources import sources as extra_sources
from baltimore.scrape_baltsistercities import parse_single_time, scrape_baltimore_events
from baltimore.scrape_bccenter import _parse_event_page


def test_convention_center_uses_event_heading_instead_of_site_heading():
    html = """
        <title>International Conference on ADHD</title>
        <h1>Baltimore Convention Center</h1>
        <h1 itemprop="name">International Conference on ADHD</h1>
        <meta itemprop="startDate" content="2026-12-03">
        <meta itemprop="endDate" content="2026-12-05">
        <div class="listingPageLocationDetails">
          <a itemprop="location">Baltimore Convention Center</a>
        </div>
    """

    event = _parse_event_page(
        html,
        "https://www.bccenter.org/events/2026/international-conference-on-adhd",
    )

    assert event["name"] == "International Conference on ADHD"


def test_sister_cities_does_not_turn_time_label_into_an_event():
    html = """
        <h2 class="wp-block-heading">December 2, 2026</h2>
        <h3 class="wp-block-heading">Maryland State of the Ports</h3>
        <p><strong>Time:</strong> 3:30pm – 7:30pm</p>
        <p><strong>Address:</strong> 701 E Pratt St, Baltimore, MD</p>
        <hr>
    """

    events = scrape_baltimore_events(html_content=html)

    assert [event["name"] for event in events] == ["Maryland State of the Ports"]
    assert events[0]["startDate"] == "2026-12-02T15:30:00-05:00"
    assert events[0]["endDate"] == "2026-12-02T19:30:00-05:00"


def test_sister_cities_time_ignores_date_numbers_before_the_hour():
    assert parse_single_time("Sun, January 24, 2027 | 7pm") == (19, 0)


def test_dedicated_scrapers_are_not_duplicated_as_generic_sources():
    urls = {source["url"].rstrip("/") for source in baltimore_sources + extra_sources}

    assert "https://www.bccenter.org/events" not in urls
    assert "https://baltimoresistercities.org/events" not in urls
