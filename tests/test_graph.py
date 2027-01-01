import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_graph import transformation_edge_errors, transformation_case_reference_errors, continuity_assessment_reference_errors

class GraphValidationTests(unittest.TestCase):
    def test_data_files_parse_as_lists(self):
        for name in ("nodes", "edges", "claims", "sources"):
            with self.subTest(name=name):
                records = json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))
                self.assertIsInstance(records, list)

    def test_edge_endpoints_exist(self):
        nodes = json.loads((ROOT / "data/nodes.json").read_text(encoding="utf-8"))
        edges = json.loads((ROOT / "data/edges.json").read_text(encoding="utf-8"))
        identifiers = {item["id"] for item in nodes}
        for edge in edges:
            self.assertIn(edge["from"], identifiers)
            self.assertIn(edge["to"], identifiers)

    def test_claim_and_source_references_exist(self):
        data = {name: json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8")) for name in ("nodes", "edges", "claims", "sources")}
        claim_ids, source_ids = {item["id"] for item in data["claims"]}, {item["id"] for item in data["sources"]}
        for kind in ("nodes", "edges", "claims"):
            for record in data[kind]:
                for identifier in record.get("claim_ids", []): self.assertIn(identifier, claim_ids)
                for identifier in record.get("source_ids", []): self.assertIn(identifier, source_ids)

    def test_research_gap_register_is_structured(self):
        gaps = json.loads((ROOT / "data/research_gaps.json").read_text(encoding="utf-8"))
        self.assertIsInstance(gaps, list)
        self.assertGreater(len(gaps), 0)
        identifiers = [item["id"] for item in gaps]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        for item in gaps:
            self.assertIn(item["status"], {"open", "researching", "ready_for_review", "addressed"})
            self.assertTrue(item["scope"])

    def test_initial_case_studies_are_proposed_and_sourced(self):
        data = {name: json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8")) for name in ("nodes", "edges", "claims", "sources")}
        source_ids = {item["id"] for item in data["sources"]}
        case_ids = {"place:kilwa-kisiwani","group:swahili-coastal-communities","place:timbuktu","place:san-bartolo","event:san-bartolo-7-deer-inscription"}
        nodes = {item["id"]: item for item in data["nodes"]}
        for identifier in case_ids:
            self.assertIn(identifier, nodes)
            self.assertEqual(nodes[identifier]["status"], "proposed")
            self.assertTrue(nodes[identifier].get("source_ids"))
            self.assertTrue(set(nodes[identifier]["source_ids"]).issubset(source_ids))
        for claim in data["claims"]:
            if claim["id"].startswith(("claim:kilwa-","claim:swahili-","claim:timbuktu-","claim:maya-")):
                self.assertEqual(claim["status"], "proposed")
                self.assertTrue(claim["source_ids"])
                self.assertTrue(set(claim["source_ids"]).issubset(source_ids))

    def test_transformation_requires_sources_and_explicit_continuity(self):
        edge = {"id":"edge:test","type":"SUCCEEDED_BY","source_ids":["source:test"],"continuity":{"assessment":"not_asserted","dimensions":[],"note":"Sequence only; no continuity asserted."}}
        self.assertEqual(transformation_edge_errors([edge], {"source:test"}), [])
        self.assertTrue(transformation_edge_errors([edge], set()))
        self.assertTrue(transformation_edge_errors([{"id":"edge:missing","type":"SPLIT_INTO"}], set()))

    def test_renaming_cannot_claim_no_continuity(self):
        edge = {"id":"edge:rename","type":"RENAMED_TO","source_ids":["source:test"],"continuity":{"assessment":"not_asserted","dimensions":[],"note":"No continuity."}}
        errors = transformation_edge_errors([edge], {"source:test"})
        self.assertTrue(any("requires asserted, partial, or disputed continuity" in error for error in errors))

    def test_transformation_unknown_sources_are_flagged(self):
        edge = {"id":"edge:bad-source","type":"CONTINUED_AS","source_ids":["source:missing"],"continuity":{"assessment":"asserted","dimensions":["institutional"],"note":"Claimed continuation."}}
        errors = transformation_edge_errors([edge], set())
        self.assertTrue(any("unresolved source" in error for error in errors))

    def test_transformation_case_registry_is_empty_until_researched(self):
        cases = json.loads((ROOT / "data/transformation_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(cases, [])

    def test_transformation_case_references_and_review_gate(self):
        valid = {
            "id": "case:transformation:example", "status": "researching",
            "entity_ids": ["node:a", "node:b"], "edge_ids": [],
            "claim_ids": [], "source_ids": []
        }
        self.assertEqual(transformation_case_reference_errors(
            [valid], {"node:a", "node:b"}, {"edge:a"}, {"claim:a"}, {"source:a"}), [])
        valid["status"] = "reviewed"
        errors = transformation_case_reference_errors(
            [valid], {"node:a", "node:b"}, {"edge:a"}, {"claim:a"}, {"source:a"})
        self.assertTrue(any("reviewed case requires at least one edge_ids" in e for e in errors))
        valid["status"] = "researching"
        valid["edge_ids"] = ["edge:missing"]
        errors = transformation_case_reference_errors(
            [valid], {"node:a", "node:b"}, {"edge:a"}, {"claim:a"}, {"source:a"})
        self.assertTrue(any("unresolved edge_ids reference" in e for e in errors))


    def test_continuity_assessment_registry_is_empty_until_researched(self):
        assessments = json.loads((ROOT / "data/continuity_assessments.json").read_text(encoding="utf-8"))
        self.assertEqual(assessments, [])

    def test_continuity_dimensions_are_assessed_independently(self):
        assessments = [
            {"id":"continuity:legal","edge_id":"edge:transition","dimension":"legal",
             "assessment":"asserted","claim_ids":["claim:legal"],"source_ids":["source:law"],
             "explanation":"Bounded legal succession claim.","status":"reviewed","version":1},
            {"id":"continuity:territorial","edge_id":"edge:transition","dimension":"territorial",
             "assessment":"not_asserted","claim_ids":[],"source_ids":[],
             "explanation":"No territorial continuity claim is made.","status":"researching","version":1}
        ]
        self.assertEqual(continuity_assessment_reference_errors(
            assessments, {"edge:transition"}, {"claim:legal"}, {"source:law"}), [])

    def test_reviewed_continuity_assessment_requires_claim_and_source(self):
        assessment = {"id":"continuity:review-gate","edge_id":"edge:a","dimension":"institutional",
                      "assessment":"unknown","claim_ids":[],"source_ids":[],
                      "explanation":"Insufficient evidence.","status":"reviewed","version":1}
        errors = continuity_assessment_reference_errors([assessment], {"edge:a"}, set(), set())
        self.assertTrue(any("requires at least one claim" in error for error in errors))
        self.assertTrue(any("requires at least one source" in error for error in errors))

    def test_continuity_assessment_references_and_duplicate_scopes_are_checked(self):
        item = {"id":"continuity:one","edge_id":"edge:missing","dimension":"legal",
                "assessment":"asserted","claim_ids":["claim:missing"],"source_ids":["source:missing"],
                "explanation":"Example.","status":"proposed","version":1}
        duplicate = dict(item, id="continuity:two")
        errors = continuity_assessment_reference_errors(
            [item, duplicate], set(), set(), set())
        self.assertTrue(any("unresolved edge" in error for error in errors))
        self.assertTrue(any("unresolved claim" in error for error in errors))
        self.assertTrue(any("unresolved source" in error for error in errors))
        self.assertTrue(any("duplicate edge/dimension/temporal_scope" in error for error in errors))

    def test_full_validator_passes(self):
        result = subprocess.run([sys.executable, "scripts/validate_graph.py"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

if __name__ == "__main__":
    unittest.main()
