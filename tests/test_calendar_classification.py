from calendar_classification import classify_event
from genCalendar import enrich_event_tags_by_content
from scrape_web_events import _normalize_event_schema


def test_pratt_game_titles_and_descriptions_are_play():
    for event in [
        {'name': 'Gaming Lounge', 'description': 'Board games and video games.'},
        {'name': 'Switch It Up', 'description': 'Enjoy fun, family-friendly Switch games at the library.'},
        {'name': 'Baby and Toddler Storytime', 'description': 'Stories, movement, play, and songs. Playtime follows.'},
        {'name': 'TikTok Trending Music Trivia'},
    ]:
        assert 'Play' in classify_event(event)


def test_host_classification_and_combined_description_signals():
    assert 'Technology' in classify_event({'name': 'Fall Into Good Vibes', 'org_name': 'NSBE Baltimore'})
    assert 'Technology' in classify_event({'name': 'Social', 'hosts': [{'name': 'National Society of Black Engineers'}]})
    assert 'Technology' in classify_event({'name': 'Hands on', 'description': 'Build a robot and learn coding.'})
    assert 'Technology' not in classify_event({'name': 'Social', 'description': 'Meet an engineer.'})
    assert 'Play' not in classify_event({'name': 'Tenant Rights', 'description': 'Learn how the rules of the game apply.'})


def test_existing_tags_are_preserved_and_classification_is_idempotent():
    event = {'name': 'Gaming Lounge', 'tags': ['Culture'], 'org_name': 'NSBE Baltimore'}
    enrich_event_tags_by_content([event])
    enrich_event_tags_by_content([event])
    assert event['tags'] == ['Culture', 'Play', 'Technology']


def test_schema_preserves_multiple_organizers_for_classification():
    event = _normalize_event_schema({'@type': 'Event', 'name': 'Social', 'startDate': '2027-01-01', 'organizer': [{'name': 'National Society of Black Engineers'}, {'name': 'Library'}]}, 'https://example.org')
    assert 'Technology' in classify_event(event)
