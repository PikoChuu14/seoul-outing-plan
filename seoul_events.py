"""Small, standard-library-only importer for Seoul cultural event records."""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen
from zoneinfo import ZoneInfo

DATASET = "https://data.seoul.go.kr/dataList/OA-15486/S/1/datasetView.do"
# The city's documented public sample key is not a private credential.
SAMPLE_URL = "http://openapi.seoul.go.kr:8088/sample/json/culturalEventInfo/1/5/"
ATTRIBUTION = "Seoul Metropolitan Government / Seoul Culture Portal (KOGL Type 1)"
SEOUL = ZoneInfo("Asia/Seoul")


def clean(value):
    return " ".join(unicodedata.normalize("NFC", value).split()) if isinstance(value, str) else ""


def parse_date(value):
    # The API returns dates like 2027-02-14 00:00:00.0.
    text = clean(value)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?)?", text):
        raise ValueError("missing or invalid date")
    return date.fromisoformat(text[:10])


def valid_url(value):
    text = clean(value)
    try:
        parsed = urlsplit(text)
        if parsed.scheme in ("http", "https") and parsed.hostname and not parsed.username and not parsed.password and not any(c.isspace() for c in text):
            return text
    except ValueError:
        pass
    return None


def unpack(payload):
    """Fail closed on provider errors; an API error is not an empty event feed."""
    if not isinstance(payload, dict):
        raise ValueError("expected an API JSON object")
    envelope = payload.get("culturalEventInfo", payload)
    if not isinstance(envelope, dict):
        raise ValueError("invalid culturalEventInfo envelope")
    status = envelope.get("RESULT")
    if not isinstance(status, dict):
        raise ValueError("missing API result status")
    code = status.get("CODE")
    if code == "INFO-200":
        return []
    if code != "INFO-000":
        raise ValueError(f"Seoul API did not succeed: {code}")
    rows = envelope.get("row")
    if not isinstance(rows, list):
        raise ValueError("missing API row list")
    return rows


def event_key(title, district, venue, start, end):
    fields = [title.casefold(), district.casefold(), venue.casefold(),
              start.isoformat(), end.isoformat()]
    return hashlib.sha256(json.dumps(fields, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]


def normalize(row, as_of):
    if not isinstance(row, dict):
        raise ValueError("expected object row")
    title = clean(row.get("TITLE"))
    district = clean(row.get("GUNAME"))
    venue = clean(row.get("PLACE"))
    if not title or not venue:
        raise ValueError("missing title or venue")
    start, end = parse_date(row.get("STRTDATE")), parse_date(row.get("END_DATE"))
    if end < start:
        raise ValueError("end precedes start")
    # End date is inclusive, in Korea local time.
    if end < as_of:
        return None
    portal_link = valid_url(row.get("HMPG_ADDR"))
    organizer_link = valid_url(row.get("ORG_LINK"))
    source_url = portal_link or organizer_link
    if not source_url:
        raise ValueError("missing valid event URL")
    key = event_key(title, district, venue, start, end)
    # Culture Portal's cultcode identifies a specific listing, unlike a venue URL.
    source_id = None
    if portal_link:
        parsed = urlsplit(portal_link)
        if parsed.hostname == "culture.seoul.go.kr":
            code = parse_qs(parsed.query).get("cultcode", [""])[0]
            if re.fullmatch(r"\d+", code):
                source_id = "seoul-culture:" + code
    fee = {"무료": "free", "유료": "paid"}.get(clean(row.get("IS_FREE")), "unknown")
    return {
        "id": source_id or "seoul-culture:" + key,
        "title": title, "district": district or None, "venue": venue,
        "category": clean(row.get("CODENAME")) or None,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "fee_status": fee, "fee_text": clean(row.get("USE_FEE")) or None,
        "source_url": source_url, "organizer_url": organizer_link,
        "source_dataset": DATASET, "attribution": ATTRIBUTION,
    }


def import_events(payload, as_of):
    rows = unpack(payload)
    stats = {"input": len(rows), "accepted": 0, "expired": 0, "duplicate": 0, "invalid": 0}
    events, seen_ids, seen_keys = [], set(), set()
    for row in rows:
        try:
            event = normalize(row, as_of)
        except (ValueError, TypeError):
            stats["invalid"] += 1
            continue
        if event is None:
            stats["expired"] += 1
            continue
        key = (event["title"].casefold(), (event["district"] or "").casefold(),
               event["venue"].casefold(), event["start_date"], event["end_date"])
        if event["id"] in seen_ids or key in seen_keys:
            stats["duplicate"] += 1
            continue
        seen_ids.add(event["id"])
        seen_keys.add(key)
        events.append(event)
    events.sort(key=lambda e: (e["start_date"], e["title"], e["id"]))
    stats["accepted"] = len(events)
    return events, stats


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sample", action="store_true", help="fetch up to five public API rows; no private key")
    group.add_argument("--input", type=Path, help="read saved API-format JSON instead of using the network")
    parser.add_argument("--as-of", type=date.fromisoformat, help="KST date for expiry (default today in Seoul)")
    args = parser.parse_args(argv)
    as_of = args.as_of or datetime.now(SEOUL).date()
    try:
        fetched_at = None
        if args.sample:
            # Only the public sample endpoint is called over HTTP; never send a private API key.
            with urlopen(SAMPLE_URL, timeout=15) as response:
                body = response.read(5 * 1024 * 1024 + 1)
                if len(body) > 5 * 1024 * 1024:
                    raise ValueError("sample response exceeded 5 MiB")
                payload = json.loads(body)
            fetched_at = datetime.now(timezone.utc).isoformat()
            mode = "public_sample"
        else:
            payload = json.loads(args.input.read_text(encoding="utf-8"))
            mode = "saved_input"
        events, stats = import_events(payload, as_of)
    except (OSError, URLError, ValueError) as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"source_mode": mode, "fetched_at": fetched_at,
                      "as_of_kst": as_of.isoformat(), "dataset": DATASET,
                      "attribution": ATTRIBUTION, "stats": stats, "events": events},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
