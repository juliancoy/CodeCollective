from city_source_taxonomy import apply_city_source_taxonomy

sources = [
    {
        "name": "Technical.ly Builders Conference",
        "url": "https://technical.ly/entrepreneurship/ecosystem-storytelling-summit-heads-to-carnegie-mellon/",
        "source_kind": "web_events_page",
        "tags": ["Startup", "Business", "Professional Networking"],
    },
    {"url": "https://www.meetup.com/code-and-coffee-pgh/", "tags": ["Tech Skills", "Software Development", "Tech Community"]},
    {"url": "https://www.meetup.com/write-the-docs-pittsburgh/", "tags": ["Tech Skills", "Technical Writing", "Software Development"]},
    {"url": "https://www.meetup.com/pydata-pittsburgh/", "tags": ["Tech Skills", "Python", "Data Science"]},
    {"url": "https://www.meetup.com/pgh-code-for-good/", "tags": ["Tech Community", "Community Organizing", "Software Development"]},
    {"url": " https://www.meetup.com/sci-and-sci-fi/", "tags": ["Tech Community", "Community Organizing", "Software Development"]}
]

apply_city_source_taxonomy(sources)
