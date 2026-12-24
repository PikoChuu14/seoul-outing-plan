import json
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path

from seoul_events import import_events, normalize, unpack, valid_url

FIXTURE = Path(__file__).parent / "fixtures" / "seoul_sample.json"
AS_OF = date(2026, 12, 23)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_filtering_and_sort(self):
        events, stats = import_events(self.payload, AS_OF)
        self.assertEqual(stats, {"input": 6, "accepted": 3, "expired": 1, "duplicate": 1, "invalid": 1})
        self.assertEqual([e["title"] for e in events], ["Example concert", "Example exhibition", "Example future event"])
        self.assertEqual([e["fee_status"] for e in events], ["paid", "free", "unknown"])
        self.assertEqual(events[1]["id"], "seoul-culture:1")
        self.assertEqual(events[1]["venue"], "Example Hall")
        self.assertEqual(events[2]["source_url"], "https://example.org/future")

    def test_end_date_is_inclusive(self):
        self.assertIsNotNone(normalize(self.payload["culturalEventInfo"]["row"][3], AS_OF))

    def test_missing_date_and_url(self):
        row = self.payload["culturalEventInfo"]["row"][0].copy()
        row["STRTDATE"] = "2026-02-30"
        with self.assertRaises(ValueError):
            normalize(row, AS_OF)
        row["STRTDATE"] = "2026-12-23"
        row["HMPG_ADDR"] = "no link"
        with self.assertRaises(ValueError):
            normalize(row, AS_OF)

    def test_duplicate_by_event_facts_without_same_source_id(self):
        row = self.payload["culturalEventInfo"]["row"][0].copy()
        second = {**row, "HMPG_ADDR": "https://culture.seoul.go.kr/example?cultcode=2"}
        _, stats = import_events({"culturalEventInfo": {"RESULT": {"CODE": "INFO-000"}, "row": [row, second]}}, AS_OF)
        self.assertEqual(stats["duplicate"], 1)

    def test_duplicate_ids_do_not_merge_distinct_events_at_same_venue(self):
        row = self.payload["culturalEventInfo"]["row"][3].copy()
        second = {**row, "TITLE": "Another concert"}
        _, stats = import_events({"RESULT": {"CODE": "INFO-000"}, "row": [row, second]}, AS_OF)
        self.assertEqual(stats["accepted"], 2)

    def test_url_validation(self):
        for url in ("javascript:alert(1)", "https://", "file:///etc/passwd", "https://u:p@example.org", "https://example.org/a b"):
            self.assertIsNone(valid_url(url))
        self.assertEqual(valid_url("https://example.org/event"), "https://example.org/event")

    def test_api_error_is_not_silently_empty(self):
        with self.assertRaises(ValueError):
            unpack({"RESULT": {"CODE": "INFO-100"}})
        self.assertEqual(unpack({"RESULT": {"CODE": "INFO-200"}}), [])
        with self.assertRaises(ValueError):
            unpack({"RESULT": {"CODE": "INFO-000"}})

    def test_cli_fixture(self):
        result = subprocess.run([sys.executable, "seoul_events.py", "--input", str(FIXTURE), "--as-of", AS_OF.isoformat()],
                                check=True, capture_output=True, text=True)
        output = json.loads(result.stdout)
        self.assertEqual(output["source_mode"], "saved_input")
        self.assertIsNone(output["fetched_at"])
        self.assertEqual(output["stats"]["accepted"], 3)


if __name__ == "__main__":
    unittest.main()
