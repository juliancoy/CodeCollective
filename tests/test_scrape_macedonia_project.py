from datetime import datetime

from baltimore import scrape_macedonia_project


PAGE = """
<h1>MACEDONIA PROJECT</h1>
<p>5401 Frankford Ave., Baltimore, MD 21206</p>
<h3>Monday and Tuesday</h3><p>11:00 am - 2:00 pm</p>
<h3>Food Pantry</h3><p>Tuesdays &amp; Thursdays</p><p>11:00 am - 1:00 pm</p>
"""


class Response:
    text = PAGE

    def raise_for_status(self):
        pass


def test_tracks_both_weekly_services_with_flyer_and_location(monkeypatch):
    monkeypatch.setattr(scrape_macedonia_project.requests, "get", lambda *args, **kwargs: Response())
    now = datetime(2026, 12, 6, 12, tzinfo=scrape_macedonia_project.TIMEZONE)

    events = scrape_macedonia_project.scrape_events(now=now)

    assert [(event["name"], event["startDate"][:10], event["endTime"][11:16]) for event in events] == [
        ("Macedonia Project Emergency Financial Assistance", "2026-12-07", "14:00"),
        ("Macedonia Project Emergency Financial Assistance", "2026-12-08", "14:00"),
        ("Macedonia Project Free Food Pantry", "2026-12-08", "13:00"),
        ("Macedonia Project Free Food Pantry", "2026-12-10", "13:00"),
    ]
    assert all(event["recurring"] for event in events)
    assert all(event["imageUrl"].endswith("/images/macedonia-project.png") for event in events)
    assert all(event["location"]["address"] == "5401 Frankford Avenue" for event in events)


def test_schedule_change_fails_loudly(monkeypatch):
    class ChangedResponse(Response):
        text = "<h1>Macedonia Project</h1>"

    monkeypatch.setattr(scrape_macedonia_project.requests, "get", lambda *args, **kwargs: ChangedResponse())

    try:
        scrape_macedonia_project.scrape_events()
    except ValueError as error:
        assert "schedule changed" in str(error)
    else:
        raise AssertionError("schedule changes must not silently produce incorrect events")
