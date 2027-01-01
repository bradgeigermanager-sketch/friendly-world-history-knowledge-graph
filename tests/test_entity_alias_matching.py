import unittest

from scripts.validate_graph import alias_reference_errors\nfrom scripts.match_entity_aliases import (
    build_index, interval_assessment, match, normalize, year_value,
)


class AliasMatcherTests(unittest.TestCase):
    def setUp(self):
        self.nodes = [
            {"id": "place:xi-an", "type": "place", "label": "Xi’an",
             "region": "East Asia", "temporal": {"start": "-0200", "end": "0900"}},
            {"id": "person:alexander", "type": "person", "label": "Alexander",
             "temporal": {"start": "-0356", "end": "-0323"}},
            {"id": "person:alexander-other", "type": "person", "label": "Alexander",
             "temporal": {"start": "1800", "end": "1870"}},
            {"id": "place:springfield-east", "type": "place", "label": "Springfield",
             "region": "East Asia", "temporal": {"precision": "unknown"}},
            {"id": "place:springfield-west", "type": "place", "label": "Springfield",
             "region": "North America", "temporal": {"precision": "unknown"}},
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

    def test_temporal_context_distinguishes_candidates_without_selecting(self):
        result = match("Alexander", self.index, year=-330)
        assessments = {c["entity_id"]: c["context_assessment"]["entity_period"]
                       for c in result["candidates"]}
        self.assertEqual(assessments["person:alexander"], "within_interval")
        self.assertEqual(assessments["person:alexander-other"], "outside_interval")
        result = match("Alexander", self.index, year=-330)
        self.assertEqual(result["status"], "collision")
        self.assertTrue(all(c["review_status"] == "review_required" for c in result["candidates"]))

    def test_geographic_context_flags_reused_place_name(self):
        result = match("Springfield", self.index, region="North America")
        assessments = {c["entity_id"]: c["context_assessment"]["region"]
                       for c in result["candidates"]}
        self.assertEqual(assessments["place:springfield-west"], "match")
        self.assertEqual(assessments["place:springfield-east"], "different_label")
        self.assertEqual(result["status"], "collision")

    def test_type_mismatch_is_visible_not_a_filter(self):
        result = match("Alexander", self.index, entity_type="place")
        self.assertEqual(len(result["candidates"]), 2)
        self.assertTrue(all(c["context_assessment"]["entity_type"] == "mismatch"
                            for c in result["candidates"]))

    def test_unknown_temporal_bounds_stay_unknown(self):
        self.assertEqual(interval_assessment({"precision": "unknown"}, 1200), "unknown")

    def test_bce_year_formats(self):
        self.assertEqual(year_value("-0323"), -323)
        self.assertEqual(year_value("1200"), 1200)
        self.assertIsNone(year_value("c. 1200"))

    def test_unknown_name_has_no_candidate(self):
        self.assertEqual(match("Atlantis", self.index)["status"], "no_candidate")

    def test_empty_input_has_no_candidate(self):
        self.assertEqual(match("   ", self.index)["status"], "no_candidate")

    def test_alias_references_require_real_entity_and_source(self):
        aliases = [{"id": "alias:bad", "entity_id": "place:missing",
                    "source_ids": ["source:missing"]}]
        errors = alias_reference_errors(aliases, {"place:xi-an"}, {"source:known"})
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("unresolved entity" in error for error in errors))
        self.assertTrue(any("unresolved source" in error for error in errors))

    def test_no_fuzzy_or_transliteration_guess(self):
        self.assertEqual(match("Chángān", self.index)["status"], "no_candidate")


if __name__ == "__main__":
    unittest.main()
