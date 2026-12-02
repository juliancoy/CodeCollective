from city_source_taxonomy import apply_city_source_taxonomy

sources = [
    {
        "name": "Big Table Institute — Systems Change and the Impact Economy",
        "url": "https://bigtableinstitute.org/impactstudio/systemschange/",
        "source_kind": "web_events_page",
        "tags": ["Business", "Education", "Economic Development"],
    },
    {
        "name": "Maryland Events on New Technology and Education",
        "url": "https://www.meetup.com/maryland-education-technology-meetup-group/",
        "tags": ["Tech Skills"],
    }
]

apply_city_source_taxonomy(sources)
