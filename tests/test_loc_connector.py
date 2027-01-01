import unittest
from unittest.mock import patch

from scripts.connectors.loc_api import (
    LocApiError, build_search_url, fetch_item, normalize_record, search,
)


class LocApiTests(unittest.TestCase):
    def test_builds_encoded_search_url(self):
        url = build_search_url("Silk Roads", facets=["language:Arabic"], page=2, page_size=10)
        self.assertTrue(url.startswith("https://www.loc.gov/search/?"))
        self.assertIn("q=Silk+Roads", url)
        self.assertIn("fa=language%3AArabic", url)
        self.assertIn("sp=2", url)
        self.assertIn("fo=json", url)

    def test_format_endpoint(self):
        url = build_search_url("Maya", item_format="maps")
        self.assertIn("https://www.loc.gov/maps/?", url)

    def test_rejects_unsafe_request_limits(self):
        with self.assertRaises(ValueError):
            build_search_url("history", page_size=100)
        with self.assertRaises(ValueError):
            build_search_url("history", page=101)
        with self.assertRaises(ValueError):
            search("history", delay=0, fetcher=lambda _: {})

    def test_normalizes_record_and_preserves_raw(self):
        raw = {
            "id": "https://www.loc.gov/item/123456/",
            "title": "A historical map",
            "date": "1901",
            "subject": ["Cartography", "History"],
            "contributor": ["Library of Congress"],
        }
        result = normalize_record(raw, accessed="2027-01-01")
        self.assertEqual(result["source"]["title"], "A historical map")
        self.assertEqual(result["source"]["provider_id"], "provider:library-of-congress")
        self.assertEqual(result["metadata"]["date"], "1901")
        self.assertEqual(result["raw_record"], raw)
        self.assertTrue(result["source"]["id"].startswith("source:loc-"))

    def test_fetches_single_item_metadata_without_media_download(self):
        requested = []
        def fake_fetch(url):
            requested.append(url)
            return {"item": {
                "title": "Historical document",
                "date": "1910",
                "contributor": ["Creator"],
            }}
        result = fetch_item("https://www.loc.gov/item/12345/", fetcher=fake_fetch)
        self.assertEqual(requested, ["https://www.loc.gov/item/12345/?fo=json"])
        self.assertEqual(result["candidate_count"], 1)
        self.assertFalse(result["request_policy"]["media_downloaded"])
        self.assertEqual(result["candidates"][0]["source"]["title"], "Historical document")

    def test_rejects_non_loc_item_urls(self):
        with self.assertRaises(ValueError):
            fetch_item("https://example.com/item/123/")
        with self.assertRaises(ValueError):
            fetch_item("https://www.loc.gov/search/?q=history")

    def test_skips_records_without_canonical_url(self):
        self.assertIsNone(normalize_record({"title": "No stable URL"}, accessed="2027-01-01"))

    def test_search_deduplicates_pages_and_keeps_review_gate(self):
        calls = []
        payloads = [
            {"results": [
                {"id": "https://www.loc.gov/item/1/", "title": "One"},
                {"id": "https://www.loc.gov/item/2/", "title": "Two"},
            ], "pagination": {"total": 3, "total_pages": 2}},
            {"results": [
                {"id": "https://www.loc.gov/item/2/", "title": "Two"},
                {"id": "https://www.loc.gov/item/3/", "title": "Three"},
            ], "pagination": {"total": 3, "total_pages": 2}},
        ]
        def fake_fetch(url):
            calls.append(url)
            return payloads[len(calls) - 1]
        with patch("scripts.connectors.loc_api.time.sleep"):
            result = search("history", pages=2, delay=3, fetcher=fake_fetch)
        self.assertEqual(result["candidate_count"], 3)
        self.assertEqual(len(calls), 2)
        self.assertTrue(result["request_policy"]["human_review_required"])
        self.assertFalse(result["request_policy"]["automatic_graph_import"])


if __name__ == "__main__":
    unittest.main()
