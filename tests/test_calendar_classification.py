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


def test_art_and_music_are_classified_from_titles_and_descriptions():
    exhibition = {'name': 'Gallery Opening', 'tags': ['Culture']}
    concert = {'name': 'Friday Jazz Concert'}
    crossover = {'name': 'First Friday', 'description': 'Try pottery and printmaking, then enjoy live music and a DJ set.'}
    unrelated = {'name': 'Startup Networking', 'description': 'Refreshments and background music.'}

    enrich_event_tags_by_content([exhibition, concert, crossover, unrelated])

    assert exhibition['tags'] == ['Culture', 'Art']
    assert concert['tags'] == ['Music']
    assert crossover['tags'] == ['Art', 'Music']
    assert not unrelated.get('tags')


def test_government_hosts_take_precedence_and_keep_other_labels():
    events = [
        {'name': 'Housing Hearing', 'orgName': 'Baltimore City Council', 'tags': ['Politics', 'Community']},
        {'name': 'Democratic Party Forum', 'source_url': 'https://example.gov/calendar', 'tags': ['Politics']},
        {'name': 'Budget Meeting', 'organizer': {'name': 'Public Works', 'url': 'https://example.gov/public-works'}},
        {'name': 'Parks Open House', 'tags': ['MarylandGov', 'Politics']},
    ]
    enrich_event_tags_by_content(events)
    assert [event['tags'] for event in events] == [
        ['Community', 'Government'], ['Government'], ['Government'], ['MarylandGov', 'Government'],
    ]


def test_party_affiliation_and_nonpartisan_civic_events():
    events = [
        {'name': 'Mellon Forward Party Open House'},
        {'name': 'Community Picnic', 'organizers': [{'name': 'Baltimore Democratic Socialists of America'}]},
        {'name': 'Tech Party Tuesday', 'tags': ['Tech Community']},
        {'name': 'Volunteer Orientation', 'description': 'Hosted by the Green Party.'},
        {'name': 'Civic Tech Meetup', 'tags': ['Politics', 'Civic Tech', 'Policy']},
        {'name': 'Public Policy Panel', 'description': 'Speakers will discuss a Green Party proposal.'},
        {'name': 'Community Forum', 'location': {'name': 'City of Baltimore Town Hall'}},
    ]
    enrich_event_tags_by_content(events)
    assert [event.get('tags', []) for event in events] == [
        ['Politics'], ['Politics'], ['Tech Community', 'Politics'], ['Politics'],
        ['Civic Tech', 'Policy', 'Technology'], [], [],
    ]
