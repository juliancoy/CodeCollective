from baltimore.event_sources import sources
from genCalendar import enrich_event_tags_by_content


def enrich(event):
    enrich_event_tags_by_content([event])
    return event["tags"]


def test_environmental_civic_actions_are_in_environment_filter():
    events = [
        {"name": "Clean Water Committee Hearing", "description": "", "tags": ["Politics"]},
        {"name": "Climate Lobby Day", "description": "", "tags": ["Politics"]},
        {"name": "Chesapeake Bay Coalition Action", "description": "", "tags": ["Community Organizing"]},
    ]

    enrich_event_tags_by_content(events)

    assert all("Environment" in event["tags"] for event in events)


def test_pratt_events_only_get_environment_tag_for_environmental_content():
    storytime = {
        "name": "Baby & Toddler Storytime",
        "description": "Stories and songs at the Enoch Pratt Free Library.",
        "source_group": "Enoch Pratt Free Library Events",
        "tags": ["Government", "Community"],
    }
    composting = {
        "name": "Composting 101 at Filbert Street Garden",
        "description": "Learn how to compost food scraps.",
        "source_group": "Enoch Pratt Free Library Events",
        "tags": ["Government", "Community"],
    }

    assert "Environment" not in enrich(storytime)
    assert "Environment" in enrich(composting)


def test_pratt_sources_do_not_apply_environment_matching_tags_to_every_event():
    pratt = next(source for source in sources if source["name"] == "Enoch Pratt Free Library Events")

    assert "Infrastructure" not in pratt["tags"]
    assert "Safety" not in pratt["tags"]
    assert all(source["name"] != "Pratt Compassion Clothing Closet" for source in sources)
