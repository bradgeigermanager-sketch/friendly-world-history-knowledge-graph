import unittest
from unittest.mock import patch

from scripts.connectors.smithsonian_api import (
    SmithsonianApiError, build_search_url, extract_records, normalize_record, search,
)


class SmithsonianApiTests(unittest.TestCase):
    def test_builds_search_url(self):
        url = build_search_url("Maya ceramics", start=20, rows=10, row_group="objects")
        self.assertIn("q=Maya+ceramics", url)
        self.assertIn("start=20", url)
        self.assertIn("row_group=objects", url)

    def test_rejects_invalid_parameters_and_missing_key(self):
        with self.assertRaises(ValueError):
            build_search_url("history", rows=100)
        with self.assertRaises(ValueError):
            search("history", "")
        with self.assertRaises(ValueError):
            build_search_url("history", sort="bad-sort")

    def test_extracts_rows_and_normalizes_record(self):
        raw = {
            "id": "edanmdm:nmah_123",
            "title": "A historical object",
            "content": {
                "descriptiveNonRepeating": {
                    "guid": "https://n2t.net/ark:/65665/abc123",
                    "unit_code": "NMAH",
                    "data_source": "National Museum of American History",
                },
                "freetext": {"title": [{"content": "A historical object"}],
                             "date": [{"content": "1901"}]},
                "online_media": {"media": [{"usage": "CC0"}]},
            },
        }
        rows = extract_records({"response": {"rows": [raw]}})
        result = normalize_record(rows[0], accessed="2027-01-01")
        self.assertEqual(result["source"]["url"], "https://n2t.net/ark:/65665/abc123")
        self.assertEqual(result["metadata"]["unit_code"], "NMAH")
        self.assertEqual(result["metadata"]["media_rights"], ["CC0"])
        self.assertEqual(result["raw_record"], raw)

    def test_requires_persistent_https_landing_url(self):
        self.assertIsNone(normalize_record({
            "id": "edanmdm:one", "title": "No stable link",
            "content": {"descriptiveNonRepeating": {}},
        }, accessed="2027-01-01"))

    def test_search_keeps_manual_review_gate(self):
        row = {
            "id": "edanmdm:one", "title": "Object",
            "content": {"descriptiveNonRepeating": {
                "guid": "https://n2t.net/ark:/65665/one"
            }},
        }
        with patch("scripts.connectors.smithsonian_api.time.sleep"):
            result = search("object", "test-key", pages=1, fetcher=lambda *_: {
                "response": {"rows": [row]}
            })
        self.assertEqual(result["candidate_count"], 1)
        self.assertFalse(result["request_policy"]["automatic_graph_import"])
        self.assertFalse(result["request_policy"]["media_downloaded"])


if __name__ == "__main__":
    unittest.main()
