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

    holiday_happy_hour = source_named("Baltimore Tech Holiday Happy Hour 2026")
    assert "eventbrite.com/e/baltimore-tech-holiday-happy-hour" in holiday_happy_hour["url"]

    merry_murmuration = source_named("Merry Murmuration")
    assert "eventbrite.com/e/merry-murmuration" in merry_murmuration["url"]

    tech_party_tuesday = source_named("Tech Party Tuesday")
    assert tech_party_tuesday["url"] == "https://luma.com/p2vmc4zz"

    compound = source_named("The Compound Baltimore Events")
    assert compound["url"] == "https://www.thecompoundbaltimore.com/events"
    assert compound["source_kind"] == "web_events_page"
