import unittest
from unittest.mock import patch

from scripts.connectors.nara_api import (
    NaraApiError, build_search_url, extract_records, normalize_record, search,
)


class NaraApiTests(unittest.TestCase):
    def test_builds_search_url(self):
        url = build_search_url('"Harriet Tubman"', available_online=True,
                                material_type="Photographs", page=2, limit=15)
        self.assertIn("q=%22Harriet+Tubman%22", url)
        self.assertIn("availableOnline=true", url)
        self.assertIn("typeOfMaterials=Photographs", url)
        self.assertIn("page=2", url)

    def test_rejects_invalid_limits_and_missing_key(self):
        with self.assertRaises(ValueError):
            build_search_url("history", limit=100)
        with self.assertRaises(ValueError):
            search("history", "", fetcher=lambda *_: {})

    def test_extracts_elasticsearch_hits(self):
        records = extract_records({"body": {"hits": {"hits": [
            {"_source": {"naId": 123, "title": "Record"}}
        ]}}})
        self.assertEqual(records, [{"naId": 123, "title": "Record"}])

    def test_normalizes_record_and_keeps_archival_identifier(self):
        raw = {"naId": 12345, "title": "A historical record",
               "recordGroup": "RG 75", "scopeAndContentNote": "Description"}
        result = normalize_record(raw, accessed="2027-01-01")
        self.assertEqual(result["source"]["url"], "https://catalog.archives.gov/id/12345")
        self.assertEqual(result["metadata"]["record_group"], "RG 75")
        self.assertEqual(result["raw_record"], raw)

    def test_search_returns_review_only_candidates(self):
        payload = {"body": {"hits": {"hits": [
            {"_source": {"naId": 1, "title": "One"}},
            {"_source": {"naId": 1, "title": "One"}},
        ]}}}
        with patch("scripts.connectors.nara_api.time.sleep"):
            result = search("history", "test-key", pages=1,
                            fetcher=lambda *_: payload)
        self.assertEqual(result["candidate_count"], 1)
        self.assertTrue(result["request_policy"]["human_review_required"])
        self.assertFalse(result["request_policy"]["automatic_graph_import"])


if __name__ == "__main__":
    unittest.main()
