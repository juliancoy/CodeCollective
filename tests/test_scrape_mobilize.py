from scrape_mobilize import _events


def test_mobilize_imports_public_owned_timeslots_for_the_region():
    meeting = {
        "id": 100,
        "title": "Party Meeting",
        "browser_url": "https://www.mobilize.us/example/event/100/",
        "visibility": "PUBLIC",
        "sponsor": {"id": 10},
        "location": {"venue": "Meeting Hall", "locality": "Baltimore", "region": "MD"},
        "timeslots": [
            {"id": 1, "start_date": 1801177200, "end_date": 1801180800},
            {"id": 2, "start_date": 1803596400, "end_date": 1803600000},
        ],
    }
    nationwide = dict(meeting, id=101, location=None, is_virtual=True)
    promoted = dict(meeting, id=102, sponsor={"id": 20})
    private = dict(meeting, id=103, visibility="PRIVATE")
    out_of_state = dict(meeting, id=104, location={"region": "VA"}, is_virtual=True)
    rows = list(_events([meeting, nationwide, promoted, private, out_of_state], 10, "MD"))
    assert [row["id"] for row in rows] == [
        "mobilize-100-1", "mobilize-100-2", "mobilize-101-1", "mobilize-101-2",
    ]
    assert rows[0]["location"]["city"] == "Baltimore"
    assert rows[-1]["location"] == {"name": "Online"}
    assert rows[0]["startDate"] == "2027-01-28T23:00:00+00:00"
