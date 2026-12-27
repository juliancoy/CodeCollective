from city_source_taxonomy import apply_city_source_taxonomy
from urllib.parse import urlparse

sources = [
    # Community wireless networking: prefer organizer calendars and public feeds.
    {
        "name": "Baltimore Amateur Radio Club",
        "group_name": "Baltimore Amateur Radio Club",
        "url": "https://w3ft.com/events/list/",
        "source_kind": "barc_meetings",
        "tags": ["Technology", "Tech Community", "Education"],
    },
    {
        "name": "Baltimore 2600",
        "group_name": "Baltimore 2600",
        "url": "https://bsky.app/profile/baltimore2600.bsky.social",
        "source_kind": "baltimore2600_bluesky",
        "tags": ["Tech Community", "Cybersecurity", "Education"],
    },
    {
        "name": "Project Waves",
        "group_name": "Project Waves",
        "url": "https://www.projectwaves.net/",
        "source_kind": "web_events_page",
        "title_pattern": r"(?i)\b(?:waves|digital equity|digital inclusion|broadband|community wireless|mesh)\b",
        "tags": ["Technology", "Digital Equity", "Community"],
    },
    {
        "name": "Digital Harbor Foundation",
        "group_name": "Digital Harbor Foundation",
        "url": "https://digitalharbor.org/",
        "source_kind": "web_events_page",
        "title_pattern": r"(?i)\b(?:digital harbor|waves|digital equity|digital inclusion|broadband|tech lab|mesh)\b",
        "tags": ["Technology", "Digital Equity", "Community"],
    },
    {
        "name": "Sparkle Space",
        "url": "https://www.eventbrite.com/o/sparkle-space-84585320373",
        "source_kind": "eventbrite_org",
        "tags": ["Culture", "Play"],
    },
    {
        "name": "2640 Space",
        "url": "https://www.2640space.net/events",
        "source_kind": "web_events_page",
        "tags": ["Culture"],
    },
    {
        "name": "Baltimore French Language Meetup",
        "url": "https://www.meetup.com/french-171/",
        "source_kind": "meetup",
        "tags": ["Education", "Culture"],
    },
    {
        "name": "Manor Mill",
        "url": "https://www.manor-mill.com/music",
        "source_kind": "web_events_page",
        "tags": ["Music"],
    },
    {
        "name": "Loud Communications",
        "url": "https://www.loud-communications.com/brewtunes",
        "source_kind": "web_events_page",
        "tags": ["Music"],
    },
    # Event announcements received at julian@codecollective.us. Prefer the
    # organizer's complete calendar so later events arrive automatically.
    {
        "name": "Baltimore Welcome Week",
        "url": "https://luma.com/baltimorewelcomeweek",
        "tags": ["Community", "Belonging", "Professional Networking"],
    },
    {
        # Eventnoire's page also renders unrelated discovery cards, so retain
        # only this organizer-confirmed Baltimore summit.
        "name": "HBCUniverse Summit",
        "url": "https://www.eventnoire.com/events/hbcuniverse-summit-2027",
        "source_kind": "web_events_page",
        "title_pattern": r"^HBCUniverse Summit 2027$",
        "tags": ["Tech Community", "Business", "Education", "Professional Networking"],
    },
    # Technical.ly Maryland newsletters, November 2026: follow organizers so
    # future editions' events are collected without copying email tracking URLs.
    {
        "name": "Baltimore Robotics Club",
        "url": "https://www.eventbrite.com/o/baltimore-robotics-club-14523243009",
        "tags": ["Tech Community", "Robotics", "Education"],
    },
    {
        # Not listed in the organizer's public upcomingEvents payload.
        "name": "Baltimore Tech Holiday Happy Hour 2026",
        "url": "https://www.eventbrite.com/e/baltimore-tech-holiday-happy-hour-2026-tickets-2004030637584",
        "tags": ["Tech Community", "Professional Networking"],
    },
    {
        "name": "Merry Murmuration",
        "url": "https://www.eventbrite.com/e/merry-murmuration-a-holiday-happy-hour-confluence-of-eco-optimists-tickets-2004957936159",
        "tags": ["Environment", "Climate", "Community", "Professional Networking"],
    },
    {
        "name": "Tech Party Tuesday",
        "url": "https://luma.com/p2vmc4zz",
        "tags": ["Tech Community", "Community Organizing", "Politics"],
    },
    {
        # Retain the newsletter detail link: Strive's organizer page only
        # exposes its first page of nationwide events.
        "name": "Strive — Engineering and Business Networking, Ellicott City",
        "url": "https://www.eventbrite.com/e/engineering-and-business-networking-elevating-your-potential-ellicott-c-tickets-1993051682233",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "Colado Latino Network",
        "url": "https://www.eventbrite.com/o/colado-latino-network-120984150036",
        "tags": ["Business", "Professional Networking", "Community"],
    },
    {
        "name": "Bmore Tech Trek — Tyler Roper",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-RYQ0FQG7pFuUof8",
        "tags": ["Tech Community", "AI", "Professional Networking"],
    },
    {
        "name": "Kevin Carter — Baltimore entrepreneurship events",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-lMWWZhTe9zTD0A9",
        "tags": ["Business", "Startup", "Community"],
    },
    {"name": "Coffee Social", "url": "https://www.eventbrite.com/e/coffee-social-tickets-2005593739865", "tags": ["Play", "Community"]},
    {"name": "Volo Sports Baltimore", "url": "https://www.volosports.com/baltimore", "source_kind": "volo", "tags": ["Play", "Sports"]},
    {
        "name": "Words, Wings & Wine",
        "url": "https://wordswingsandwine.com/",
        "ticket_url": "https://www.ticketmaster.com/words-wings-wine-tickets/artist/3934524",
        "source_kind": "baltimore_poetry",
        "tags": ["Culture", "Community", "Food"],
    },
    {
        "name": "Charm City Slam",
        "url": "https://charmcityslam.com/",
        "source_kind": "baltimore_poetry",
        "tags": ["Culture", "Community"],
    },
    {
        "name": "B'More Small Business Coalition",
        "url": "https://bmoresmallbusinessrights.com/",
        "source_kind": "web_events_page",
        "tags": ["Business", "Economic Development", "Community Organizing", "Politics"],
    },
    {
        "name": "Cognitive Security Institute",
        "url": "https://www.cognitivesecurityinstitute.org/events",
        "source_kind": "web_events_page",
        "tags": ["Cybersecurity", "AI", "Education"],
    },
    {
        "name": "BIO-ISAC",
        "url": "https://www.isac.bio/events",
        "source_kind": "web_events_page",
        "tags": ["Cybersecurity", "Science", "Food", "Education"],
    },
    {
        "name": "CreativeMornings Baltimore",
        "url": "https://creativemornings.com/cities/bal",
        "source_kind": "web_events_page",
        "tags": ["Culture", "Community", "Professional Networking"],
    },
    {
        "name": "CharmBUG",
        "url": "https://www.meetup.com/charmbug/",
        "tags": ["Tech Skills", "Software Development", "Tech Community"],
    },
    {
        "name": "Baltimore Tree Trust",
        "url": "https://www.eventbrite.com/o/baltimore-tree-trust-3252342138",
        "tags": ["Environment", "Community Organizing", "Education"],
    },
    {
        "name": "Baltimore Tech Meetup",
        "url": "https://www.meetup.com/baltimore-tech/events/",
        "tags": ["Economic Development", "Tech Community"],
    },
    {
        "name": "DevOps Columbia",
        "url": "https://www.meetup.com/devops-columbia/events/",
        "tags": ["Tech Skills", "DevOps", "Cloud", "Platform"],
    },
    {
        "name": "Baltimore Code and Coffee",
        "url": "https://www.meetup.com/baltimore-code-and-coffee/events/",
        "tags": ["Tech Skills", "Software Development", "Tech Community"],
    },
    {
        "name": "Baltimore CryptoMondays",
        "url": "https://www.meetup.com/baltimore-cryptomondays/events/",
        "tags": ["Finance", "Crypto", "Web3"],
    },
    {
        "name": "Ellicott City Cryptocurrency Meetup",
        "url": "https://www.meetup.com/ellicott-city-cryptocurrency-meetup-group/events/",
        "tags": ["Finance", "Crypto", "Web3"],
    },
    {
        "name": "IT Social East US Data Technology Cybersecurity",
        "url": "https://www.meetup.com/it-social-east-us-ca-data-technology-cybersecurity/events/",
        "tags": ["Tech Skills", "Cybersecurity", "Data Science", "Tech Community"],
    },
    {
        "name": "Baltimore WordPress Group",
        "url": "https://www.meetup.com/the-baltimore-wordpress-group/events/",
        "tags": ["Tech Skills", "Web Development"],
    },
    {
        "name": "Baltimore Bayesians",
        "url": "https://www.meetup.com/baltimore-bayesians/events/",
        "tags": ["Tech Skills", "AI", "Data Science"],
    },
    {
        "name": "DataWorks",
        "url": "https://www.meetup.com/dataworks/events/",
        "tags": ["Tech Skills", "Data Science"],
    },
    {
        "name": "Baltimore Veg Vegan Meetup",
        "url": "https://www.meetup.com/baltimoreveg-vegan/",
        "tags": ["Food", "Health", "Culture"],
    },
    {
        "name": "Charm City Eats",
        "url": "https://www.meetup.com/charmcityeats/",
        "tags": ["Food", "Culture", "Community"],
    },
    {
        "name": "Farmers Market Supper Club",
        "url": "https://www.meetup.com/the-farmers-market-supper-club/",
        "tags": ["Food", "Community", "Culture"],
    },
    {
        "name": "Whole Food for Optimal Health Baltimore",
        "url": "https://www.meetup.com/whole-food-for-optimal-health-potluck/",
        "tags": ["Community", "Food"],
    },
    {
        "name": "Baltimore Foodies on a Budget",
        "url": "https://www.meetup.com/meetup-group-SNifIHBM/",
        "tags": ["Community", "Food"],
    },
    {
        "name": "Plant-Based Baltimore",
        "url": "https://www.meetup.com/plant-based-recipes-exchange/",
        "tags": ["Community", "Food"],
    },
    {
        "name": "DMV Affordable Housing Meetup",
        "url": "https://www.meetup.com/dmv-affordable-housing-meetup/",
        "tags": ["Shelter", "Politics", "Community"],
    },
    {
        "name": "Cohousing of Greater Baltimore",
        "url": "https://www.meetup.com/cohousing-of-greater-baltimore/",
        "tags": ["Shelter", "Community", "Culture"],
    },
    {
        "name": "Baltimore Bitcoin",
        "url": "https://www.meetup.com/baltimorebitcoin/events/",
        "tags": ["Finance", "Crypto", "Web3"],
    },
    {
        "name": "Maryland Blockchain Association Meetup",
        "url": "https://www.meetup.com/www-marylandblockchainassociation-org/",
        "tags": ["Finance", "Crypto", "Web3", "Tech Community"],
    },
    {
        "name": "LFDT Maryland",
        "url": "https://www.meetup.com/lfdt-maryland/",
        "tags": ["Crypto", "Web3", "Tech Community"],
    },
    {
        "name": "Distributed Computing Maryland",
        "url": "https://www.meetup.com/distributedcomputingmd/",
        "tags": ["Crypto", "Web3", "Tech Community"],
    },
    {
        "name": "Fintech Maryland",
        "url": "https://www.meetup.com/fintech-maryland/",
        "tags": ["Finance", "Tech Community"],
    },
    {
        "name": "Essex Bitcoin for Beginners",
        "url": "https://www.meetup.com/essex-bitcoin-for-beginners-meetup-group/",
        "tags": ["Finance", "Crypto", "Web3"],
    },
    {
        "name": "Python Frederick",
        "url": "https://www.meetup.com/python-frederick/events/",
        "tags": ["Tech Skills", "Python", "Software Development"],
    },
    {
        "name": "Business Connection Network",
        "url": "https://www.meetup.com/the-business-connection-network/",
        "tags": ["Business", "Tech Community"],
    },
    {
        "name": "Baltimore UX Meetup",
        "url": "https://www.meetup.com/baltimore-ux-meetup/",
        "tags": ["Tech Skills", "UX", "Product"],
    },
    {
        "name": "Baltimore SDN",
        "url": "https://www.meetup.com/baltomsdn/",
        "tags": ["Tech Skills", "Cloud", "Platform"],
    },
    {
        "name": "Pitch Labs",
        "url": "https://www.meetup.com/pitch-labs/",
        "tags": ["Business"],
    },
    {
        "name": "Baltimore Hackerspace",
        "url": "https://www.meetup.com/Baltimore-Hackerspace/",
        "orgImageUrl": "https://baltimorehackerspace.com/wp-content/uploads/2013/06/bahalogotop.png",
        "tags": ["Makerspace", "Tech Community"],
    },
    {
        "name": "Maryland Red Hat User Group",
        "url": "https://www.meetup.com/maryland-red-hat-user-group/",
        "tags": ["Tech Skills", "DevOps", "Cloud", "Platform"],
    },
    {
        "name": "Columbia Politics Meetup",
        "url": "https://www.meetup.com/columbia-politics-meetup-group/",
        "tags": ["Politics"],
    },
    {
        "name": "AI Performance Engineering Washington DC",
        "url": "https://www.meetup.com/ai-performance-engineering-washington-dc/",
        "tags": ["Tech Skills", "AI", "Cloud", "Platform"],
    },
    {
        "name": "Philanthropicode",
        "url": "https://www.meetup.com/philanthropicode/",
        "tags": [
            "Code Collective", "Partners",
            "Community Organizing",
            "Tech Community",
        ],
    },
    {
        "name": "Profs and Pints Baltimore",
        "url": "https://www.meetup.com/profs-and-pints-baltimore/",
        "tags": ["Education", "Science", "Lifelong Learning"],
    },
    {
        "name": "AI Enthusiasts",
        "url": "https://www.meetup.com/ai-enthusiasts/",
        "tags": ["Tech Skills", "AI"],
    },
    {
        "name": "KMC Maryland",
        "url": "https://www.meetup.com/KMC-Maryland/",
        "tags": ["Religion"],
    },
    {
        "name": "Bmore Ethical",
        "url": "https://www.meetup.com/bmorethical/",
        "tags": ["Religion", "Economic Development"],
    },
    {
        "name": "Meditation Modern Buddhism Canton",
        "url": "https://www.meetup.com/meditation-modern-buddhism-in-canton/",
        "tags": ["Religion"],
    },
    {
        "name": "Baltimore Tech Innovation",
        "url": "https://www.meetup.com/baltimore-tech-innovation/",
        "tags": ["Economic Development"],
    },
    {
        "name": "CMAP Online",
        "url": "https://www.meetup.com/cmap-online/",
        "tags": ["Business"],
    },
    {
        "name": "Cyber STEAM Global Innovation Alliance",
        "url": "https://www.meetup.com/cyber-steam-global-innovation-alliance/",
        "tags": ["Tech Skills", "Cybersecurity"],
    },
    {
        "name": "Maryland Democratic Party",
        "url": "https://www.mobilize.us/mddems/",
        "source_kind": "mobilize",
        "organization_id": 948,
        "state": "MD",
        "tags": ["Politics"],
    },
    {
        "name": "Baltimore County Republican Party",
        "url": "https://baltimorecountygop.org/events/",
        "feed_url": "https://baltimorecountygop.org/wp-json/tribe/events/v1/events",
        "source_kind": "tribe_events",
        "tags": ["Politics"],
    },
    {
        "name": "Working Families Party",
        "url": "https://www.mobilize.us/workingfamilies/",
        "source_kind": "mobilize",
        "organization_id": 1391,
        "state": "MD",
        "tags": ["Politics"],
    },
    {
        "name": "Maryland Forward Party",
        "url": "https://www.meetup.com/marylandforwardparty/",
        "tags": ["Politics"],
    },
    {
        "name": "Charm City Angels Capital Coffee",
        "url": "https://www.meetup.com/charm-city-angels-capital-coffee/",
        "tags": ["Finance"],
    },
    {
        "name": "GRID Baltimore",
        "url": "https://www.meetup.com/grid-baltimore/",
        "tags": ["Finance", "Professional Networking"],
    },
    {
        "name": "Baltimore Real Estate Investing Meetup Group",
        "url": "https://www.meetup.com/baltimore-real-estate-investing-meetup-group/",
        "tags": ["Finance", "Professional Networking"],
    },
    {
        "name": "Baltimore Investors Meetup",
        "url": "https://www.meetup.com/baltimoreinvestors/",
        "tags": ["Finance", "Professional Networking"],
    },
    {
        "name": "BetterInvesting Maryland",
        "url": "https://www.meetup.com/betterinvesting-maryland-stock-investing-education/",
        "tags": ["Finance", "Education"],
    },
    {
        "name": "Cash-Flow Breakfast Club Baltimore",
        "url": "https://www.meetup.com/the-cash-flow-breakfast-club-baltimore-md-rei/",
        "tags": ["Finance", "Professional Networking"],
    },
    {
        "name": "Baltimore Black Techies",
        "url": "https://www.meetup.com/baltimore-black-techies-meetup/",
        "tags": ["Economic Development", "Tech Community", "Community Organizing"],
    },
    {
        "name": "Faith Based Tech Meetup",
        "url": "https://www.meetup.com/faith-based-tech-meetup/",
        "tags": ["Religion", "Tech Community"],
    },
    # Eventbrite
    {
        "name": "Tential Tech Tuesday",
        "url": "https://www.eventbrite.com/e/tential-tech-tuesday-tickets-1366415157519",
        "tags": ["Business"],
    },
    {
        "name": "TECHSPO Baltimore 2025",
        "url": "https://www.eventbrite.com/e/techspo-baltimore-2025-technology-expo-internet-adtech-martech-tickets-1114708064829",
        "tags": ["Business", "Tech Community", "Startup"],
    },
    {
        "name": "Maryland Makerspace Meetup 2025",
        "url": "https://www.eventbrite.com/e/2025-md-makerspace-meetup-tickets-1345760890049",
        "tags": ["Makerspace"],
    },
    {
        "name": "Baltimore Data Day 2025",
        "url": "https://www.eventbrite.com/e/baltimore-data-day-state-of-our-neighborhoods-2025-tickets-1424508315719",
        "tags": ["Economic Development"],
    },
    {
        "name": "EnergyConnect Baltimore",
        "url": "https://www.eventbrite.com/e/energyconnect-virtual-job-networking-hub-for-energy-professionals-baltimore-tickets-1434086875449",
        "tags": ["Infrastructure"],
    },
    {
        "name": "BLK Tech Connect",
        "url": "https://www.eventbrite.com/o/blk-tech-connect-107618183651",
        "tags": ["Economic Development", "Tech Community"],
    },
    {
        "name": "Open Works Baltimore",
        "url": "https://www.eventbrite.com/o/open-works-86343210063",
        "orgImageUrl": "https://www.openworksbmore.org/wp-content/uploads/2021/04/openworks-logo.svg",
        "tags": ["Makerspace"],
    },
    {
        "name": "Baltimore Underground Science Space",
        "url": "https://www.eventbrite.com/o/baltimore-under-ground-science-space-bugss-4318633291",
        "orgImageUrl": "https://bugssonline.org/wp-content/themes/BUGS3/assets/images/bugsslogo-square300.png",
        "tags": ["Makerspace"],
    },
    {
        "name": "IT Social Baltimore Eventbrite",
        "url": "https://www.eventbrite.com.au/o/it-social-baltimore-110781946041",
        "tags": ["Tech Skills", "Cybersecurity", "Data Science", "Tech Community"],
    },
    {
        "name": "Eventbrite Baltimore Collection",
        "url": "https://www.eventbrite.com/cc/baltimore-4326703",
        "tags": ["Business"],
    },
    {
        "name": "Maryland Blockchain Association Monthly Virtual Meetups",
        "url": "https://www.eventbrite.com/e/maryland-blockchain-association-monthly-virtual-meet-ups-tickets-1134555268349",
        "tags": ["Finance", "Crypto", "Web3", "Tech Community"],
    },
    {
        "name": "Impact Hub Baltimore",
        "url": "https://www.eventbrite.com/o/impact-hub-baltimore-8423440202",
        "tags": ["Business"],
    },
    {
        "name": "A Prosperous Tomorrow",
        "url": "https://www.eventbrite.com/o/a-prosperous-tomorrow-11875462384",
        "tags": ["Business"],
    },
    {
        "name": "Lets Go Organization",
        "url": "https://www.eventbrite.com/o/lets-go-113135073431",
        "tags": ["Economic Development", "Youth Education"],
    },
    {
        "name": "Howard County Workforce Development",
        "url": "https://www.eventbrite.com/o/howard-county-office-of-workforce-development-88843319173",
        "tags": ["Economic Development"],
    },
    {
        "name": "Howard County Economic Development Authority",
        "url": "https://www.eventbrite.com/o/howard-county-economic-development-authority-2805856464",
        "tags": ["Economic Development"],
    },
    {
        "name": "RMI Events",
        "url": "https://www.eventbrite.com/o/rmi-107139765",
        "tags": ["Water"],
    },
    {
        "name": "Nachman Executive Consulting",
        "url": "https://www.eventbrite.com/o/nachman-executive-consulting-77249254883",
        "tags": ["Business"],
    },
    {
        "name": "Vashtiblue Jewelry Studio",
        "url": "https://www.eventbrite.com/o/vashtiblue-jewelry-studio-120729155482",
        "tags": ["Business"],
    },
    {
        "name": "Baltimore Robotics Center",
        "url": "https://www.eventbrite.com/o/baltimore-robotics-center-14997527925",
        "orgImageUrl": "https://www.baltimoreroboticscenter.com/wp-content/uploads/2021/02/cropped-Balto-Robotics-CTR-logo-new.png",
        "tags": ["Makerspace", "Robotics"],
    },
    {
        "name": "Fight Blight Baltimore",
        "url": "https://www.eventbrite.com/o/fight-blight-bmore-18309938620",
        "tags": ["Water"],
    },
    {
        "name": "IMET Events",
        "url": "https://www.eventbrite.com/o/79181486483",
        "tags": ["Business"],
    },
    {
        "name": "Center for Entrepreneurship and Innovation",
        "url": "https://www.eventbrite.com/o/34179073381",
        "tags": ["Business"],
    },
    {
        "name": "NSBE Baltimore",
        "url": "https://www.eventbrite.com/o/11070919734",
        "tags": ["Business"],
    },
    {
        "name": "Baltimore Roundtable for Economic Development",
        "url": "https://www.eventbrite.com/o/30286628672",
        "tags": ["Business", "Politics", "Economic Development"],
    },
    {
        "name": "Love Groove Festival",
        "url": "https://www.eventbrite.com/o/121539186282",
        "tags": ["Culture", "Community"],
    },
    # Luma / others
    {
        "name": "Luma Event 2d1a4uwv",
        "url": "https://luma.com/2d1a4uwv",
        "tags": ["Business"],
    },
    {
        "name": "Luma Water Calendar",
        "url": "https://lu.ma/calendar/cal-vzms1nGZmYUUCrj",
        "tags": ["Water"],
    },
    {
        "name": "Bmore Climate",
        "url": "https://lu.ma/Bmore_Climate",
        "tags": ["Water", "Tech Community"],
    },
    {
        "name": "Greater Baltimore Climate Initiative",
        "url": "https://www.thecctfoundation.org/event",
        "source_kind": "gbci_events",
        "orgImageUrl": "https://www.google.com/s2/favicons?domain=www.thecctfoundation.org&sz=256",
        "tags": [
            "Environment",
            "Climate", "Energy",
            "Community Organizing",
            "Policy",
        ],
    },
    {
        "name": "BLK Tech Connect Luma",
        "url": "https://luma.com/blk-tech-connect-baltimore",
        "tags": ["Economic Development", "Tech Community", "Community Organizing"],
    },
    {
        "name": "Palava Hut Events",
        "group_name": "Palava Hut",
        "url": "https://luma.com/palavahutevents",
        "tags": ["Civic Tech", "Tech Community", "Community Organizing"],
    },
    {
        "name": "Charm City JS",
        "url": "https://lu.ma/user/charmcityjs",
        "tags": ["Tech Skills", "JavaScript", "Software Development"],
    },
    {
        "name": "MTech UMD",
        "url": "https://lu.ma/mtechumd",
        "tags": ["Economic Development"],
    },
    {
        "name": "Luma Economic Development Calendar",
        "url": "https://luma.com/calendar/cal-MVw6HVCN4MEFaNV",
        "tags": ["Economic Development"],
    },
    {
        "name": "Techstars AI Health Baltimore",
        "url": "https://luma.com/calendar/cal-vtTwduv5AoHTdyg",
        "tags": ["Health", "Tech Community", "AI", "Startup"],
    },
    {
        "name": "Blackbird Forum",
        "url": "https://luma.com/calendar/cal-FGUY8rWBzx9w0Hi",
        "tags": ["Health", "Tech Community", "AI", "Startup"],
    },
    {
        "name": "Code Collective",
        "url": "https://luma.com/codecollective",
        "group_name": "Code Collective",
        "orgImageUrl": "/images/general_encircled.png",
        "tags": [
            "Code Collective", "Partners",
            "Tech Community",
            "Community Organizing",
        ],
    },
    {
        "name": "Bmore on Rails",
        "url": "https://luma.com/bmore-on-rails",
        "tags": ["Tech Skills", "Ruby", "Software Development"],
    },
    {
        "name": "Lets BMore",
        "url": "https://lu.ma/LetsBMore",
        "tags": ["Economic Development", "Tech Community"],
    },
    {"name": "MEIA", "url": "https://luma.com/MEIA", "tags": ["Economic Development"]},
    {"name": "UMBC CHE", "url": "https://luma.com/umbcche", "tags": ["Business"]},
    {
        "name": "SGLang Meetups",
        "url": "https://luma.com/SGLang-meetups",
        "tags": ["Tech Skills", "AI"],
    },
    {
        "name": "BioBuzz Networks",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-nems27coeEnyBq5",
        "tags": ["Health", "Science", "Business", "Startup", "Professional Networking"],
    },
    {
        "name": "Bio-Trac Workshop Calendar",
        "url": "https://biotrac.com/calendar/",
        "source_kind": "biotrac",
        "tags": ["Health", "Science", "Business", "Education", "Tech Skills"],
    },
    {
        "name": "Luma User d4s75dZyC9VOXAd",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-d4s75dZyC9VOXAd",
        "tags": ["Business"],
    },
    {
        "name": "Luma User iZFykYNctUzTFLd",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-iZFykYNctUzTFLd",
        "tags": ["Economic Development"],
    },
    {
        "name": "BMNT Ventures",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-WdW6dzEEpKMRMGq",
        "group_name": "BMNT Ventures",
        "tags": ["Business", "Startup"],
    },
    {
        "name": "Columbia Association Events",
        "url": "https://columbiaassociation.org/events/calendar/",
        "feed_url": "https://events.timely.fun/2akzl94r/month",
        "source_kind": "timely",
        "tags": ["Culture", "Community"],
    },
    {
        "name": "Backwater Books Events",
        "url": "https://backwaterbooks.com/events",
        "tags": ["Culture", "Community", "Lifelong Learning"],
    },
    {
        "name": "The Compound Baltimore Events",
        "url": "https://www.thecompoundbaltimore.com/events",
        "source_kind": "web_events_page",
        "tags": ["Culture", "Community"],
    },
    {
        "name": "Baltimore Orioles Schedule",
        "url": "https://www.mlb.com/orioles/schedule",
        "tags": ["Culture", "Community", "Economic Development"],
    },
    {
        "name": "Baltimore Ravens Schedule",
        "url": "https://www.baltimoreravens.com/schedule/",
        "tags": ["Culture", "Community", "Economic Development"],
    },
    {
        "name": "CFG Bank Arena Events",
        "url": "https://cfgbankarena.com/events/",
        "tags": ["Culture", "Community", "Economic Development"],
    },
    {
        "name": "Web3 Maryland",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-A83YmR5Onz1uMdp",
        "group_name": "Web3 Maryland",
        "orgImageUrl": "https://images.lumacdn.com/avatars/4g/431276ef-4081-4db7-a077-9a45da105826.png",
        "tags": [
            "Finance",
            "Crypto", "Web3",
            "Tech Skills",
            "AI",
            "Economic Development",
            "Tech Community",
        ],
    },
    {
        "name": "Luma User k0oO7FswDxbAWh0",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-k0oO7FswDxbAWh0",
        "tags": ["Business"],
    },
    {
        "name": "Luma User cTlmPNsi6jHYweP",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-cTlmPNsi6jHYweP",
        "tags": ["Health", "Wellness", "Culture", "Community"],
    },
    {
        "name": "Luma User 2eWBPcn6lj9Dzqz",
        "url": "https://api.lu.ma/user/profile/events-hosting?user_api_id=usr-2eWBPcn6lj9Dzqz",
        "tags": ["Tech Community"],
    },
    # Medical / Wellness sources
    {
        "name": "NAMI Metro Baltimore Events",
        "url": "https://namibaltimore.org/get-involved/events/",
        "tags": ["Health", "Wellness", "Community", "Community Organizing"],
    },
    {
        "name": "Baltimore City Health Department Events",
        "url": "https://health.baltimorecity.gov/events",
        "tags": ["Health", "Community", "Community Organizing"],
    },
    {
        "name": "UMMC Community Health Outreach",
        "url": "https://www.umms.org/ummc/community/events",
        "tags": ["Health", "Wellness", "Community"],
    },
    {
        "name": "Baltimore Eventbrite Medical Events",
        "url": "https://www.eventbrite.com/b/md--baltimore/health/medical/",
        "tags": ["Health", "Wellness", "Community"],
    },
    {
        "name": "Central Maryland Fibromyalgia Support Group",
        "url": "https://www.vitality101.com/node/2919",
        "tags": ["Health", "Wellness", "Community"],
    },
    {
        "name": "The Chronically ChILL Meetup Group",
        "url": "https://www.meetup.com/the-chronically-chill-meetup-group/",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "Chronic Illness Outdoors Club",
        "url": "https://www.meetup.com/chronic-illness-outdoors-club/",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "Baltimore Cancer Support Group Calendar",
        "url": "https://baltimorecancersupportgroup.org/?page_id=53",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "HopeWell Cancer Support Program Events",
        "url": "https://www.hopewellcancersupport.org/programs/programevents",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "American Lung Association Better Breathers Baltimore",
        "url": "https://www.lung.org/get-involved/events/find-an-event/26578-bbc-baltimore-md",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "LifeBridge Grace Medical Community Calendar",
        "url": "https://www.lifebridgehealth.org/events/community-calendar",
        "tags": ["Health", "Growth"],
    },
    {
        "name": "Baltimore County Diabetes Support Group",
        "url": "https://www.baltimorecountymd.gov/departments/aging/events/diabetes-support-group",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "Fibromyalgia Association Support and Education Group",
        "url": "https://www.managefibromyalgia.org/supportgroup",
        "tags": ["Health", "Belonging"],
    },
    {
        "name": "Meetup Fibromyalgia Support Groups",
        "url": "https://www.meetup.com/topics/fibromyalgia-support-groups/",
        "tags": ["Health", "Wellness", "Community"],
    },
    # Phase 2 direct source expansion (non-platform)
    {
        "name": "Maryland Food Bank Events",
        "url": "https://mdfoodbank.org/events/category/foodworks/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Moveable Feast Events",
        "url": "https://www.mfeast.org/events/",
        "tags": ["Health", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Baltimore Free Farm Events",
        "url": "https://www.baltimorefreefarm.org/events/",
        "tags": ["Culture", "Food", "Growth", "Belonging"],
    },
    {
        "name": "Farm Alliance Field Day Workshops",
        "url": "https://www.eventbrite.com/o/farm-alliance-of-baltimore-33824037405",
        "tags": ["Environment", "Food", "Growth", "Belonging"],
    },
    {
        "name": "St Ambrose Housing Aid Center Events",
        "url": "https://www.stambros.org/support-our-mission/events-calendar/",
        "tags": ["Culture", "Shelter", "Safety", "Belonging"],
    },
    {
        "name": "Baltimore DHCD Events",
        "url": "https://dhcd.baltimorecity.gov/events/list",
        "tags": ["Politics", "Shelter", "Safety", "Purpose"],
    },
    {
        "name": "Blue Water Baltimore Events",
        "url": "https://bluewaterbaltimore.org/events/photo/",
        "tags": ["Environment", "Water", "Safety", "Purpose"],
    },
    {
        "name": "Young, Gifted & Green Events",
        "url": "https://www.younggiftedgreen.org/events/",
        "feed_url": "https://www.younggiftedgreen.org/wp-json/tribe/events/v1/events?per_page=50",
        "source_kind": "tribe_events",
        "tags": [
            "Environment",
            "Health",
            "Politics",
            "Community Organizing",
            "Safety",
            "Purpose",
        ],
    },
    {
        "name": "Waterfront Partnership Waterfront Week",
        "url": "https://www.waterfrontpartnership.org/waterfrontweek",
        "tags": ["Environment", "Water", "Belonging", "Purpose"],
    },
    {
        "name": "Parks and People Events",
        "url": "https://www.parksandpeople.org/events",
        "tags": ["Environment", "Safety", "Belonging", "Growth"],
    },
    {
        "name": "Friends of Patterson Park",
        "url": "https://pattersonpark.com/parkcalendar",
        "source_kind": "web_events_page",
        "tags": ["Environment", "Community", "Belonging", "Growth"],
    },
    {
        "name": "Cylburn Arboretum Friends",
        "url": "https://cylburn.org/events/",
        "source_kind": "tribe_events",
        "feed_url": "https://cylburn.org/wp-json/tribe/events/v1/events",
        "tags": ["Environment", "Education", "Community", "Growth"],
    },
    {
        "name": "Friends of Gwynns Falls Leakin Park",
        "url": "https://friendsofgwynnsfallsleakinpark.org/Calendar",
        "source_kind": "web_events_page",
        "tags": ["Environment", "Community", "Belonging", "Growth"],
    },
    {
        "name": "Blyss Baltimore Upcoming Events",
        "url": "https://www.blyssbaltimore.com/upcoming",
        "tags": ["Culture", "Community", "Belonging"],
    },
    {
        "name": "Sheppard Pratt Events",
        "url": "https://www.sheppardpratt.org/events/",
        "tags": ["Health", "Safety", "Belonging", "Growth"],
    },
    {
        "name": "UMMC Community Events",
        "url": "https://www.umms.org/ummc/community/events",
        "tags": ["Health", "Safety", "Belonging", "Growth"],
    },
    # Phase 3 sector gap expansion
    {
        "name": "CFA Society Baltimore Upcoming Events",
        "url": "https://community.cfainstitute.org/baltimore/society-events/upcoming-events",
        "tags": ["Finance", "Education", "Esteem", "Growth"],
    },
    {
        "name": "Maryland Bankers Association Events",
        "url": "https://www.mdbankers.com/education-events/calendar/conferences-seminars-schools/",
        "tags": ["Finance", "Education", "Esteem", "Growth"],
    },
    {
        "name": "Makerspace at Johns Hopkins Events",
        "url": "https://makerspace.jhu.edu/events/",
        "tags": ["Makerspace", "Technology", "Growth", "Belonging"],
    },
    {
        "name": "Open Works Class and Workshop Schedule",
        "url": "https://www.openworksbmore.org/schedule/",
        # Public print view of the Mindbody widget embedded on this schedule.
        "feed_url": "https://widgets.mindbodyonline.com/widgets/enrollments/d678669584b/print",
        "source_kind": "openworks_enrollments",
        "orgImageUrl": "https://www.openworksbmore.org/wp-content/uploads/2021/04/openworks-logo.svg",
        "tags": ["Makerspace", "Education", "Growth", "Belonging"],
    },
    {
        "name": "4MLK Events",
        "url": "https://www.4mlk.com/events",
        # Official calendar embedded on the events page, without duplicate ingestion.
        "feed_url": "https://luma.com/4mlk",
        "source_kind": "luma_org",
        "tags": ["Science", "Business", "Community", "Professional Networking"],
    },
    {
        "name": "League of Women Voters Baltimore City Events",
        "url": "https://www.lwv-baltimorecity.org/events",
        "tags": ["Politics", "Culture", "Purpose", "Belonging"],
    },
    {
        "name": "League of Women Voters Baltimore County Events",
        "url": "https://www.lwvbaltimorecounty.org/",
        "tags": ["Politics", "Culture", "Purpose", "Belonging"],
    },
    {
        "name": "Baltimore Unity Hall Civic Calendar",
        "url": "https://www.baltimoreunityhall.org/calendar",
        "tags": ["Politics", "Culture", "Purpose", "Belonging"],
    },
    {
        "name": "Baltimore Neighborhood Indicators Community Change Events",
        "url": "https://bniajfi.org/currentprojects/baltimore-community-change-events/",
        "tags": ["Politics", "Community Organizing", "Purpose", "Belonging"],
    },
    {
        "name": "Beth El Congregation Calendar",
        "url": "https://bethelbalto.com/calendar/",
        "tags": ["Faith", "Culture", "Belonging", "Purpose"],
    },
    {
        "name": "Chizuk Amuno Congregation Programs and Events",
        "url": "https://www.chizukamuno.org/",
        "tags": ["Faith", "Culture", "Belonging", "Growth"],
    },
    {
        "name": "Zion Church Baltimore Calendar",
        "url": "https://www.zionbaltimore.org/",
        "tags": ["Faith", "Culture", "Belonging", "Purpose"],
    },
    # Phase 4 remaining Maslow gaps
    {
        "name": "BUILD Baltimore",
        "url": "https://www.buildiaf.org/calendar/events/",
        "tags": ["Culture", "Politics", "Shelter", "Purpose", "Safety"],
    },
    {
        "name": "House of Ruth Maryland Fundraising Events",
        "url": "https://hruth.org/get-involved/fundraising-events/",
        "tags": ["Health", "Culture", "Shelter", "Safety", "Purpose"],
    },
    {
        "name": "My Sisters Place Womens Center",
        "url": "https://cc-md.org/get-involved/events/",
        "tags": ["Health", "Culture", "Shelter", "Safety", "Belonging"],
    },
    {
        "name": "Changing Lives Baltimore Coat Drive",
        "url": "https://changinglivesinitiativ.org/events/",
        "tags": ["Culture", "Clothing", "Safety", "Belonging", "Purpose"],
    },
    {
        "name": "Maryland Food Bank Baltimore Office",
        "url": "https://mdfoodbank.org/events/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Maryland Food Bank Volunteer and Access Programs",
        "url": "https://mdfoodbank.org/events/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Maryland Food Bank Pantry on the Go",
        "url": "https://mdfoodbank.org/events/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Moveable Feast Volunteer and Meal Access",
        "url": "https://www.mfeast.org/events-calendar/",
        "tags": ["Health", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Baltimore Hunger Project",
        "url": "https://www.baltimorehungerproject.org/events/today/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Hunger Free Zone Baltimore",
        "url": "https://hungerfreezone.org/schedule/",
        "tags": ["Culture", "Food", "Safety", "Belonging"],
    },
    {
        "name": "Blue Water Baltimore Volunteer Opportunities",
        "url": "https://bluewaterbaltimore.org/volunteer-opportunities-baltimore/",
        "tags": ["Environment", "Water", "Safety", "Purpose", "Belonging"],
    },
    {
        "name": "Collide Capital @ JHU (Partiful)",
        "url": "https://partiful.com/e/IjvnMmmJOBBvkAIsYjTN",
        "tags": ["Business", "Startup", "Tech Community"],
    },
    {
        "name": "Google Form Submission",
        "url": "http://docs.google.com/forms/d/e/1FAIpQLSfAHwexta7vxLto1xmvBxFNawicAUtRrjTKqN0jHs25RjLCQg/viewform",
        "tags": ["Business"],
    },
    {
        "name": "Google Developer Group Chapter 3047",
        "url": "https://gdg.community.dev/chapter/3047",
        "tags": ["Tech Community", "Software Development"],
        "chapter_id": 3047,
    },
    {
        "name": "WordPress Frederick",
        "url": "https://www.meetup.com/wordpress-frederick/",
        "tags": ["Tech Community", "Software Development"],
    },
    # Phase 5 Maryland and local government source expansion
    {
        "name": "Maryland Department of the Environment Events",
        "url": "https://www.doit.state.md.us/ActiveDataCalendar/RSSSyndicator.aspx?category=76-0&location=&type=N&binary=Y",
        "source_kind": "active_data_calendar_rss",
        "tags": ["Government", "MarylandGov", "Environment", "Water", "Purpose"],
    },
    {
        "name": "Maryland Department of Natural Resources Events",
        "url": "https://dnr.maryland.gov/Pages/default.aspx",
        "tags": ["Government", "MarylandGov", "Environment", "Water", "Community"],
    },
    {
        "name": "Maryland Department of Planning Events",
        "url": "https://planning.maryland.gov/Pages/default.aspx",
        "tags": ["Government", "MarylandGov", "Economic Development", "Infrastructure", "Purpose"],
    },
    {
        "name": "Maryland Department of Housing and Community Development Events",
        "url": "https://dhcd.maryland.gov/Pages/default.aspx",
        "tags": ["Government", "MarylandGov", "Shelter", "Community", "Safety"],
    },
    {
        "name": "Maryland Commission on Civil Rights Events",
        "url": "https://mccr.maryland.gov/Pages/Events.aspx",
        "tags": ["Government", "MarylandGov", "Community Organizing", "Belonging", "Purpose"],
    },
    {
        "name": "Maryland Active Data Calendar",
        "url": "https://www.doit.state.md.us/ActiveDataCalendar/CalendarNOW.aspx",
        "tags": ["Government", "MarylandGov", "Community", "Purpose"],
    },
    {
        "name": "Baltimore City Council Legislative Calendar",
        "url": "https://baltimore.legistar.com/Calendar.aspx",
        "tags": ["Government", "MarylandGov", "Community", "Purpose"],
    },
    {
        "name": "Harford County Government Calendar",
        "url": "https://www.harfordcountymd.gov/calendar.aspx",
        "tags": ["Government", "MarylandGov", "Community", "Education", "Purpose"],
    },
    {
        "name": "Howard County Government Workforce Events Calendar",
        "url": "https://www.howardcountymd.gov/workforce-development/events-calendar",
        "tags": ["Government", "MarylandGov", "Community", "Education", "Belonging", "Growth"],
    },
    {
        "name": "Inner Arbor Trust Events",
        "url": "https://innerarbortrust.org/events",
        "tags": ["Culture", "Community", "Belonging", "Growth"],
    },
    {
        "name": "Prince George's Parks Events",
        "url": "https://www.pgparks.com/events",
        "tags": ["Government", "MarylandGov", "Community", "Economic Development", "Purpose"],
    },
    {
        "name": "Thread Baltimore Upcoming Events",
        "url": "https://my.thread.org/api/v2/help_center/en-us/categories/360005554572/articles.json",
        "orgImageUrl": "https://www.thread.org/wp-content/uploads/2021/01/thread-official-trademarked-logo.png",
        "tags": ["Education", "Community", "Belonging", "Purpose"],
    },
    {
        "name": "St John Baptist Church",
        "url": "https://sjbc.org/events/",
        "orgImageUrl": "https://sjbc.org/wp-content/uploads/2023/01/sjbc_logo.png",
        "tags": ["Religion", "Education", "Community"],
    },
    {
        "name": "Montgomery County Council Legislative Calendar",
        "url": "https://montgomerycountymd.legistar.com/Calendar.aspx",
        "tags": ["Government", "MarylandGov", "Infrastructure", "Economic Development", "Purpose"],
    },
    {
        "name": "Greater Baltimore Urban League",
        "url": "https://www.eventbrite.com/o/2103730749",
        "tags": ["Business", "Economic Development"],
    }
]


# Institutional and supplemental calendars (consolidated source registry).

sources.extend([
    {
        "name": "SNF Parkway — creative technology events",
        "url": "https://parkway.eventive.org/Public_Events_Calendar",
        "source_kind": "web_events_page",
        "title_pattern": r"tech|creative|emergence",
        "tags": ["Culture", "Tech Community", "Education"],
    },
    {
        "name": "The Incubators at Hagerstown Community College",
        "url": "https://incubatorhcc.com/events",
        "source_kind": "web_events_page",
        "tags": ["Startup", "Business", "Education"],
    },
    {
        "name": "1 Million Cups Baltimore",
        "url": "https://www.1millioncups.com/s/account/0014W000039mdtnQAA/baltimore-md",
        "source_kind": "one_million_cups",
        "tags": ["Startup", "Business", "Professional Networking"],
    },
    {
        "name": "Impact Maryland — The Banner",
        "url": "https://impactmaryland.thebaltimorebanner.com/",
        "source_kind": "banner_events",
        "tags": ["Business", "Politics", "Community", "Economic Development", "Professional Networking"],
    },
    {
        "name": "The Banner Events",
        "url": "https://www.thebanner.com/events/",
        "source_kind": "banner_events",
        "tags": ["Business", "Politics", "Community", "Professional Networking"],
    },
    {
        "name": "Greater Baltimore Committee Events",
        "url": "https://gbc.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Business", "Economic Development", "Politics", "Professional Networking"],
    },
    {
        "name": "Park Heights Renaissance Events",
        "url": "https://boldnewheights.org/events/",
        "feed_url": "https://boldnewheights.org/wp-json/tribe/events/v1/events?per_page=50",
        "source_kind": "tribe_events",
        "tags": ["Community", "Community Organizing", "Economic Development", "Politics"],
    },
    {
        "name": "Visit Baltimore Events",
        "url": "https://baltimore.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Community", "Culture", "Business"],
    },
    {
        "name": "University of Maryland Medical Center Public Events",
        "url": "https://www.trumba.com/events-calendar/eastern-time/ummc",
        "source_kind": "web_events_page",
        "tags": ["Health", "Education"],
    },
    {
        "name": "Johns Hopkins Carey Business School Baltimore Events",
        "url": "https://carey.jhu.edu/events?location=Baltimore%2C+MD",
        "source_kind": "web_events_page",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "Morgan TechFest 2026",
        "url": "https://www.morgantechfest.com/",
        "source_kind": "web_events_page",
        "tags": ["Technology", "AI", "Business", "Tech Community"],
    },
    {
        "name": "2026 Data and Analytics Summit",
        "url": "https://achievingthedream.org/event/2026-data-and-analytics-summit/",
        "source_kind": "web_events_page",
        "tags": ["Data Science", "AI", "Education", "Economic Development"],
    },
    {
        "name": "AASHE 2026 Conference and Expo",
        "url": "https://www.aashe.org/conference/",
        "source_kind": "web_events_page",
        "tags": ["Environment", "Climate", "Energy", "Education"],
    },
    {
        "name": "Security Standardisation Research Conference 2026",
        "url": "https://ssresearch26.umbc.edu/",
        "source_kind": "web_events_page",
        "tags": ["Technology", "Cybersecurity", "AI", "Education"],
    },
    {
        "name": "2026 Annual Carey Finance Conference",
        "url": "https://carey.jhu.edu/events/2026-annual-carey-finance-conference",
        "source_kind": "web_events_page",
        "tags": ["Finance", "Business", "Education", "Professional Networking"],
    },
    {
        "name": "2026 Hopkins International Therapeutic Endoscopy Course",
        "url": "https://www.hitec-course.com/",
        "source_kind": "web_events_page",
        "tags": ["Health", "Education", "Science"],
    },
    {
        "name": "Johns Hopkins HCM Patient Symposium 2026",
        "url": "https://www.hopkinsmedicine.org/heart-vascular-institute/cardiology/hypertrophic-cardiomyopathy-hcm/hcm-patient-symposium",
        "source_kind": "web_events_page",
        "tags": ["Health", "Education", "Science"],
    },
    {
        "name": "COMPASS Conference 2026",
        "url": "https://compassinstitute4dei.com/events/EventDetails.aspx?id=2064586",
        "source_kind": "web_events_page",
        "tags": ["Business", "Economic Development", "Professional Networking"],
    },
    {
        "name": "Baltimore Development Corporation Events",
        "url": "https://baltimoredevelopment.com/events/",
        "source_kind": "bdc_events",
        "tags": ["Business", "Economic Development", "Professional Networking"],
    },
    {
        "name": "Baltimore Science Fiction Society",
        "url": "https://www.bsfs.org/bsfscldr.htm",
        "source_kind": "bsfs_events",
        "tags": ["Culture", "Community", "Literature", "Gaming"],
    },
])

# October 2026 web-search coverage audit; retain detail URLs absent from indexes.
sources.extend([{'name': 'Nava Baltimore civic technology events',
  'url': 'https://www.navapbc.com/events',
  'location_pattern': 'Baltimore',
  'source_kind': 'web_events_page',
  'tags': ['Technology', 'Tech Community']},
 {'name': 'Nava Open Source Summit: AI Futures',
  'url': 'https://www.navapbc.com/events/open-source-summit-ai-futures',
  'source_kind': 'web_events_page',
  'tags': ['Technology', 'Tech Community']},
 {'name': 'Johns Hopkins Technology Ventures Baltimore events',
  'url': 'https://ventures.jhu.edu/events/',
  'location_pattern': 'Baltimore|1812 Ashland|R[. ]+House',
  'source_kind': 'web_events_page',
  'tags': ['Technology', 'Tech Community']},
 {'name': 'JHU AI and Human Learning symposium',
  'url': 'https://hub.jhu.edu/events/2026/10/27/johns-hopkins-data-science-and-ai-institute-fall-2026-symposium-artificial-intelligence-and-human-learning/',
  'source_kind': 'web_events_page',
  'tags': ['Technology', 'Tech Community']},
 {'name': 'WomenHack Baltimore',
  'url': 'https://www.eventbrite.com/e/womenhack-baltimore-employer-ticket-november-19-2026-tickets-1982054249616',
  'source_kind': 'eventbrite_event',
  'tags': ['Technology', 'Tech Community']},
 {'name': 'Lean Coffee AI Baltimore',
  'url': 'https://www.eventbrite.com/e/lean-coffee-ai-edition-baltimore-october-2026-tickets-2001571852291',
  'source_kind': 'eventbrite_event',
  'tags': ['AI', 'Tech Community']},
 {'name': 'CONNECTpreneur Baltimore November forum',
  'url': 'https://www.eventbrite.com/e/big-idea-connectpreneur-baltimore-forum-nov-12-in-person-tickets-1991799132824',
  'source_kind': 'eventbrite_event',
  'tags': ['Technology', 'Business']}])

# December 2026 LifeTech watch: detail URLs supplement organizer feeds.
sources.extend([
    {
        "name": "BDC Innovation, Technology & Entrepreneurship",
        "url": "https://www.tedcomd.com/event/bdc-business-growth-ecosystem-series-innovation-technology-entrepreneurship",
        "source_kind": "web_events_page",
        "tags": [
            "Technology",
            "Business",
            "Startup",
            "Economic Development"
        ]
    },
    {
        "name": "Strive — Healthcare and Business Networking Baltimore",
        "url": "https://www.eventbrite.com/e/healthcare-and-business-networking-elevating-your-potential-baltimore-tickets-2003615686454",
        "source_kind": "eventbrite_event",
        "tags": [
            "Health",
            "Business",
            "Professional Networking"
        ]
    },
    {
        "name": "CONNECTpreneur Baltimore February forum",
        "url": "https://www.eventbrite.com/e/big-idea-connectpreneur-baltimore-forum-feb-4th-in-person-tickets-1991799845957",
        "source_kind": "eventbrite_event",
        "tags": [
            "Startup",
            "Business",
            "Professional Networking"
        ]
    },
    {
        "name": "2027 Carey Business of Health Conference",
        "url": "https://carey.jhu.edu/events/2027-carey-business-health-conference",
        "source_kind": "web_events_page",
        "tags": [
            "Health",
            "AI",
            "Science",
            "Business"
        ]
    }
])

# Public event sources cross-checked against the SponsorScout Baltimore rankings.
sources.extend([
    {
        "name": "AMA Baltimore",
        "url": "https://amabaltimore.org/category/events/",
        "source_kind": "web_events_page",
        "tags": ["Professional Networking", "Education"],
    },
    {
        "name": "Baltimore Business Journal Events",
        "url": "https://www.bizjournals.com/baltimore/event",
        "source_kind": "web_events_page",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "CONNECTpreneur",
        "url": "https://www.eventbrite.com/o/1964595573",
        "source_kind": "eventbrite_org",
        "tags": ["Entrepreneurship", "Professional Networking"],
        "title_pattern": "Baltimore",
    },
    {
        "name": "AIGA Baltimore",
        "url": "https://baltimore.aiga.org/upcoming-events/",
        "source_kind": "web_events_page",
        "tags": ["Art", "Professional Networking"],
    },
    {
        "name": "Greater Baltimore SHRM",
        "url": "https://www.chra.com/events/event_list.asp",
        "source_kind": "web_events_page",
        "tags": ["Career Growth", "Professional Networking"],
    },
    {
        "name": "AIA Baltimore",
        "url": "https://aiabaltimore.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Art", "Education", "Professional Networking"],
    },
    {
        "name": "Greater Catonsville Chamber of Commerce",
        "url": "https://members.catonsville.org/events",
        "source_kind": "web_events_page",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "No Boundaries Coalition",
        "url": "https://noboundariescoalition.com/news-events/",
        "source_kind": "web_events_page",
        "tags": ["Community Organizing", "Community"],
        "title_pattern": "^(?!(?:VIP Reception:|\\d{1,2}:\\d{2})).+",
    },
    {
        "name": "Belvedere Square Merchants’ Association",
        "url": "https://belvederesquare.com/whats-up-at-the-square/events/",
        "source_kind": "web_events_page",
        "tags": ["Community", "Music"],
    },
    {
        "name": "Association of Women in Rheumatology — Baltimore Chapter",
        "url": "https://www.awirgroup.org/meetings/calendar-of-events",
        "source_kind": "web_events_page",
        "tags": ["Health", "Professional Networking"],
        "title_pattern": "Baltimore",
    },
    {
        "name": "Spark Baltimore Founder Community",
        "url": "https://spark-baltimore.cobot.me/events",
        "source_kind": "web_events_page",
        "tags": ["Entrepreneurship", "Professional Networking"],
    },
    {
        "name": "The AI Collective — Baltimore",
        "url": "https://luma.com/calendar/cal-E74MDlDKBaeAwXK",
        "source_kind": "luma_calendar",
        "tags": ["AI", "Tech Community"],
        "location_pattern": "\\bBaltimore\\b",
    },
    {
        "name": "Bmore NOMA",
        "url": "https://www.bmorenoma.org/events",
        "source_kind": "web_events_page",
        "tags": ["Art", "Education", "Professional Networking"],
    },
    {
        "name": "CMAA Baltimore Chapter",
        "url": "https://cmaabaltimore.com/cmaa-baltimore-events/",
        "feed_url": "https://cmaabaltimore.com/wp-json/tribe/events/v1/events?per_page=50",
        "source_kind": "tribe_events",
        "tags": ["Education", "Professional Networking"],
    },
    {
        "name": "Maryland MedTech Week",
        "url": "https://www.marylandmedtechweek.com/events",
        "source_kind": "web_events_page",
        "tags": ["Health", "Technology", "Professional Networking"],
        "location_pattern": "\\bBaltimore\\b",
    },
    {
        "name": "Impact Hub Cooperative Community of Practice",
        "url": "https://baltimore.impacthub.net/impact-hub-baltimore-events-and-programs/",
        "source_kind": "web_events_page",
        "tags": ["Community Organizing", "Entrepreneurship"],
    },
    {
        "name": "BSidesCharm",
        "url": "https://bsidescharm.org/",
        "source_kind": "web_events_page",
        "tags": ["Cybersecurity", "Technology"],
    },
    {
        "name": "Baltimore Road Runners Club",
        "url": "https://brrc.com/races-events",
        "feed_url": "https://brrc.com/wp-json/tribe/events/v1/events?per_page=50",
        "source_kind": "tribe_events",
        "tags": ["Sports", "Health"],
    },
    {
        "name": "EO Baltimore",
        "url": "https://eobaltimore.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Entrepreneurship", "Professional Networking"],
    },
    {
        "name": "LifeTech",
        "url": "https://luma.com/lifetech",
        "source_kind": "luma_org",
        "tags": ["Health", "Technology", "Science"],
    },
    {
        "name": "TEDCO’s Entrepreneur Expo",
        "url": "https://www.tedcomd.com/events",
        "source_kind": "web_events_page",
        "tags": ["Entrepreneurship", "Business"],
        "title_pattern": "Entrepreneur Expo",
    },
    {
        "name": "IxDF Baltimore",
        "url": "https://ixdf.org/local-group/north-america/united-states/baltimore",
        "source_kind": "web_events_page",
        "tags": ["UX", "Education", "Professional Networking"],
    },
    {
        "name": "NAWIC Baltimore Chapter 135",
        "url": "https://nawicbaltimore.starchapter.com/meetinginfo.php",
        "source_kind": "web_events_page",
        "tags": ["Professional Networking", "Education"],
    },
    {
        "name": "Creative Alliance",
        "url": "https://creativealliance.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Culture"],
    },
    {
        "name": "Downtown Partnership of Baltimore",
        "url": "https://godowntownbaltimore.com/events/",
        "source_kind": "web_events_page",
        "tags": ["Community", "Economic Development"],
    },
    {
        "name": "INSIGHT ConneX",
        "url": "https://www.insightconnex.com/events/",
        "source_kind": "web_events_page",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "Southwest Partnership",
        "url": "https://swpbal.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Community Organizing", "Community"],
        "title_pattern": "^(?!.*(?:offices? closed|office closure)).+",
    },
    {
        "name": "University of Baltimore Center for Entrepreneurship and Innovation",
        "url": "https://involvement.ubalt.edu/cei/home/",
        "source_kind": "web_events_page",
        "tags": ["Entrepreneurship", "Education"],
    },
    {
        "name": "World Trade Center Institute",
        "url": "https://wtci.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Business", "Professional Networking"],
    },
    {
        "name": "Baltimore Tech Social",
        "url": "https://www.eventbrite.com/o/121251065456",
        "source_kind": "eventbrite_org",
        "tags": ["Tech Community", "Professional Networking"],
        "title_pattern": "Baltimore Tech Social",
    },
    {
        "name": "Baltimore Tech Week",
        "url": "https://www.bmoretechweek.com/",
        "source_kind": "web_events_page",
        "tags": ["Technology", "Tech Community"],
    },
    {
        "name": "The Gathering",
        "url": "https://bcyfund.org/event-calendar/",
        "source_kind": "web_events_page",
        "tags": ["Community", "Community Organizing"],
        "title_pattern": "\\b(?:The Gathering|Community Gathering)\\b",
    },
    {
        "name": "Colado Latino Network",
        "url": "https://www.coladonetwork.com/latino-community-events/",
        "source_kind": "web_events_page",
        "tags": ["Community", "Professional Networking"],
    },
    {
        "name": "Baltimore IGDA",
        "url": "https://igda.org/events/",
        "source_kind": "web_events_page",
        "tags": ["Game Development", "Technology"],
        "title_pattern": "\\bBaltimore\\b",
    },
    {
        "name": "GRCDO Business Networking Series",
        "url": "https://grcdo.org/business-networking/",
        "source_kind": "web_events_page",
        "tags": ["Entrepreneurship", "Professional Networking"],
    },
])

def _derive_group_name(source: dict) -> str:
    name = str(source.get("group_name") or source.get("name") or "").strip()
    if name:
        return name
    url = str(source.get("url") or "").strip()
    if "://" in url:
        host = url.split("://", 1)[1].split("/", 1)[0].replace("www.", "").strip()
        if host:
            return host
    return "Organization"


def _ensure_org_image_urls(source_list: list[dict]) -> None:
    for source in source_list:
        if source.get("orgImageUrl"):
            continue
        url = str(source.get("url") or "").strip()
        if not url:
            continue
        host = urlparse(url).netloc.replace("www.", "").strip()
        if not host:
            continue
        source["orgImageUrl"] = f"https://www.google.com/s2/favicons?domain={host}&sz=256"


_ensure_org_image_urls(sources)
apply_city_source_taxonomy(sources)
