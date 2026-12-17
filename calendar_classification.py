"""Deterministic, additive event classification from text and known hosts.

A match in a title contributes 3 points, a description 2, and a known host
4; 3 points are required. Two different description signals can therefore
combine, while one incidental mention does not classify an event. Existing
source tags are retained. Host rules use explicit organization names, not a
broad publisher such as a library that hosts many kinds of events.
"""
import html
import re

THRESHOLD = 3
RULES = {
    'Play': [
        r'\b(?:board\s*games?|card games?|video\s*games?|gaming lounge|gaming night|game night|game day|playdates?|playtime|play activities|free play)\b',
        r'\b(?:trivia|karaoke|pickleball|kickball|volleyball|basketball|soccer|softball|flag football|table tennis|ping pong|bingo|chess|dungeons\s*(?:&|and)\s*dragons)\b',
        r'\b(?:nintendo switch|switch games?|ps5|playstation|xbox)\b',
        r'\b(?:recreational sports?|sports leagues?|pickup games?)\b',
    ],
    'Technology': [
        r'\b(?:artificial intelligence|machine learning|cybersecurity|data science|robotics|robot|robots|engineering|engineers?|3d print(?:ing|ed|er)?|computer programming|coding|software development|web development|tech(?:nology)? meetup)\b',
        r'\b(?:steam|stem)\b',
        r'\b(?:microsoft (?:outlook|onedrive|teams|excel|word)|google workspace|computer skills|digital literacy)\b',
        r'\b(?:ai|devops|python|javascript)\b',
    ],
}
HOST_RULES = {
    'Technology': [r'\b(?:national society of black engineers|national black engineers society|nsbe)(?:\b|$)'],
    'Play': [r'\bvolo sports\b'],
}
COMPILED = {category: [re.compile(p, re.I) for p in patterns] for category, patterns in RULES.items()}
HOST_COMPILED = {category: [re.compile(p, re.I) for p in patterns] for category, patterns in HOST_RULES.items()}


def _text(value):
    if isinstance(value, dict):
        return _text(value.get('name', ''))
    if isinstance(value, (list, tuple)):
        return ' '.join(_text(item) for item in value)
    return html.unescape(re.sub(r'<[^>]*>', ' ', str(value or '')))


def classify_event(event):
    """Return scores and categories; repeated occurrences do not inflate scores."""
    title = _text(event.get('name') or event.get('title'))
    description = _text(event.get('description'))
    hosts = ' '.join(_text(event.get(key)) for key in (
        'organizer', 'organizers', 'host', 'hosts', 'org_name', 'orgName', 'source_group', 'group_name'
    ))
    scores = {}
    for category, patterns in COMPILED.items():
        title_hits = sum(bool(pattern.search(title)) for pattern in patterns)
        description_hits = len({match.group(0).lower() for pattern in patterns for match in pattern.finditer(description)})
        host_hit = any(pattern.search(hosts) for pattern in HOST_COMPILED.get(category, []))
        scores[category] = 3 * title_hits + 2 * description_hits + 4 * host_hit
        if category == "Play" and re.search(r"\b(?:playtime|playdates?|board\s*games?|card games?|video\s*games?|switch games?)\b", description, re.I):
            scores[category] += 1
    return {category: score for category, score in scores.items() if score >= THRESHOLD}
