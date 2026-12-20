
## 2026-11-09 — WhatsApp invite replacement

- Command: `git diff --check` — PASS.
- Command: `git grep -n -I -e JFlI9aRvNaGCTU2lOFXpOt -e J5P9iAcOyFKEw7k8zVx1X7` — PASS: three replacement links in two files; no old invite remains in tracked files.
- SHA-256 `js/reusableComponents.js`: `88ae4d1fb73b8da6b0c073ab7734739b4bf619e43c24fee1cb6ddae5ad709eed`.
- SHA-256 `personnel/juliancoy.html`: `1c8daf5f323dc1f2ddb26146f45b96a21eefa84d036ed22645205a67882d0ad7`.
- Static checks only; invite acceptance was not tested in WhatsApp.

## 2026-11-09 — Production publication

- Source base: `ce92f1d5445f14a250c0a3bbda76da2f12bfa8e0` plus invite changes fingerprinted above; r8-rowhome `52a73c2314d7ddbbafad698aafa46d6f072c7d12`.
- Command: `./cloudflare/scripts/build_cloudflare_site.sh` — PASS.
- Command: `npx wrangler deploy --dry-run` (Wrangler 4.120.1) — PASS.
- Built asset invite assertions — PASS: replacement present, old invite absent in both files.
- SHA-256 `cloudflare/worker.js`: `296f1baff71b4f67bb827774828ebda89f29a3f42cacc96cf29f805d9a521ab9`.
- SHA-256 `wrangler.toml`: `e30316cc74315a9bbbd752405c35279744d03b3f02a68f101cd750f56930ac97`.
- SHA-256 `.cloudflare/site/js/reusableComponents.js`: `88ae4d1fb73b8da6b0c073ab7734739b4bf619e43c24fee1cb6ddae5ad709eed`.
- SHA-256 `.cloudflare/site/personnel/juliancoy.html`: `f299d36e668e44df4ef30d1847e1900876ebcc60be6356d6476589794e5fe5e8`.
- Command: `npx wrangler deploy` — PASS; production version `382c46b1-27e7-4e51-9d88-340e5ec19ea4`.
- Initial Python urllib live check — HTTP 403 from client request; repeated using curl, which succeeded.
- Live verification: Python subprocess invoking `curl --fail --silent --show-error --location --max-time 30 URL`, asserting replacement present and old invite absent in shared JS and profile — PASS:

  - PASS GET https://codecollective.us/ (HTTP 200)
  - PASS GET https://codecollective-site.jcloiacon.workers.dev/ (HTTP 200)
  - PASS GET https://orgportal.cc/ (HTTP 200)
  - PASS GET https://orgportal.cc/assets/index-Jvzt11DA.js (HTTP 200)
  - PASS GET https://codecollective.us/js/reusableComponents.js?v=88ae4d1fb73b8da6 (HTTP 200)
  - PASS new invite present; old invite absent in js/reusableComponents.js?v=88ae4d1fb73b8da6
  - PASS GET https://codecollective.us/personnel/juliancoy.html (HTTP 200)
  - PASS new invite present; old invite absent in personnel/juliancoy.html

## 2026-12-16 — Play calendar sources and category

- `npm test -- --run` in calendar-next-app: PASS, 179 tests. `npm run typecheck --prefix calendar-next-app`: PASS.
- Live source probe with `scrape_web_events.parse_web_events_page` and `scrape_eventbrite.parse_eventbrite_event`: both returned zero; Eventbrite reported event over.
- Live probe `scrape_volo.scrape('https://www.volosports.com/baltimore')`: PASS, 3 dated cards extracted; first starts 2027-01-20 18:00 America/New_York. External page content may change.
- `git diff --check`: PASS.
- SHA-256: genCalendar.py f4df498ae791fc30ef73f05f14f4d3fde9500b7759d53bbec28bd3a110213170; scrape_volo.py 60af8eb6c70b40466785fc95e14f2eb0bc4483e2c12d37b454c7d8d71bffffe4; baltimore/event_sources.py 19dd32b36103ae571cdbb019d54a9ee67e4749c7af3de2d4eba3b89e64d74753; calendar-next-app/src/data/types.ts 04c0471277c35c9131943c3dae9659b9d89d9322c61a40ae27963b1d9c0f0d5e; sectors.ts 9804044585fb515b48be6c0a4f39ea2a935402edd93472b5fc51598b020c2eda; SectorIcon.tsx 3600465a1a7525ea7fe224d92dce57da0932202c750ac84f1e398e7648092d9b; tokens.css 22bf9157cb7d23ce973cc42ebdf00227af653eee8bdcfbde52af98142055ef89; both community_sectors.json files ec336d211825d4f588a416f2ba7d44ae0d5ea8aa552d7028d2cb4c224c6df337.

## 2026-12-16 — Weighted classification, initial test

- `python -m pytest -q tests/test_calendar_classification.py`: FAIL, 2 passed and 2 failed; a single playtime mention and multiple terms in one rule group did not reach the threshold. Corrected in the subsequent run.
- SHA-256: calendar_classification.py 2cc8e216f85493defb9162dd504ab8fa7269cd5512ddacfc6475ab673ca0a274; genCalendar.py 41eb4c47e6e43a5ec8837967d89c5052130a1fc8fd6127cb9a1efee8a710b752; scrape_web_events.py 83af6fce111eab24ee72ef155d5c08c4c420c725e9636eddf2126c868141d530; tests/test_calendar_classification.py d907378922977239776d941c89a4868777ff1b3a5b1c14ecb1ba05fccb5ba456.

- Follow-up `python -m pytest -q tests/test_calendar_classification.py`: PASS, 4 tests; classifier SHA-256 f9a1a0ca7fd440c6280b7304e69f07b4800017aa838390267414ecbd0c3e4d10; other file fingerprints as in the initial run.
- Saved Baltimore feed classification probe: 9 Pratt Play listings and NSBE Baltimore event scored Technology 4; classifier fingerprint as above, input `baltimore/upcoming_events.json` at the existing workspace revision.

- Final `python -m pytest -q tests/test_calendar_classification.py`: PASS, 4 tests; `python -m pytest -q tests/test_scrape_web_events.py`: PASS, 10 tests. `git diff --check`: PASS.
- Final saved-feed probe: 11 Pratt Play listings and NSBE Baltimore event scored Technology 4. Input `baltimore/upcoming_events.json` SHA-256 425e4df6235542a3a060395a651b3c0d93cd61e1eae04fe356259a2c057f6b80 (also the input for the previous saved-feed probe).
- Final SHA-256: calendar_classification.py 245f695dc3a232dd99b3917f26feb94431b688840697609d4ed10cb15a9be7d1; genCalendar.py 41eb4c47e6e43a5ec8837967d89c5052130a1fc8fd6127cb9a1efee8a710b752; scrape_web_events.py 83af6fce111eab24ee72ef155d5c08c4c420c725e9636eddf2126c868141d530; tests/test_calendar_classification.py 51dab07bf6126cd9f4df55cff971fef631b125926c3457a5e941042351274809; tests/test_scrape_web_events.py 5ea2d3fd3d80abed8f7a252c60808bae84e96797c5583e3aa4e617c8572d1d30.

## 2026-12-16 — Play changes integrated with main

Base: 857faf358d3540c556339f878d9eb149767d988a. Staged patch SHA-256 before this log entry: 719ccefebf544fc87f2a85d6c974bea9a9b41eae307a40779ea7499ada4a8a07.

- npm --prefix calendar-next-app test: PASS, 181 tests.
- npm --prefix calendar-next-app run typecheck: PASS.
- python -m pytest -q tests/test_calendar_classification.py tests/test_scrape_web_events.py: collection failed because geopy was missing.
- Same pytest command in an isolated virtual environment with geopy installed: PASS, 18 tests.

## 2026-12-17 — Calendar Art and Music categories

Tested on base revision `76c54c1b` with patch SHA-256 `2ea263340d0431f0192356801dbf07eeae10a5f1808850feaa5726bf560deb59` before this log entry.

- `python3 -m pytest -q tests/test_calendar_classification.py tests/test_scrape_web_events.py` passed, 19 tests.
- `npm --prefix calendar-next-app test` passed, 182 tests.
- `npm --prefix calendar-next-app run typecheck` passed.
- `cmp data/category_maps/community_sectors.json calendar-next-app/src/data/lenses/community_sectors.json` passed.
- `git diff --check` passed.

## 2026-12-17 — Calendar topic discovery

Base revision `76c54c1b`. Saved Baltimore feed SHA-256 `80994b6d44080ea21fa71e171623e4492a61787a5212b3a873730c0bf7ebd651`.

- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 12` passed on the initial title and description prototype. It modeled 777 distinct texts from 1,711 rows.
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20` passed with URL removal and alphabetic tokenization. All 777 modeled rows were accounted for across 20 clusters. Script SHA-256 `7d6b1c6f16eee778e2537545d569815ef016ea456f764229789f33bdaf219634`.
- `git diff --check` passed.

## 2026-12-17 — Calendar Next shared navigation

- Command `./scripts/build_calendar_next.sh` failed on a duplicate import and props declaration at content fingerprint `d01b2d54bedf4b482050d41a3bedface87b98457a78ae2e47757f32ba9d58805`.
- Command `./scripts/build_calendar_next.sh` passed TypeScript and Vite build at content fingerprint `0913d257ee4231123dfa41d214ccb64f1101a7463addfc52f418a1007aefa1b4`.

## 2026-12-17 — Calendar topic series weighting and embedding comparison

Base revision `76c54c1b`. Script SHA-256 `6e746f33c47dca5dbdf58c2b414d4e514a55bfdab7d660e9de455e5a64f78ca8`. Baltimore feed SHA-256 `80994b6d44080ea21fa71e171623e4492a61787a5212b3a873730c0bf7ebd651`.

- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20 --no-series-weighting --probe 'Orioles=orioles' --probe 'Skating=\bskat(?:e|ing)\b'` passed. Largest groups contained 49 of 129 Orioles matches and 11 of 13 skating matches.
- The same command with weighting enabled (omitting `--no-series-weighting`) passed. Largest groups contained 129 of 129 Orioles matches and 13 of 13 skating matches.
- `git diff --check` passed.
- The weighted command with `PYTHONPATH=/tmp/calendar-embedding-deps OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1` and `--embedding-model /tmp/calendar-minilm` passed. MiniLM revision `c9745ed1d9f207416be6d2e6f8de32d1f16199bf`, weights SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`, sentence-transformers 3.4.1 and transformers 4.48.3. Largest groups contained 129 Orioles matches among 140 events and 12 skating matches among 34 events. All three runs assigned all 777 modeled events.
- Local Chromium smoke check via Playwright and `node /tmp/code-collective-calendar-review.mjs` passed at 1440px and 390px against build fingerprint `65a847c7b8714e7eecd4ef04b9d98e9bc151ac7946669361ca368b045fcd7966`. The browser rendered the Baltimore feed, matched the homepage navigation links, and verified search placement, sticky header positioning, and no horizontal overflow.

## 2026-12-17 — Calendar Next toolbar dropdown

- Command `./scripts/build_calendar_next.sh` passed TypeScript and Vite build. Served build fingerprint `8ac47d7756ab335666d4565878b39cf862e7234e7b1fd5b601e6e3f32104b495`.
- Command `node /tmp/code-collective-calendar-review.mjs` passed at 1440px. Its 390px assertion incorrectly required the taller search button to start inside the view button. Corrected the assertion to check center alignment.
- Command `node /tmp/code-collective-calendar-review.mjs` passed at 1440px and 390px on the same build after the assertion correction. Verified a single toolbar row, keyboard opening and dismissal, all four city-preserving links, and sticky positioning.

## 2026-12-17 — Local calendar classification preview

- Build command: `VITE_BASE=/ VITE_DATA_SOURCE=snapshot VITE_SNAPSHOT_DATE='17 December 2026' npm --prefix calendar-next-app run build:only -- --outDir /tmp/codecollective-classifications.0jZAK1`. Passed. Built app SHA-256 249aa4926edde5fdb4759080ca1cbfae02ee8ed0c3d84fc6cb0782338e09bafe.
- Playwright Chromium smoke check via `node --input-type=module` passed. Clicked Art, Music, and Play at `http://127.0.0.1:4178/` and verified each became selected. Baltimore preview feed SHA-256 2d38826cc541c29c799cd68893078a83092356ce46ab04396b38c8669922b714.
- The same check opened `/topics.html` and verified all 20 topic sections. Review HTML SHA-256 2b4d6bd033d01fc8a1610b3a9bc7c93ac3cbc59442a9cc48eaf4b8676332c68b.

## 2026-12-18 — Docker calendar classification preview

- `VITE_BASE=/calendar-next/ VITE_DATA_SOURCE=snapshot VITE_SNAPSHOT_DATE='17 December 2026' npm --prefix calendar-next-app run build:only -- --outDir <temporary directory>` passed. App SHA-256 `eb0f82c1358f377311e0d68eb5931527431a5d48f0ab251d728d1d5d878d2b65`.
- Verified the calendar and topic review over port 8877 in the existing `codecollective-website` Docker container. Playwright via `node --input-type=module` passed for the Art, Music, and Play filters, all 20 topic sections, and the return link. Baltimore snapshot SHA-256 `2d38826cc541c29c799cd68893078a83092356ce46ab04396b38c8669922b714`. Topic page SHA-256 `f9af06d89f0a5191b8915445174c5e51efb0f5c9f38a637f229be2511b356cba`.

## 2026-12-18 — Calendar hover fills

- Docker preview build with VITE_BASE=/calendar-next/ and VITE_DATA_SOURCE=snapshot via npm --prefix calendar-next-app run build:only passed. Source CSS SHA-256 b0ad61704eb31c4d60a2db6f5ba30710a7a9cd8c44deb26b44583c7707d579cb.
- Playwright Chromium via node --input-type=module verified unchanged Art filter fill and a visible hover edge in light and dark mode, plus stable selected fill.

## 2026-12-18 — Tech Party search in Docker preview

- Playwright Chromium via `node --input-type=module` passed. Searching for “tech party” at `http://127.0.0.1:8877/calendar-next/` displayed Tech Party Tuesday after refreshing the Baltimore preview snapshot. App SHA-256 `eb0f82c1358f377311e0d68eb5931527431a5d48f0ab251d728d1d5d878d2b65`. Source feed SHA-256 `80994b6d44080ea21fa71e171623e4492a61787a5212b3a873730c0bf7ebd651`. Preview feed SHA-256 `eb9ecac7a91f2d2bd8a714c52fc9c3f61d373d143873bdb56d4e91412bc31b41`.

## 2026-12-18 — Docker calendar mounted feeds

Tested file fingerprint: 08cf9a627ac843a41f957d5b8ed9e0433f07a40f2f1f198955a3148ab6dcdbe0.

- VITE_BASE=/calendar-next/ VITE_DATA_SOURCE=local npm --prefix calendar-next-app run build -- --outDir /tmp/codecollective-mounted.kVjEAH passed, including TypeScript.
- npm --prefix calendar-next-app test -- src/data/fetchEvents.test.ts passed, 11 tests.
- Playwright Chromium via node --input-type=module verified the Docker app fetched the mounted Baltimore feed with Cache-Control: no-store, returned Art and Music tags, and displayed Tech Party Tuesday when searched.

## 2026-12-18 — run.py selects mounted calendar feeds

Tested file fingerprint: 435dbfa067486d85f24bbcbbe85250ef017cb2678ae7212cc99644edf4987594.

- VITE_BASE=/calendar-next/ npm --prefix calendar-next-app run build -- --outDir /tmp/codecollective-runpy.mNQvoi passed, including TypeScript.
- npm --prefix calendar-next-app test -- src/data/fetchEvents.test.ts passed, 11 tests.
- Playwright Chromium via node --input-type=module verified that the standard build selected the mounted feed on the Docker site and found Tech Party Tuesday.

## 2026-12-18 — Maryland calendar scraper placeholders

- python3 -m pytest -q tests/test_scrape_web_events.py failed during collection on an I/O error in the parent workspace. The retry with --rootdir=. --confcutdir=. passed all 15 tests. Tested source and fixture fingerprint 7a30566550dd4b9e15e052f598bebd4647061902a13fcfe7693333677f727f49.
- curl -fsS http://localhost:8877/api/calendar/baltimore verified the mounted Docker feed has no Maryland placeholder rows and still includes Tech Party Tuesday. Baltimore feed SHA-256 c907000e3ff4840f89ff4c8556656a9f5ef6160dfdec0b481cb950f295990c6f.

## 2026-12-18 — Baltimore local preview recovery

- After restarting the existing `codecollective-website` container, `curl --retry 4 --retry-connrefused --max-time 15 -fsS http://127.0.0.1:8877/api/calendar/baltimore` succeeded and returned 1,703 rows. Response SHA-256 `4bc3a9301249f8b690b811ef6b71fc6d6a3b0aa89731cbb1692d904c9c4493c8`.
- Chromium smoke check via `node --input-type=module` passed. Verified the local feed returned HTTP 200 and the Baltimore events heading rendered without the feed error. Served build index SHA-256 `90a51005ce8fecf6679c2a00f127ef3b4e05e9acabe5486fb2d8718f1455da01`. Server script SHA-256 `dd91d4eabb9d2fa0361c2a01787e99f82584affce63c793886651143a1544a11`.

## 2026-12-18 — Filtered Calendar Next subscriptions

- Content fingerprint `876fe7f8edd6495cf7b292964780e7b5acc2bad83e305d1c250dc5d039ce786c` covers the served build entry, subscription bundle, Worker, Docker handler and image recipe, targeted tests, dependency lock, and mounted Baltimore event data.
- `./scripts/build_calendar_next.sh` passed TypeScript and both client and subscription builds.
- `npm --prefix calendar-next-app test -- src/data/subscription.test.ts src/data/calendarLinks.test.ts` passed all 21 tests, including combined filters and a new matching event appearing on refresh.
- `node_modules/.bin/esbuild cloudflare/worker.js --bundle --format=esm --platform=browser --outfile=/tmp/codecollective-subscription-worker.mjs` passed.
- Chromium and the bundled Worker smoke check via `node --input-type=module` passed. Selecting Technology then Subscribe produced an ICS feed of 155 events from the live-mounted Docker data. The Worker returned the same event count with that data. Verified the calendar links, missing-filter rejection, the Worker HEAD response, and the all-city link after clearing filters.

## 2026-12-18 — Government and Politics classification

- Tested content fingerprint `be483a5ad2ca03c4a676655ef72f233f344aa42895a4e4297259cdac18407c6f` covers the classifier, generation and Docker entrypoints, classification and subscription test files, built calendar entry, and Baltimore feed.
- `python3 -m pytest -q tests/test_calendar_classification.py` failed during collection on an I/O error in the parent workspace. Ran with `-c /dev/null --rootdir=. --confcutdir=.` to scope collection. Two intermediate runs each had 6 passes and one fixture failure. Corrected the venue fixture schema and the expected existing Technology tag. Final scoped run passed all 7 tests.
- `./scripts/build_calendar_next.sh` initially failed on a partial RawEvent fixture in the subscription test. After completing the fixture, the build passed, and `npm --prefix calendar-next-app test -- src/data/subscription.test.ts` passed both tests.
- Mounted Docker feed and Chromium check via `node --input-type=module` passed. Baltimore had 117 Government and 15 Politics events with zero overlap. A Politics subscription included Tech Party and excluded the Harford County Government calendar.

## 2026-12-18 — Baltimore party calendar sources

- Fingerprint `4643c5bfa48079c4f53715303037a07f8bfc28af8afbc52dd8f9105e5d2e6931` covers the scraper, source config, generation and classification code, regression test, and refreshed Baltimore JSON.
- Targeted live scrape through `python3 -u -` using the normal `fetch_all_sources` and classification entrypoints succeeded. Maryland Democratic Party returned 12 dates, Working Families Party returned one nationwide online event, and Baltimore County Republican Party returned zero upcoming events. The imported rows had Politics and no Government tag.
- `python3 -m pytest -q -c /dev/null --rootdir=. --confcutdir=. tests/test_scrape_mobilize.py` passed.
- Chromium and Docker API check via `node --input-type=module` passed. Baltimore served all 13 records and the Politics iCalendar subscription included them.

## 2026-12-18 — Mixers Thursday karaoke

- Content fingerprint `33efbc5212bfb4678b2bcac4c7fe2b7c998c5da326b8bf901602a312a11014a3` covers recurrence expansion, tests, manual seeds, and the mounted Baltimore feed.
- `python3 -m pytest -q -c /dev/null --rootdir=. --confcutdir=. tests/test_calendar_dedupe.py` passed both tests. A focused expansion check via `python3 -` verified 52 Thursday dates at 9 p.m., including the change from UTC-05:00 to UTC-04:00 in March.
- The initial Chromium locator timed out because its exact text omitted the recurrence label. A browser diagnostic showed the visible occurrences. Chromium and Docker API smoke check via `node --input-type=module` with the corrected locator passed. All 52 entries carry Music and Play tags and the event renders in Calendar Next search.

## 2026-12-18 — Agenda event borders

- `./scripts/build_calendar_next.sh` passed. Tested content fingerprint `1106bc94ce8e7084eca3ed9878793e23ee4ae2a774843b9a6d8dba2da432a6ca` covers the served entry, Agenda code, Month grid, and color tokens.
- Chromium via `node --input-type=module` passed against the bind-mounted Docker preview at 1440px and 390px. Checked all four borders against the Month view's Play color, observed varied unfiltered borders, and verified no horizontal overflow. A follow-up explicitly enabled the app's dark theme and verified Month and Agenda color parity there.

## 2026-12-18 — Leon’s of Baltimore events

- Tested data and code fingerprint `d8aaf58e5192db41fb3068e2431f115aace6766bb62d642045d25cbe47aabae2` covers the manual seeds, refreshed Baltimore feed, recurrence and classification code, and browser build entry.
- Targeted generation via `python3 -` and a `curl -fsS http://127.0.0.1:8877/api/calendar/baltimore` feed check passed. Verified six listings across 263 unique dates, the March daylight-saving change, and a single Season 19 premiere showing.
- Chromium via `node --input-type=module` verified that the mounted Calendar Next preview renders all six listings in the Leon’s search.

## 2026-12-18 — Agenda hover tint

- `./scripts/build_calendar_next.sh` passed. Tested content fingerprint `7ec83b95fe3c16184778f3d6f733b68de5133d25fc5504b830cbc26697fc6107` covers the served entry, hover styles, and Agenda event code.
- Chromium via `node --input-type=module` passed in light and dark themes against the Docker preview. Verified hover uses a 12% mix of the current event border color with the page background and retains the outline. Checked both per-event colors and the single-category filter override.

## 2026-12-18 — Maslow needs TF-IDF

- Tested content fingerprint `c6ebeaaeccb151a47812431831c456ccdca15bc695c5d21a39b4da69bab88b2b` covers the browser and subscription builds, Maslow profiles and classifier, filters and regression tests, and mounted Baltimore data.
- `npm --prefix calendar-next-app test -- src/data/filters.test.ts src/data/subscription.test.ts` passed the three subscription tests. The initial filter run failed on a fixture using `survival-health` instead of the existing `survival-and-health` slug. Correcting the fixture and running `npm --prefix calendar-next-app test -- src/data/filters.test.ts` passed all 32 filter tests.
- `./scripts/build_calendar_next.sh` passed; `node_modules/.bin/esbuild cloudflare/worker.js --bundle --format=esm --platform=browser --outfile=/tmp/codecollective-maslow-worker.mjs` also passed.
- Chromium and Worker smoke check via `node --input-type=module` verified 54 matching events for Baltimore’s Food need across Agenda, the mounted Docker ICS endpoint, and the bundled Worker. A simultaneous Community Sectors URL parameter did not constrain the Maslow lens.

## 2026-12-18 — Calendar Next recovery after a preview rebuild

- Initial Docker and Chromium checks via `curl -fsS` and `node --input-type=module` verified that the feed and fresh Finance deep link loaded. Docker logs recorded an older event-details module returning HTTP 404 while the feed returned HTTP 200.
- `./scripts/build_calendar_next.sh` passed. Tested fingerprint `cce464dc00132cae3524d8cf9df015a6c1a5de747c02090082fecc93b4439e16` covers the served entry, retry behavior, and Baltimore feed.
- Chromium fault-injection check via `node --input-type=module` verified that a 404 on the first event-details request showed Try again, then a retry reloaded the page and opened the original deep-linked event. The first assertion matched the title in several dialog elements. The refined heading assertion passed.

## 2026-12-18 — Baltimore calendar gap review

- Tested content fingerprint `288d2d313f7eacbfc45f3c93c08112e7e4502ed19f169513157483b526f1bb84` covers the Baltimore config, manual entries, mounted feed, generation and recurrence code, and browser build entry.
- Two targeted live probes through `fetch_all_sources` via `python3 -u` found events from 2640 Space, Baltimore French Language Meetup, Manor Mill, and Loud Communications. Our House, Meander Art Bar, Matthew Williams, and Charm City Riichi Eventbrite probes returned no upcoming events.
- Targeted generation via `python3` added 21 scraper results and eight manual listings expanding to 264 occurrences.
- Chromium and mounted API via `node --input-type=module` passed. Verified organizer listings, unique manual occurrence IDs, and Charm City Riichi events at both venues.

## 2026-12-18 — Calendar Next navbar divider

- `./scripts/build_calendar_next.sh` passed. Content fingerprint `6f45f921c18d762d38a9c9003c061c5a0d823c6ac4663d51cbd0b0214408515d` covers the served entry, Calendar Next styles and layout hook, and shared navbar stylesheet.
- Chromium via `node --input-type=module` passed at widths 390, 1158, and 1440px. Verified the divider was absent and the two sticky bars touched before and after scrolling. The homepage kept its original divider.

## 2026-12-18 — Filters dropdown

- `./scripts/build_calendar_next.sh` initially caught a missing ZIP lookup block during the component conversion. Restored the existing lookup logic and rebuilt successfully. Content fingerprint `12caf2105aad2be8782303577edf7e2265028ca94e14e206db5a95db259841e9` covers the served entry, app, toolbar, and dropdown code.
- Chromium via `node --input-type=module` passed at 390px and 1440px. Verified nonmodal anchoring within the viewport, expandable filter sections, draft application and persistence, and dismissal by Escape and outside click. Reviewed both viewport captures.

## 2026-12-18 — Calendar Next production release

- Reviewed and rebased release `27f43b6087ca8f9aca0e7fbfb80ddd99ad6f72c1` onto the latest upstream calendar refresh. Verified all 613 added Baltimore occurrences survived the merge. Parsed the two reconciled iCalendar files and verified unique UIDs while preserving the upstream entries and their UIDs.
- `npm --prefix calendar-next-app test` initially reported 180 passes and seven outdated snapshot expectations. Updated the snapshot expectations to reflect removed placeholders and the Government/Politics split. `npm --prefix calendar-next-app test -- src/data/snapshot.test.ts` then passed all 17 snapshot tests. Other Calendar Next test inputs were unchanged.
- `python3 -m pytest -q -c /dev/null --rootdir=. --confcutdir=. tests/test_calendar_classification.py tests/test_calendar_dedupe.py tests/test_scrape_web_events.py tests/test_scrape_mobilize.py` passed 25 tests. `node --test cloudflare/*.test.mjs` passed 38 tests. Rebase resolutions affected feed data and release notes, and the application and Worker test inputs were unchanged.
- `./deploy.sh --component site --target prod --dry-run` passed. `./deploy.sh --component site --target prod --skip-build` deployed Code Collective Worker version `fe2c7e11-f402-4191-94f2-2c434e10c102` from the validated bundle and passed its post-deploy checks.
- `node /tmp/cc-release-production-check.mjs 27f43b6087ca8f9aca0e7fbfb80ddd99ad6f72c1` verified the published revision and homepages on Code Collective and the Worker hostname, the OrgPortal homepage and its entry asset, the production Filters dropdown, and 55 matching events in both the Maslow Food Agenda and its iCalendar subscription.

## 2026-12-18 — Redistribute unclassified events by lens

- Content fingerprint `e1daf58243dd5f0311645393195ade50cdc3a7430ca8ec7569a9c719bdaab9f1` covers the app, classifiers, shared category maps, and regression tests.
- Seven-feed before/after audit via `node /tmp/cc-other-audit.mjs baltimore dc philadelphia pittsburgh hawaii virtual westvirginia` used a pinned December 18 clock. Baltimore Community Sectors Other went from 120 to 0; Maslow Other went from 1,570 to 887. Tech Meetups retained 82 General Tech listings and excluded 1,840 nontechnical listings.
- `npm --prefix calendar-next-app test -- src/data/filters.test.ts src/data/snapshot.test.ts src/data/subscription.test.ts` passed all 54 tests. `./scripts/build_calendar_next.sh` built successfully.
- Chromium via `node --input-type=module` verified Culture, Maslow Purpose & Service, Crypto & Web3, and General Tech against the Docker preview. The General Tech calendar subscription returned the same 82 events as Agenda.

## 2026-12-18 — Sparkle Space Eventbrite source

- Source probe via `python3 -u -` and the normal `fetch_events_from_source` path returned one organizer event with no unmatched sources or scrape errors. It confirmed the public listing’s December 18, 7–10 p.m. time and venue.
- `curl -fsS http://127.0.0.1:8877/api/calendar/baltimore` verified one matching Sparkle Space record in the mounted feed. Tested content fingerprint `339192d56006f1660806c936c2b0858bd4e0855684aa8c36584bc5263f102b57` covers source config, feed data, and scraper code.

## 2026-12-18 — Lens at the top of Filters

- `./scripts/build_calendar_next.sh` passed. Content fingerprint `2aa903a8012b471e50cc491fed39dd726c833a8f4168ced68f1e3a039e523195` covers the served entry and dropdown component.
- Chromium via `node --input-type=module` verified at 390px and 1440px that Lens is first and switching to Maslow Needs updates the category section directly below it.

## 2026-12-19 — Discovered calendar lenses

Source and model fingerprint f3da2be755d0bb4c3ba5b00ba22073994941cea4406ccb04f39bf73401b9b794.

- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics {baltimore,dc,philadelphia,pittsburgh,westvirginia,hawaii,virtual}/upcoming_events.json --clusters 16 --export-lens passed.
- VITE_BASE=/calendar-next/ npm --prefix calendar-next-app run build -- --outDir /tmp/codecollective-topic-lenses.VXnmsn initially failed TypeScript array indexing checks. The retry passed after fixing them.
- npm --prefix calendar-next-app test ran 191 tests. The only failure was an outdated unmapped-tag fixture. npm --prefix calendar-next-app test -- src/data/normalize.test.ts passed all 49 tests after correcting that fixture.
- Playwright Chromium via node --input-type=module verified both lenses on port 8877, selected Microsoft / Basics, and verified the topic was reflected in the URL.

## 2026-12-19 — Play, Art and Music tagging pilot

- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.evaluate_calendar_tags` passed on scikit-learn 1.8.0. Five series-disjoint folds over 43 curated listings across 27 groups. Macro F1: rules 0.681, TF-IDF 0.152, rules plus high-confidence TF-IDF 0.681.
- A sensitivity run of the same evaluator via `python3 -` combined the ice-skating, roller-skating and Santa-skating groups under one held-out group. Macro F1: rules 0.681, TF-IDF 0.051, hybrid 0.681. TF-IDF missed all six skating examples in this split.
- SHA-256: evaluator `730d39907321c3ba46319f632c131e0dbdb3a174199c73ec3ec8f7c42e087ef2`, pilot fixture `feac81e39d2c4e691ca984a0447c9b62c398881bcb112de50dafaff1dea8b570`, production rules `9464246a76fe2dc2549a429b2a8fd8da7ae74f9c43f312ebce6be51a5da82320`.

## 2026-12-19 — Transformer tagging pilot

- `PYTHONPATH=/tmp/calendar-embedding-deps OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 python3 -m scripts.evaluate_calendar_tags --embedding-model /tmp/calendar-minilm --nli-model /tmp/calendar-minilm-nli` passed. The same 43 listings were evaluated with the five-fold series split and with all skating held out together. Base prediction cutoffs were 0.50 and additions to the rules used 0.65.
- Macro F1 (series, all skating): rules 0.681/0.681, TF-IDF 0.152/0.051, rules + TF-IDF 0.681/0.681, embeddings 0.687/0.727, rules + embeddings 0.727/0.681, zero-shot NLI 0.613/0.613, and rules + zero-shot NLI 0.711/0.711.
- Encoding checkpoint: sentence-transformers/all-MiniLM-L6-v2 at `c9745ed1d9f207416be6d2e6f8de32d1f16199bf`. NLI checkpoint: cross-encoder/nli-MiniLM2-L6-H768 at `b95119ce93d3e065de6214e38cd4a97b0f2f2c6d`.
- SHA-256 for `scripts/evaluate_calendar_tags.py`: `9125df7a4c30478df8c1923b579cc12cd1dafb1a8d8350c214c018b57932424b`.
- SHA-256 for `tests/calendar/topic_benchmark.json`: `feac81e39d2c4e691ca984a0447c9b62c398881bcb112de50dafaff1dea8b570`.
- SHA-256 for `calendar_classification.py`: `9464246a76fe2dc2549a429b2a8fd8da7ae74f9c43f312ebce6be51a5da82320`.
- SHA-256 for `/tmp/calendar-minilm/model.safetensors`: `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`.
- SHA-256 for `/tmp/calendar-minilm-nli/model.safetensors`: `ec9c5b6a08b60d7a01b465c7ed44b496244dfd1bed3274c95875a74cea89ab35`.

## 2026-12-19 — Baltimore cluster PCA

- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20 --pca passed, 755 points and 8.3% variance in two components.
- The MiniLM run with PYTHONPATH=/tmp/calendar-embedding-deps OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 and --embedding-model /tmp/calendar-minilm passed, 755 points and 21.1% variance in two components.
- Playwright Chromium checked the rendered inline view. An initial check expected 8.2% because of rounding. The corrected check derived the expected figure from the model and passed both representation switches and cluster filters.
- SHA-256 bdf86975fcfd4db1d7a4f4a0916e4cfebad9a43d0da97b4afc9e83e19cc97419  scripts/discover_calendar_topics.py
- SHA-256 98aa1ba42428e7e87b591d80b74826aa0e7d6110c2414d302832434eab2b4891  baltimore/upcoming_events.json
- SHA-256 0d900a25c4f43339d36234edd49804e79d6725d031cbda407ebc1c3365fbdb00  ../.local/calendar-cluster-pca/calendar-clusters-pca.html

## 2026-12-19 — Code Collective cluster explorer

Tested source and PCA data fingerprint fecdd3dc19e771738ac96d848606e05644bc99dbc0c8de183675751b8df08044.

- VITE_BASE=/calendar-next/ npm --prefix calendar-next-app run build -- --outDir /tmp/codecollective-cluster-page.kLllH5 passed.
- Chromium via Playwright and node --input-type=module, using the Docker calendar at port 8877. Two initial checks timed out on the exact Cluster label. After giving both selects explicit accessible names, the browser check verified the link from the calendar, model switching, cluster filtering, search, event details, the return link, and layout at 360 px.

## 2026-12-19 — Cluster explorer hover menu, event pinning and 3D PCA

Source and chart data fingerprint 06bd195fee8661aec2353cd272bccef077bbbee6dd8537d2603dd5fec5450961.

- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20 --pca-dimensions 3 passed for TF-IDF. The MiniLM run with PYTHONPATH=/tmp/calendar-embedding-deps HF_HUB_OFFLINE=1 and --embedding-model /tmp/calendar-minilm also passed. Both retained all 755 event texts and their original cluster memberships.
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.discover_calendar_topics baltimore/upcoming_events.json --clusters 20 --pca passed; confirmed two coordinates per event.
- Playwright Chromium via node --input-type=module against the Docker explorer verified the hover menu, pinning from the menu, plot, and list, Unpin, PC3 display, rotation, pin retention after changing models, and no horizontal overflow at 360 px.

## 2026-12-20 — ICS event title decoding

- `python3 -m pytest -q -c /dev/null --rootdir=. --confcutdir=. tests/test_scrape_ics.py` exited 0. Source and test SHA-256 fingerprint `e6b17abead90b52470b78bd1473e760add8dff3b069ea218e91acffa74276662`.

## 2026-12-20 — Calendar topic data review

- `python3 -` (PCA dimensions, finite coordinates, cluster IDs, matching event order, and browser model vocabulary and centroid checks) exited 0. Source and data SHA-256 fingerprint `68d17a3e97f3fa32e6622a8ff50efe388be85690fd2f36b55df8e150239828dc`.

## 2026-12-20 — Demo Day video page

- `node --input-type=module` with local HTTP and Playwright Chromium checked homepage navigation, the three video embeds and their matching watch links, and overflow and player sizing at 390px and 1440px. Exit 0. Tested source and lockfile SHA-256 fingerprint `cbd2577e5697e8fd58367c213651344c9d56044acc8876f2f0fe39fd2868cea0`.

- `python3 -` production smoke check at deployed revision `d0da40bb` exited 1. Checked the public page and homepage link, embed and watch URLs, Worker homepage, OrgPortal homepage and its JavaScript asset. Build and deployment run `50594916974` passed.

- After the initial urllib request received HTTP 403, `python3 -` with curl checked those same production URLs and assertions, including the portal asset. Exit 0. Worker version `61d27e62-6f1c-493d-b504-8ad6769b1b09`.

## 2026-12-20 — SponsorScout Baltimore organizer coverage

- python3 -m pytest -q --rootdir=. --confcutdir=. tests/test_scrape_web_events.py tests/test_calendar_source_failures.py tests/test_received_event_sources.py passed (24 tests), then passed again with the BSidesCharm fixture (25 tests).
- After adjusting EO Baltimore's location parsing, python3 -m pytest -q --rootdir=. --confcutdir=. tests/test_scrape_web_events.py passed (18 tests).
- PYTHONPATH=. python3 /tmp/cc-sponsor-probe.py and the alternative, specialized, and final probe variants exercised the production source dispatcher against the public calendars. Live per-organizer outcomes are in baltimore/SPONSORSCOUT_EVENT_SOURCE_AUDIT.md. Follow-up dispatcher probes verified the CMAA and BRRC APIs, the BSidesCharm announcement, and the UBalt alternate events path (zero parsed rows).
- Verified that each of the 35 newly configured source URLs occurs once in the Baltimore source list. Final tested code SHA-256 aggregate: a53a3c06c3f34d0261466649a26526a314a0872cb470dbf007b4971b805d760a.
- git diff --check passed.

## 2026-12-20 — Cluster explorer zoom

Source and chart data fingerprint b7d409c1fcdfc97cd93a5bcafab099d8a8108a08a382bf5f5d3fdd6992a97bc7.

- node --check calendar-next-app/public/clusters/explorer.js passed.
- Playwright Chromium via node --input-type=module against the Docker explorer verified slider zoom, scroll-wheel zoom in 2D and 3D, reset to 100%, continued visibility of Rotate and Tilt in 3D, and no horizontal overflow at 360 px.
- git diff --check passed.

## 2026-12-20 — Cluster explorer visual review

Source and chart data fingerprint 2ce90f35aa09aa8291574595dea236125b69ddf4ded06387f4d9ae96854cc3f9.

- node /tmp/cc-render-explorer.mjs before, after, and final captured the Docker explorer in desktop light and mobile dark modes. Reviewed desktop and mobile renders visually.
- Playwright Chromium via node --input-type=module verified 3D zoom, pinning and unpinning, and no horizontal overflow at 390 and 1440 px.
- git diff --check passed.

## 2026-12-20 — Baltimore release review

- On f78d8919 with scraper and test SHA-256 aggregate fa0587da883b868ad54260562363b102337fa58e645fa29ecaa89728148076dd, `python3 -m pytest -q --rootdir=. --confcutdir=. tests/test_scrape_web_events.py tests/test_calendar_source_failures.py` passed all 24 after consolidating source filters. Requests emitted a dependency warning. `git diff --check` passed.
- `PYTHONPATH=. python3 /tmp/cc-refresh-added.py` initially stopped before fetching because two audit links identify API feeds. Matched those by feed_url for the refresh.
- At 6d4f50f9, the corrected refresh command retrieved 348 rows from the 35 sources, with seven reported fetch errors. PYTHONPATH=. python3 /tmp/cc-merge-added.py and python3 /tmp/cc-verify-release.py local confirmed 210 additions and preserved the baseline. Review found eight same-session duplicates. Generated ICS folding and HTML indentation produced whitespace warnings in git diff --check.
- Release tree 60665aece6cceac900e8e3ab0f8409bfceca1c61 (before this log entry). python3 -m pytest -q --rootdir=. --confcutdir=. tests/test_calendar_source_failures.py tests/test_startdmv.py tests/test_scrape_web_events.py passed 29 tests. Repeating the merge and local verification with the corrected matching rules and saved source responses confirmed 202 additions, 2354 Baltimore and 2584 combined, with matching ICS totals.
- Production d2b4b7dc on 2026-12-20. Calendar CI 50667285514 and Cloudflare Deploy 50667285529 succeeded. `python3 /tmp/cc-verify-release.py live` verified the entire city and combined name/time multisets, all 202 additions, and ICS samples (2354 and 2584 VEVENTs). The exact HTML assertion failed. `curl -fsSL` and `diff -u` confirmed only the expected social metadata was injected on the cluster page. Both explorer assets matched source via `sha256sum`.
