# Phase 1: Seoul cultural-event discovery

This is a minimal Python 3.10+ discovery prototype, separate from the future app.
It needs no packages, API subscription, event organizer outreach, or user submissions.

## Run it

From the repository root, first run the entirely offline fixture and tests:

```sh
python3 seoul_events.py --input tests/fixtures/seoul_sample.json --as-of 2026-12-23
python3 -m unittest discover -s tests -v
```

The fixture is **synthetic test data**, not real events. Expected: 6 input rows,
3 accepted, 1 expired, 1 duplicate, 1 invalid.

Try the documented five-row public sample:

```sh
python3 seoul_events.py --sample
```

The sample is a small slice of the provider's dataset, not all current events.
The tool reports an error rather than returning an empty list if the API fails.
Save real JSON locally for repeatable development; don't commit credentials or
raw API dumps.

```sh
mkdir -p output
python3 seoul_events.py --sample > output/events.json
```

## Source and coverage

- Dataset: [서울시 문화행사 정보 (OA-15486)](https://data.seoul.go.kr/dataList/OA-15486/S/1/datasetView.do).
- Provider: Seoul Metropolitan Government / Seoul Culture Portal.
- Listed update frequency: daily. Reuse: Korea Open Government License Type 1
  (attribution required). Event facts and original links only; no posters or copied descriptions.
- Public test endpoint: documented `culturalEventInfo` JSON API, sample key, rows 1–5.
- On 23 December 2026 the public HTTP sample returned INFO-000 and five rows.
  HTTPS on port 8088 returned 503. This prototype sends **only the public sample key**,
  never a private production key over HTTP. Validate a secure full-feed transport
  before enabling authenticated downloads or refresh scheduling.
- The source principally covers cultural events. Commercial store pop-ups and
  real-time availability are **not verified**. Do not market this as comprehensive.

## Import rules

Read structured title, category, district, venue, start/end dates, free/paid flag,
original fee text, Culture Portal link and organizer link. Preserve the source
and attribution on each record. Missing fees remain unknown; ticket ranges are
not treated as one numeric price. Dates use Seoul local time and the end date is
inclusive. Reject malformed dates, absent titles/venues and unusable links;
skip expired records. Deduplicate by a stable Culture Portal listing ID where
available, or normalized title/district/venue/dates; first valid row wins.
The sample and saved-input modes are labeled separately; only a live request
gets a fetched timestamp.

## Next steps

1. Confirm a secure production endpoint and API key/rate limits (no key in Git).
2. Add correctly paginated full-feed retrieval with incremental refresh and
   persistence; validate coordinates before using them for distance (the sample
   contains repeated values across different venues).
3. Test a second permitted source specifically for private/commercial pop-ups.
   Keep source coverage and timestamps visible. Add mapping, database and AI
   itinerary generation only after the discovery data is useful.
