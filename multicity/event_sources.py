from city_source_taxonomy import apply_city_source_taxonomy

# Add organizations here that host events across multiple city regions.
# Example:
# {
#     "url": "https://www.meetup.com/example-org/",
#     "group_name": "Example Org",
#     "tags": ["Tech Community", "Professional Networking"],
# }
sources = [
    {
        "name": "Penn Center for Innovation — Eventbrite",
        "url": "https://www.eventbrite.com/o/penn-center-for-innovation-7859899841",
        "tags": ["Science", "Startup", "Business"],
    },
    # These newsletter-discovered organizers host in multiple regions. Route
    # each event using its venue instead of assigning the whole feed to DC.
    {
        "name": "The Upskilling Labs",
        "url": "https://luma.com/theupskillinglabs",
        "tags": ["Tech Skills", "AI", "Career Growth", "Health"],
    },
    {
        "name": "Strive Networking",
        "url": "https://www.eventbrite.com/o/strive-networking-71245500743",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "Maryland Tech Council and BioHub Maryland",
        "url": "https://members.mdtechcouncil.com/calendar",
        "source_kind": "web_events_page",
        "tags": ["Technology", "Science", "Business", "Education"],
    },
    {
        "url": "https://luma.com/bill",
        "group_name": "Bill's Journey Into AI",
        "orgImageUrl": "https://images.lumacdn.com/calendars/c1/49b78549-857b-462a-9e6f-1ab6ebde6d6c.jpg",
        "tags": ["Tech Skills", "AI", "Tech Community", "Web3"],
    },
    {
        "url": "https://www.eventbrite.com/o/11206981546",
        "tags": ["Tech Community", "Professional Networking", "Career Growth"],
    },
]

apply_city_source_taxonomy(sources)
