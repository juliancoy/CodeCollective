# Code Collective 

[![Update Calendar](https://github.com/juliancoy/CodeCollective/actions/workflows/update-calendar.yml/badge.svg?branch=main)](https://github.com/juliancoy/CodeCollective/actions/workflows/update-calendar.yml)

The official website of Code Collective, deployed to Cloudflare Workers at
https://codecollective.us/.

## Deployment

Code Collective and Tech Party are separate applications. This repository builds
`.cloudflare/site/` and publishes `codecollective-site` for `codecollective.us`
and `www.codecollective.us`. The sibling TechParty repository builds its own
`dist/` and publishes `techparty-site` for `techparty.us`. Builds, releases and
rollbacks are independent; changing either site does not require releasing the
other, even when a page links to the other site or shares OrgPortal services.

Only for an explicitly requested workspace-wide release, use the coordinator:

```bash
./scripts/push-all.sh --deploy-all
```

It validates and publishes the independent repositories, runs distributed checks,
and deploys each application through its owning release flow. Pending database
migrations require an explicit review and backup before apply.

For only the Code Collective website:

```bash
./deploy.sh --component site --target prod
```

`codecollective-site` owns this website. OrgPortal independently owns
`orgportal-web` and its organization API; see
[OrgPortal releases](../OrgPortal/docs/deployment/RELEASE.md). PIdP owns identity,
and the MedTech/LifeTech wrappers are released from BmoreMedTech. Keep sibling
checkouts available for shared source and build inputs.

### OrgPortal tenants

OrgPortal is the independent open-source application. Code Collective, MedTech
and timebank communities are selected by hostname. Their domain owners forward
portal routes to the independent `orgportal-web` service:

| Domain | Community ID | Name |
| --- | --- | --- |
| `bmoretimebank.codecollective.us` | `bmoretimebank` | Bmore Timebank |
| `timebank.codecollective.us` | `timebank` | Code Collective Timebank |
| `medtech.social` | configured in OrgPortal | Baltimore MedTech |

The edge Worker recognizes Code Collective tenant subdomains automatically and
uses `ORGPORTAL_TENANT_HOSTS` for custom domains such as MedTech. Before serving
tenant navigation at the domain root, it verifies the hostname through
OrgPortal's generic `GET /api/portal/tenant` endpoint. Today that endpoint is
backed by `portal_tenants`, seeded from the known CodeCollective, timebank and
MedTech hosts. That table is the runtime seam for user-owned groups to set
appearance, enabled functionality and custom domains without a new Worker or
fork.

Each tenant has separate listings, exchanges, hour balances and notifications,
while sharing portal identities and application code. The main portal's
`code-collective` community remains separate from `timebank`. Public offers also
appear in the main website's shared community offers feed.

To provision the `timebank` community in an existing database with the timebank
schema already applied:

```bash
npx wrangler d1 execute org --remote --config ../OrgPortal/org-worker/wrangler.jsonc --file cloudflare/timebank-tenant.sql
```

This inserts only the tenant configuration and preserves existing settings on
repeat runs. Connect tenant hostnames as Cloudflare Custom Domains on
`codecollective-site`; Custom Domains are managed in Cloudflare, outside
`wrangler.toml`. The running Worker serves tenants at the domain root and
forwards the hostname to the org API. Tenant navigation uses `/`, `/users/login`
and `/chat`; listing links use `/?listing=…`. Assets use root paths such as `/assets/`. The `/p/` deployment has been removed
and `/p/` URLs return 404. Sign-in callbacks use `/auth/callback` at the portal
or tenant origin.

## Discover calendar topics

Use saved calendar feeds to explore potential categories before changing the live classifier.

```sh
python -m pip install scikit-learn
python -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20 > /tmp/calendar-topics.json
```

The report shows cluster terms, representative titles, and how often each existing category appears in
the cluster versus the full modeled feed. The model uses title and description text. Saved tags are
used only to measure overlap. Repeated title or description templates from the same source receive
less weight when fitting clusters. Use `--no-series-weighting` for the equal-weight baseline.

For a comparison with pretrained sentence embeddings, install `sentence-transformers` in the analysis
environment and pass `--embedding-model sentence-transformers/all-MiniLM-L6-v2`. This encodes event text
locally on the CPU after downloading the model. Both representations support title probes such as
`--probe 'Orioles=orioles' --probe 'Skating=skate|skating'`. Inspect cluster size as well as probe
concentration to see whether a cluster groups the intended events or absorbs unrelated ones.

Review representative titles across several cluster counts before mapping a group to an existing
category or proposing a new one. The command writes its report to standard output and leaves the input
feeds intact.

The calendar's **TF-IDF topics** and **aCURE-style topics** lenses use the same discovered
topic set. TF-IDF assigns the closest K-means centroid. The aCURE-style lens matches weighted
topic phrases and can assign multiple groups. Both leave the source tags intact. To refresh
the browser model from the supported city feeds:

```sh
python -m scripts.discover_calendar_topics \
  {baltimore,dc,philadelphia,pittsburgh,westvirginia,hawaii,virtual}/upcoming_events.json \
  --clusters 16 --export-lens > calendar-next-app/src/data/lenses/discovered_topics.json
```

## Calendar feed to org-backend

### Technical.ly source coverage (2026-11-25)

The November 4, 11, 18 and 25 Maryland newsletters were checked against the
existing regional source lists. Public organizer URLs belong in
`*/event_sources.py`, including institutional calendars; email tracking URLs and recipient data do not.
The existing nightly calendar workflow loads these lists. This audit does not
install an inbox reader or automatically discover new organizers in future mail.

| November 25 calendar item | Source and coverage |
| --- | --- |
| Big Table Institute: Systems Change & the Impact Economy | Virtual course page added; host returned HTTP 403. All six December sessions are also in `virtual/manual_events.json`. |
| 1 Million Cups Baltimore | Official community page wired to the existing scraper; its JavaScript-only response is recorded as unavailable, not an empty successful calendar. The December 2 meeting is in `baltimore/manual_events.json`; the published schedule supplies its 8:45 AM start, with no assumed end time. |
| Baltimore Tech Holiday Happy Hour | Robotics Club organizer added, plus the direct event because the organizer payload omits it. |
| AI Upskilling for Healthcare Careers | Upskilling Labs moved from DC to `multicity`, allowing the BioPark event to route to Baltimore. |
| MoCo Code & Coffee | Existing DC Meetup group retained. |
| Engineering and Business Networking | Strive organizer added to `multicity`; direct December 30 event retained because its organizer payload exposes only the first 12 of 2,000 events. Full organizer pagination is not implemented. The December 30 listing is also in `baltimore/manual_events.json` as a fallback; normal deduplication suppresses the scraped copy. |
| BioHub Maryland | Current MTC calendar added to `multicity`, removing the old Baltimore-only location restriction. The official January 12 registration page is also configured under DC/Rockville. |

Earlier editions add Colado Latino Network, Tyler Roper's Bmore Tech events,
Kevin Carter's entrepreneurship events, Dominique Owens' Temperaments in Tech,
HCC's institutional calendar, and Parkway's public creative-technology feed.
Existing HCEDA, Baltimore Climate Tech, 4MLK and Towson Blackthorn sources cover
Practical AI, Climate Tech Meetup, Bmore Lore and Sports and Technology.
Past events are still subject to the normal upcoming-event filter; the HCC index
no longer lists the November Spark Tank occurrence.

Partner announcements add K Street Capital's CRUSH event, Penn Center for
Innovation's calendar and multi-city Eventbrite organizer, the direct Celebration of
Innovation listing, and the Pittsburgh Builders Conference announcement.
Eventbrite detail scraping now reads structured event metadata instead of
mistaking its newer layout for an ended event. HCC and Eventive use explicit
published dates; Builders retains date-only precision.

MTC's main calendar and PCI's website also returned HTTP 403 during the audit;
their alternate registration/Eventbrite sources are separate from those failures.
Big Table and 1 Million Cups still need a readable live feed before full coverage
can be claimed. Do not substitute newsletter dates or publication dates for
scraped event data. Host validation runs and code fingerprints are recorded in
the local `.test-log.jsonl`, with output in `.test-output/newsletter-*.log`.

`update-calendar.yml` can now push newly generated events + organizations into the org backend ingest endpoint.

Configure these repository secrets in `CodeCollective`:

- `ORG_BACKEND_INGEST_URL` (example: `https://codecollective.us/api/org/api/network/ingest/calendar`)
- `ORG_BACKEND_INGEST_TOKEN` (must match the Cloudflare org Worker `ORG_INGEST_TOKEN` secret)

## Community offers on the homepage

The homepage reads public, open offers from the shared portal through
`/api/org/api/timebank/public-offers`. Cards include the member, timebank, hours,
photo and a link to the original listing. Member-only offers and requests are
excluded. There is no copied listing data or second timebank service.

The existing site Worker proxies this endpoint to OrgPortal's org Worker; apply the
timebank migrations through `0024` before deploying the portal API and website.
A plain static server alone cannot provide this API.

Browser acceptance uses the actual site Worker, portal build and org Worker with
the local SQLite/identity fixture. With Node 24+:

```bash
npm --prefix ../OrgPortal/web ci
npm --prefix ../OrgPortal/org-worker ci
npm --prefix ../OrgPortal/chat-worker ci
VITE_PUBLIC_BASE=/ npm --prefix ../OrgPortal/web run build -- --outDir /tmp/codecollective-offers-portal
docker run -d --rm --name codecollective-offers-selenium -p 4446:4444 --shm-size=2g selenium/standalone-chromium:latest
node tests/community-offers-browser.mjs
docker stop codecollective-offers-selenium
```

Screenshots are saved to `/tmp/codecollective-offers-acceptance`. The test covers
public visibility across communities, portal links, photos, pagination, desktop
and mobile layouts, empty/error states and safe rendering of member text.

## Contributing to the Project

Thank you for your interest in contributing to the Code Collective website! Below are instructions to help you get started with testing your changes locally, creating pull requests, and ensuring your contributions follow our guidelines.

### How To Get the files, Test Locally, and create a Pull Request (Contribute!)

To test your changes locally, you can serve any branch using the `http-server` npm package. Follow these steps:

1. **Download Github Desktop**: This tool makes using Git easy and fun! Command line instructions are also included in this guide  
    **Windows:**  
   https://desktop.github.com/download/  
    **Ubuntu**

```bash
sudo wget https://github.com/shiftkey/desktop/releases/download/release-3.1.1-linux1/GitHubDesktop-linux-3.1.1-linux1.deb
### Uncomment below line if you have not installed gdebi-core before
# sudo apt-get install gdebi-core
sudo gdebi GitHubDesktop-linux-3.1.1-linux1.deb
```

2. **Fork the repository**:
   At the top of this page, click "Fork", and make your own copy of this repository
3. **Clone the repository**:  
   **GitHub Desktop:**

   - Open GitHub Desktop and go to `File` -> `Clone Repository`.
   - Select the URL tab and paste the repository link: `https://github.com/YOUR_ACCOUNT/BaltimoreCode-Coffee.github.io.git`
   - Make sure to clone the one from your own account, so that you have write permission!
   - Choose the local path where you want to clone the repository.
   - Click `Clone`.

   or if you prefer the command line:

   ```bash
   git clone https://github.com/YOUR_ACCOUNT/BaltimoreCode-Coffee.github.io.git
   ```

4. **Open VSCode** to the BaltimoreCode-Coffee.github.io folder
5. **Open a Terminal in VSCode**
6. **Install http-server**:
   ```bash
   npm install -g http-server
   ```
7. **Serve the project** without caching:
   ```bash
   http-server -c-1
   ```
   or, if you would like to be able to view with your phone over the local network
   ```
   sudo http-server -c-1 -a 0.0.0.0 -p 80
   ```
8. **Access the site** in your browser:

   - Open your browser and navigate to `http://localhost:8080`. You should see the website as it would appear with your changes applied.

9. **Make Changes** then refresh your browser page
   Once you've made and tested your changes, you can submit them for review by creating a pull request:

10. **Commit your changes**:

    - In GitHub Desktop:
      - Write a summary of your changes in the `Summary` field.
      - Optionally, add a description.
      - Click `Commit to <branch-name>`.

    or via command line:

    ```bash
    git add .
    git commit -m "Description of your changes"
    ```

11. **Push your branch** to the remote repository:

    - Click `Push origin` in the toolbar.

    or via command line:

    ```bash
    git push origin <branch-name>
    ```

12. **Create a pull request**:

    - In GitHub Desktop:
      - Click `Branch` -> `Create Pull Request` to open the GitHub page.

    or via GitHub web:

    - Go to the repository on GitHub.
    - Click on the "Compare & pull request" button next to your branch.
    - Add a clear title and description for your pull request, explaining what changes you made and why.
    - Click "Create pull request".

### Additional Guidelines for Contributors

- **Write Clear Commit Messages**: Your commit messages should clearly describe the changes made. This helps maintainers and other contributors understand the changes.
- **Follow Coding Standards**: Ensure your code adheres to the project's coding standards. Consistent style and formatting are crucial for maintaining a clean codebase.

- **Ask for Help**: If you're unsure about any part of the process, feel free to ask for help by opening an issue or commenting on an existing one. The community is here to support you!

- **Review the Documentation**: Before contributing, it’s a good idea to review the existing documentation to understand the project's structure and guidelines.
