from baltimore.event_sources import sources


def source_named(name):
    return next(source for source in sources if source["name"] == name)


def test_received_event_calendars_are_official_scrape_sources():
    welcome_week = source_named("Baltimore Welcome Week")
    assert welcome_week["url"] == "https://luma.com/baltimorewelcomeweek"

    hbcuniverse = source_named("HBCUniverse Summit")
    assert hbcuniverse["url"] == "https://www.eventnoire.com/events/hbcuniverse-summit-2027"
    assert hbcuniverse["source_kind"] == "web_events_page"
    assert hbcuniverse["title_pattern"] == r"^HBCUniverse Summit 2027$"
