"""Extract the dated Baltimore program cards rendered by Volo's public site."""
import re
from datetime import datetime
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from http_client import build_session, polite_get


def scrape(url):
    response = polite_get(build_session(), url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    events = []
    for card in soup.select('a[href^="/l/"]'):
        title = card.select_one('p.font-semibold')
        venue = card.select_one('p.underline')
        date = card.find('span', string=re.compile(r'^Starts \d+/\d+'))
        if not title or not date:
            continue
        name = title.get_text(' ', strip=True)
        year = re.search(r'\b(20\d{2})\b', name)
        match = re.search(r'Starts (\d+)/(\d+) · (\d{1,2})(?::(\d{2}))?\s*([ap]m)?\s*[–-]\s*\d{1,2}(?::\d{2})?\s*([ap]m)', date.get_text(' ', strip=True), re.I)
        if not year or not match:
            continue
        month, day, hour, minute, meridiem, end_meridiem = match.groups()
        # The card omits the first meridiem when both times share it.
        meridiem = (meridiem or end_meridiem).lower()
        try:
            start = datetime(int(year.group(1)), int(month), int(day), int(hour) % 12 + (12 if meridiem == 'pm' else 0), int(minute or 0), tzinfo=ZoneInfo('America/New_York'))
        except ValueError:
            continue
        location = venue.get_text(' ', strip=True) if venue else ''
        events.append({'name': name, 'description': 'Volo league or activity; see the listing for the complete schedule.', 'startDate': start.isoformat(), 'url': urljoin(url, card['href']), 'location': {'name': location, 'address': ''}, 'status': 'ACTIVE'})
    return events
