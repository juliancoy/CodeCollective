from baltimore import scrape_redemmas


class Response:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        pass


def test_missing_listing_image_is_loaded_from_event_page(monkeypatch):
    event = {
        "name": "A Red Emma's Event",
        "url": "https://redemmas.org/events/example",
        "imageUrl": "",
        "location": dict(scrape_redemmas.DEFAULT_LOCATION),
    }
    detail_html = '''
        <img src="data:image/svg+xml,placeholder">
        <img alt="A Red Emma's Event" data-src="/static/event.png">
    '''
    monkeypatch.setattr(scrape_redemmas.requests, "get", lambda *args, **kwargs: Response(detail_html))

    scrape_redemmas._add_missing_images([event])

    assert event["imageUrl"] == "https://redemmas.org/static/event.png"
    assert event["location"] == scrape_redemmas.DEFAULT_LOCATION


def test_venue_photo_is_fallback_when_event_has_no_artwork(monkeypatch):
    event = {
        "name": "A Red Emma's Event",
        "url": "https://redemmas.org/events/example",
        "imageUrl": "",
        "location": dict(scrape_redemmas.DEFAULT_LOCATION),
    }
    monkeypatch.setattr(scrape_redemmas.requests, "get", lambda *args, **kwargs: Response("<main>No image</main>"))

    scrape_redemmas._add_missing_images([event])

    assert event["imageUrl"] == scrape_redemmas.VENUE_IMAGE_URL


def test_listing_artwork_is_not_replaced(monkeypatch):
    event = {
        "name": "A Red Emma's Event",
        "url": "https://redemmas.org/events/example",
        "imageUrl": "https://redemmas.org/static/listing.png",
    }

    def unexpected_request(*args, **kwargs):
        raise AssertionError("detail page should not be requested")

    monkeypatch.setattr(scrape_redemmas.requests, "get", unexpected_request)
    scrape_redemmas._add_missing_images([event])

    assert event["imageUrl"] == "https://redemmas.org/static/listing.png"
