import unittest

from scripts.match_entity_aliases import build_index, match, normalize


class AliasMatcherTests(unittest.TestCase):
    def setUp(self):
        self.nodes = [
            {"id": "place:xi-an", "type": "place", "label": "Xi’an", "region": "East Asia"},
            {"id": "person:alexander", "type": "person", "label": "Alexander"},
            {"id": "person:alexander-other", "type": "person", "label": "Alexander"},
        ]
        self.aliases = [{
            "id": "alias:chang-an", "entity_id": "place:xi-an",
            "text": "Chang’an", "alias_type": "historical_name",
            "status": "reviewed", "language": "zh", "script": "Hant",
            "validity": {"start": "0200", "end": "0900"},
        }]
        self.index = build_index(self.nodes, self.aliases)

    def test_unicode_punctuation_normalization(self):
        self.assertEqual(normalize("Xi’an"), normalize("XI-AN"))

    def test_historical_alias_is_candidate_only(self):
        result = match("Chang’an", self.index)
        self.assertEqual(result["status"], "review_required")
        self.assertFalse(result["automatic_identity_assignment"])
        self.assertEqual(result["candidates"][0]["entity_id"], "place:xi-an")

    def test_homonym_collision_is_not_resolved(self):
        result = match("Alexander", self.index)
        self.assertEqual(result["status"], "collision")
        self.assertEqual(len(result["candidates"]), 2)

    def test_unknown_name_has_no_candidate(self):
        self.assertEqual(match("Atlantis", self.index)["status"], "no_candidate")

    def test_empty_input_has_no_candidate(self):
        self.assertEqual(match("   ", self.index)["status"], "no_candidate")

    def test_no_fuzzy_or_transliteration_guess(self):
        self.assertEqual(match("Changan", self.index)["status"], "no_candidate")


if __name__ == "__main__":
    unittest.main()
