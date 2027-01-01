#!/usr/bin/env python3
"""Generate review-only entity candidates from labels and curated aliases."""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(value: str) -> str:
    """Unicode compatibility normalization; preserve letters across scripts."""
    value = unicodedata.normalize("NFKC", value).casefold()
    value = "".join(ch for ch in value if not unicodedata.category(ch).startswith("P"))
    return " ".join(value.split())


def load_json(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def build_index(nodes, aliases):
    index = defaultdict(list)
    for node in nodes:
        label = node.get("label", "")
        if label.strip():
            index[normalize(label)].append({
                "entity_id": node["id"], "matched_text": label,
                "match_source": "node_label", "alias_type": "canonical_label",
                "language": None, "script": None, "validity": {},
                "region": node.get("region"), "entity_type": node.get("type")
            })
    for alias in aliases:
        if alias.get("status") == "deprecated":
            continue
        text = alias.get("text", "")
        if text.strip():
            entity = next((n for n in nodes if n["id"] == alias["entity_id"]), None)
            index[normalize(text)].append({
                "entity_id": alias["entity_id"], "matched_text": text,
                "match_source": "alias_registry", "alias_type": alias["alias_type"],
                "language": alias.get("language"), "script": alias.get("script"),
                "validity": alias.get("validity", {}), "region": alias.get("region") or (entity or {}).get("region"),
                "entity_type": (entity or {}).get("type"), "alias_status": alias.get("status")
            })
    return index


def match(query: str, index):
    key = normalize(query)
    if not key:
        return {"query": query, "normalized_query": key, "status": "no_candidate", "candidates": []}
    rows = index.get(key, [])
    by_entity = defaultdict(list)
    for row in rows:
        by_entity[row["entity_id"]].append(row)
    candidates = []
    for entity_id, evidence in sorted(by_entity.items()):
        candidates.append({"entity_id": entity_id, "match_kind": "exact_normalized",
                           "matched_forms": evidence, "review_status": "review_required"})
    status = "no_candidate" if not candidates else ("collision" if len(candidates) > 1 else "review_required")
    return {"query": query, "normalized_query": key, "status": status,
            "automatic_identity_assignment": False, "candidates": candidates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="Name or historical form to look up")
    parser.add_argument("--nodes", type=Path, default=ROOT / "data/nodes.json")
    parser.add_argument("--aliases", type=Path, default=ROOT / "data/entity_aliases.json")
    args = parser.parse_args()
    nodes, aliases = load_json(args.nodes), load_json(args.aliases)
    known = {node["id"] for node in nodes}
    for alias in aliases:
        if alias.get("entity_id") not in known:
            raise ValueError(f"Alias {alias.get('id')} references unknown entity {alias.get('entity_id')}")
    index = build_index(nodes, aliases)
    print(json.dumps([match(query, index) for query in args.query], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
