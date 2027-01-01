import unittest

from scripts.match_source_claims import match_candidates


class SourceClaimMatchingTests(unittest.TestCase):
    def test_returns_explainable_unreviewed_suggestions(self):
        envelope = {"candidates": [{
            "source": {"id": "source:candidate", "title": "Silk Roads trade routes"},
            "metadata": {"description": "Eurasian exchange networks and commerce"},
        }]}
        claims = [
            {"id": "claim:silk-roads", "statement": "The Silk Roads were networks of trade and exchange across Eurasia."},
            {"id": "claim:cuneiform", "statement": "Early cuneiform was used for administrative record-keeping in Mesopotamia."},
        ]
        result = match_candidates(envelope, claims, minimum_score=0.1)
        matches = result["candidate_matches"][0]["claim_match_candidates"]
        self.assertEqual(matches[0]["claim_id"], "claim:silk-roads")
        self.assertIn("trade", matches[0]["matched_terms"])
        self.assertEqual(matches[0]["review_status"], "unreviewed_candidate")
        self.assertFalse(result["candidate_matches"][0]["automatic_evidence_assignment"])

    def test_low_overlap_does_not_create_matches(self):
        result = match_candidates(
            {"candidates": [{"source": {"title": "Unrelated astronomy item"}}]},
            [{"id": "claim:kilwa", "statement": "Kilwa was a Swahili trading city."}],
            minimum_score=0.5,
        )
        self.assertEqual(result["candidate_matches"][0]["claim_match_candidates"], [])

    def test_validates_parameters(self):
        with self.assertRaises(ValueError):
            match_candidates({}, [], minimum_score=2)
        with self.assertRaises(ValueError):
            match_candidates({}, [], max_matches=0)


if __name__ == "__main__":
    unittest.main()
