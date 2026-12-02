import json

import scrape_luma


class Response:
    status_code = 200

    def __init__(self, text):
        self.text = text


def test_event_without_description_is_still_scraped(monkeypatch):
    event_data = {
        "event": {
            "name": "Tech Party Tuesday",
            "start_at": "2027-01-05T23:00:00.000Z",
            "end_at": "2027-01-06T01:00:00.000Z",
            "timezone": "America/New_York",
            "visibility": "public",
            "cover_url": None,
            "url": "p2vmc4zz",
            "geo_address_info": {
                "address": "Red Emma's Bookstore Coffeehouse",
                "full_address": "3128 Greenmount Ave, Baltimore, MD 21218",
            },
        },
        "description_mirror": None,
        "calendar": {"name": "Personal", "description_short": None, "avatar_url": None},
        "ticket_info": {"is_free": True, "spots_remaining": None},
        "ticket_types": [],
    }
    payload = {"props": {"pageProps": {"initialData": {"data": event_data}}}}
    html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(payload)}</script>'
    monkeypatch.setattr(scrape_luma, "polite_get", lambda session, url: Response(html))

    event = scrape_luma.parse_luma_event_page("https://luma.com/p2vmc4zz")

    assert event["name"] == "Tech Party Tuesday"
    assert event["description"] == ""
