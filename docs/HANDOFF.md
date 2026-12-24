# Shared handoff — discovery engine ↔ mobile frontend

Last checked: 2026-12-24 (Asia/Seoul). Baseline: GitHub draft [PR #1](https://github.com/PikoChuu14/seoul-outing-plan/pull/1), `feat/seoul-event-import` at `20631a3224bd8524bd96e147f09fd6537af701eb`. The importer is on that branch, not yet merged into `main`. This document records the observed baseline and proposals, not unpushed work or a guarantee of current live results.

## Current state and owners

| Area | State / owner |
| --- | --- |
| Discovery | Python 3.10+ standard-library CLI prototype. `seoul_events.py`, `EVENT_IMPORT.md`, root `tests/`. Discovery chat owns it. |
| Data source | Seoul cultural-event dataset OA-15486; public five-row sample and synthetic offline fixtures. Source attribution is retained. |
| Verified in PR | PR reports eight offline tests passed; live public sample returned five accepted records on 2026-12-23. No retest performed here. |
| Missing | Secure production/full-feed retrieval, commercial pop-up coverage, persistence, scheduled refresh, verified coordinates, and HTTP event API are not implemented in this baseline. |
| Mobile | Not started at the baseline. Frontend chat owns `mobile/` on separate `feat/mobile-map` branch. |
| Integration | Frontend can work independently with a synthetic normalized feed through a replaceable data adapter; connect the real API after the engine publishes a verified contract. |

See the source implementation and instructions on the discovery branch: [EVENT_IMPORT.md](https://github.com/PikoChuu14/seoul-outing-plan/blob/feat/seoul-event-import/EVENT_IMPORT.md), [seoul_events.py](https://github.com/PikoChuu14/seoul-outing-plan/blob/feat/seoul-event-import/seoul_events.py).

## Verified discovery payload (CLI v0)

The existing CLI prints one JSON object to stdout (not an HTTP response). Current top-level fields:

| Field | Type / meaning |
| --- | --- |
| `source_mode` | string; `public_sample` or `saved_input` |
| `fetched_at` | UTC ISO timestamp for the live sample request, otherwise null |
| `as_of_kst` | date string, YYYY-MM-DD, Asia/Seoul |
| `dataset`, `attribution` | strings |
| `stats` | object: integer `input`, `accepted`, `expired`, `duplicate`, `invalid` |
| `events` | array of normalized event records |

Each event has:

| Field | Type / meaning |
| --- | --- |
| `id`, `title`, `venue` | strings; ID is stable for the importer’s deduplication approach |
| `district`, `category` | string or null |
| `start_date`, `end_date` | YYYY-MM-DD strings, inclusive dates in Korea local time |
| `fee_status` | `free`, `paid`, or `unknown` |
| `fee_text` | string or null; display original fee text, not a guessed price |
| `source_url`, `source_dataset`, `attribution` | strings; preserve provenance |
| `organizer_url` | string or null |

There are **no address, coordinate, image, opening-hour, reservation, event-level freshness, or live availability fields** in this baseline. No HTTP endpoint, server URL, auth, pagination, query parameters, or error format is established. Source category is not proof that a listing is a commercial pop-up. Do not label all cultural events as pop-ups.

Run the current synthetic fixture from the discovery checkout:

```sh
python3 seoul_events.py --input tests/fixtures/seoul_sample.json --as-of 2026-12-23
python3 -m unittest discover -s tests -v
```

## Proposed mobile adapter and future location contract (not implemented)

The frontend should define its own typed normalized view-model and adapter consuming the verified CLI field names above. Keep mock fixtures in `mobile/` and clearly label their data mode in the app. Use a fixture date or rolling synthetic dates for predictable tests. A future event API can replace the fixture adapter without rebuilding the map/list UI.

Proposed additive field for discussion with the discovery/backend chat:

```json
{
  "location": {
    "latitude": 37.5665,
    "longitude": 126.978,
    "address": null,
    "status": "verified"
  }
}
```

The coordinate values above are **illustrative test coordinates, not a discovered event location**. Proposed semantics:
- `location` may be omitted or null, or have nullable `latitude`, `longitude`, `address`, and `status`: `verified`, `unverified`, or `unavailable`.
- Coordinates are WGS84 decimal degrees (latitude -90 to 90, longitude -180 to 180), geocoded/validated for the actual venue. Only finite, in-range, verified venue coordinates are eligible for real pins and distance calculations. Invalid/repeated provider coordinates must not become live pins.
- The actual field naming and validation/geocoding policy are a **proposal** for the producer/consumer to agree before integration. Until then, the frontend adapter supplies nullable location or explicitly synthetic coordinates for the demo. Missing/unverified locations remain in the event list with a clear location-unavailable state.
- Future backend should expose a versioned/explicitly documented event feed contract with a source/freshness indicator, empty vs error state, and verified location; decide actual endpoint and transport later. Never hard-code a fictional endpoint.

## Frontend MVP — acceptance criteria

1. Full-screen interactive Seoul map with original styling; pan/zoom and event markers for eligible mock/verified locations.
2. Draggable bottom sheet with collapsed, mid and expanded states; scrollable list of current/upcoming pop-ups/events, safe-area and gesture handling; category, date, venue, fee and source link where supplied. Show unknown fields honestly.
3. Marker tap highlights/selects corresponding card; card tap selects and focuses a valid marker; unlocated events remain listable. Selection stays synchronized as the sheet moves.
4. Live foreground user-location marker, contextual permission request, and recenter button. Denied/unavailable or simulator without a fix falls back to a Seoul overview. No background tracking or transmission of exact location during MVP.
5. Mock loading, empty, error, location-permission and unavailable-coordinate scenarios. Demo clearly identified as synthetic, not live data.
6. Expo/TypeScript structure under `mobile/`, accessible controls, iOS/Android compatibility, reproducible setup and smoke/adapter tests. Validate candidate maps for detailed Korean coverage, supported platforms and costs with current docs before selecting one; free/low-cost default, no billing activation without approval.
7. Defer login, AI itinerary generation, routing/navigation, booking, backend changes and live API integration until the relevant contracts are agreed.

## Deltas (only cross-stream changes)

Add compact dated entries only when an interface, payload, coordinate rule, dependency, or shared command changes; no full transcript or routine progress log.

### 2026-12-24 — initial handoff
- Status: observed draft PR #1; mobile not yet started.
- Contract: documented CLI v0 fields as checked against the actual discovery source. Location and future API remain proposals.
- Consumer action: build a typed mock adapter and map/list UX without waiting for backend; do not display live pins for location-less discoveries.
- Producer action: validate coordinates and agree the feed/API contract before switching the frontend to real data.
- Next delta format: date · owner · branch/commit/PR · old → new · affected files · consumer action · verified/proposed status. Paste just that delta into the other chat on demand if it cannot access the update yet.
