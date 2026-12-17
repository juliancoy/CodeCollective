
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
