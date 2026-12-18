"""Deterministic, additive event classification from text and known hosts.

A match in a title contributes 3 points, a description 2, and a known host
4; 3 points are required. Two different description signals can therefore
combine, while one incidental mention does not classify an event. Existing
source tags are retained except for the Government and Politics split. Host rules use explicit organization names, not a
broad publisher such as a library that hosts many kinds of events.
"""
import html
import re
from urllib.parse import urlsplit

THRESHOLD = 3
RULES = {
    'Play': [
        r'\b(?:board\s*games?|card games?|video\s*games?|gaming lounge|gaming night|game night|game day|playdates?|playtime|play activities|free play)\b',
        r'\b(?:trivia|karaoke|pickleball|kickball|volleyball|basketball|soccer|softball|flag football|table tennis|ping pong|bingo|chess|dungeons\s*(?:&|and)\s*dragons)\b',
        r'\b(?:nintendo switch|switch games?|ps5|playstation|xbox)\b',
        r'\b(?:recreational sports?|sports leagues?|pickup games?)\b',
    ],
    'Art': [
        r'\b(?:art shows?|art exhibitions?|art exhibits?|art fairs?|art markets?|visual arts?|public art|gallery openings?|gallery talks?|gallery tours?|artist talks?|open studios?)\b',
        r'\b(?:painting|drawing|printmaking|sculpture|ceramics|pottery|watercolor|collage|photography|life drawing|figure drawing|sketching|mural(?:s)?)\b',
        r'\b(?:art workshops?|art classes?|art making|artmaking|paint and sip|paint & sip)\b',
    ],
    'Music': [
        r'\b(?:concerts?|recitals?|live music|music festivals?|music workshops?|music lessons?|album releases?|listening parties|jam sessions?|karaoke|dj sets?|songwriting)\b',
        r'\b(?:orchestras?|symphon(?:y|ies)|choirs?|chorales?|string quartets?|chamber music|a cappella)\b',
        r'\b(?:jazz|bluegrass|hip[- ]hop|gospel music|classical music|folk music|rock music|electronic music|opera)\b',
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


HOST_FIELDS = ('organizer', 'organizers', 'host', 'hosts', 'org_name', 'orgName', 'source_group', 'group_name')
GOVERNMENT_HOST = re.compile(
    r"\b(?:city|county|town|borough|state)\s+(?:government|council|commissioners|department of)\b"
    r"|^\s*(?:(?:state of|city of|town of|county of)\s+|(?:office of (?:the )?)?(?:mayor|governor)(?:'s office)?\b)"
    r"|^\s*(?:maryland|u\.?s\.?|united states)\s+(?:department|commission|bureau|agency)\s+of\b"
    r"|\bcounty public (?:schools|library)\b",
    re.I,
)
PARTY = (
    r"\b(?:(?:(?:maryland|mellon) )?forward party|democratic socialists of america|dsa|tech party"
    r"|green party|democratic party|republican party|libertarian party|working families party"
    r"|(?:democratic|republican) (?:central committee|committee|club|caucus|national convention)"
    r"|political part(?:y|ies)|partisan caucus)\b"
)
PARTY_NAME = re.compile(PARTY, re.I)
PARTY_HOST = re.compile(r"\b(?:hosted|organized|presented|sponsored|endorsed) by\s+(?:the\s+)?" + PARTY, re.I)
GOVERNMENT_TAGS = {'government', 'marylandgov'}
CIVIC_TAGS = GOVERNMENT_TAGS | {'politics'}


def _text(value):
    if isinstance(value, dict):
        return _text(value.get('name', ''))
    if isinstance(value, (list, tuple)):
        return ' '.join(_text(item) for item in value)
    return html.unescape(re.sub(r'<[^>]*>', ' ', str(value or '')))


def _government_url(value):
    if not isinstance(value, str):
        return False
    try:
        hostname = urlsplit(value).hostname or ''
    except ValueError:
        return False
    return hostname.endswith(('.gov', '.state.md.us', '.legistar.com'))


def _organizer_urls(value):
    if isinstance(value, dict):
        yield value.get('url')
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _organizer_urls(item)


def civic_category(event, title, description):
    tags = {str(tag).strip().casefold() for tag in event.get('tags') or []}
    hosts = [_text(event.get(key)) for key in HOST_FIELDS]
    urls = [event.get(key) for key in ('source_url', 'source', 'url')]
    urls.extend(url for key in HOST_FIELDS for url in _organizer_urls(event.get(key)))
    if (
        GOVERNMENT_TAGS & tags
        or any(GOVERNMENT_HOST.search(host) for host in hosts)
        or any(_government_url(url) for url in urls)
    ):
        return 'Government'
    if any(PARTY_NAME.search(text) for text in [title, *hosts]) or PARTY_HOST.search(description):
        return 'Politics'
    return None


def classify_event(event):
    """Return scores and categories; repeated occurrences do not inflate scores."""
    title = _text(event.get('name') or event.get('title'))
    description = _text(event.get('description'))
    hosts = ' '.join(_text(event.get(key)) for key in HOST_FIELDS)
    scores = {}
    for category, patterns in COMPILED.items():
        title_hits = sum(bool(pattern.search(title)) for pattern in patterns)
        description_hits = len({match.group(0).lower() for pattern in patterns for match in pattern.finditer(description)})
        host_hit = any(pattern.search(hosts) for pattern in HOST_COMPILED.get(category, []))
        scores[category] = 3 * title_hits + 2 * description_hits + 4 * host_hit
        if category == "Play" and re.search(r"\b(?:playtime|playdates?|board\s*games?|card games?|video\s*games?|switch games?)\b", description, re.I):
            scores[category] += 1
    civic = civic_category(event, title, description)
    if civic:
        scores[civic] = 4
    return {category: score for category, score in scores.items() if score >= THRESHOLD}


def classified_tags(event, tags=None):
    """Apply content labels and replace any stale civic classification."""
    categories = classify_event(event)
    original = (event.get('tags') or []) if tags is None else tags
    kept = []
    for tag in original:
        normalized = str(tag).strip().casefold()
        if normalized not in CIVIC_TAGS or (
            normalized == 'marylandgov' and 'Government' in categories
        ) or tag in categories:
            kept.append(tag)
    return list(dict.fromkeys([*kept, *categories]))
