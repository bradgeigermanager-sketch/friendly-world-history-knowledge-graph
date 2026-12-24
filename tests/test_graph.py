import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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
        data = {name: json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8"))
                for name in ("nodes", "edges", "claims", "sources")}
        claim_ids = {item["id"] for item in data["claims"]}
        source_ids = {item["id"] for item in data["sources"]}
        for kind in ("nodes", "edges", "claims"):
            for record in data[kind]:
                for identifier in record.get("claim_ids", []):
                    self.assertIn(identifier, claim_ids)
                for identifier in record.get("source_ids", []):
                    self.assertIn(identifier, source_ids)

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
        data = {name: json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8"))
                for name in ("nodes", "edges", "claims", "sources")}
        source_ids = {item["id"] for item in data["sources"]}
        case_ids = {
            "place:kilwa-kisiwani", "group:swahili-coastal-communities",
            "place:timbuktu", "place:san-bartolo",
            "event:san-bartolo-7-deer-inscription",
        }
        nodes = {item["id"]: item for item in data["nodes"]}
        for identifier in case_ids:
            self.assertIn(identifier, nodes)
            self.assertEqual(nodes[identifier]["status"], "proposed")
            self.assertTrue(nodes[identifier].get("source_ids"))
            self.assertTrue(set(nodes[identifier]["source_ids"]).issubset(source_ids))
        for claim in data["claims"]:
            if claim["id"].startswith(("claim:kilwa-", "claim:swahili-", "claim:timbuktu-", "claim:maya-")):
                self.assertEqual(claim["status"], "proposed")
                self.assertTrue(claim["source_ids"])
                self.assertTrue(set(claim["source_ids"]).issubset(source_ids))

    def test_full_validator_passes(self):
        result = subprocess.run([sys.executable, "scripts/validate_graph.py"], cwd=ROOT,
                                 text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

if __name__ == "__main__":
    unittest.main()
