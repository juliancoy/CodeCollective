# Scraping Policy

## Goal
Keep event ingestion reliable without getting blocked, banned, or causing undue load on source websites.

## Required Standards
- Identify as a bot:
  - Use `CodeCollectiveBot/1.0 (+https://github.com/juliancoy/CodeCollective)` or a compatible transparent UA.
- Rate limit by host:
  - Minimum 1 second between requests to the same host.
  - Use per-domain overrides in `data/scrape_host_policy.json` for stricter pacing on sensitive hosts.
- Timeouts:
  - Every request must set a timeout (default 30s).
- Retries:
  - Retry transient failures (`429`, `500`, `502`, `503`, `504`) with exponential backoff.
  - Respect `Retry-After` when present.
- TLS:
  - Do not disable certificate verification (`verify=False` is disallowed).
- Robots:
  - Perform robots.txt-aware preflight checks before fetches (enabled in shared client).
  - The iCalendar importer may subscribe to Google Calendar's published `/calendar/ical/<id>/public/basic.ics` feeds, which share the calendar site's crawler exclusion. Host pacing, timeouts, and caching still apply.
- Conditional requests:
  - Revalidate cached responses with `ETag` / `If-None-Match` and `Last-Modified` / `If-Modified-Since` when the source supports them.
  - Reuse cached bodies after `304 Not Modified` responses instead of downloading and reparsing unchanged content.
- Telemetry:
  - Record request count, latency, retries, `429`, `5xx`, failures, robots requests, and `304` revalidations by host.
  - Write each run to `.cache/codecollective-scrape-telemetry.json`, summarize it in GitHub Actions, and retain the full report as a workflow artifact.
  - Telemetry is diagnostic and must not block calendar publication.

## Implementation Rule
- New or updated scrapers should use shared helpers in `http_client.py`:
  - `build_session(...)`
  - `polite_get(...)`
  - Do not call `requests.get(...)` directly in new scraper code.

## Source Respect and Safety
- Prefer official feeds/APIs (ICS, JSON-LD, public APIs) over brittle DOM scraping.
- Keep scraping cadence moderate; avoid unnecessary repeated fetches.
- Prefer cached/conditional fetch paths when available.
- If a source repeatedly returns `403`/`429`, back off and avoid hammering.

## Operational Guardrails
- Track scrape failures by source and host.
- Disable or cool down sources with persistent blocking patterns.
- Re-enable only after validating source stability.

## Professionalization Backlog
1. Add per-domain failure budgets and automatic cooldown windows based on scrape telemetry.
2. Use telemetry history to tune host pacing and source-kind concurrency conservatively.
3. Continue migrating legacy scraper modules that still call `requests.get(...)` directly to the shared polite HTTP client.
