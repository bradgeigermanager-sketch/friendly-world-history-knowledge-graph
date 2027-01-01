#!/usr/bin/env python3
"""Generate review-only entity candidates with temporal/geographic context."""
from __future__ import annotations

import argparse
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(value: str) -> str:
    """Unicode compatibility normalization; preserve letters across scripts."""
    value = unicodedata.normalize("NFKC", value).casefold()
    value = "".join(ch for ch in value if not unicodedata.category(ch).startswith("P"))
    return " ".join(value.split())


def year_value(value):
    """Parse signed astronomical year notation; return None when not a year."""
    if value is None:
        return None
    text = str(value).strip()
    if len(text) >= 5 and text[0] in "+-" and text[1:].isdigit():
        return int(text)
    if text.isdigit() and len(text) <= 4:
        return int(text)
    return None


def interval_assessment(interval, year):
    if year is None:
        return "not_requested"
    if not interval:
        return "unknown"
    start, end = year_value(interval.get("start")), year_value(interval.get("end"))
    if start is None and end is None:
        return "unknown"
    if start is not None and year < start:
        return "outside_interval"
    if end is not None and year > end:
        return "outside_interval"
    return "within_interval"


def region_assessment(candidate_region, requested_region):
    if not requested_region:
        return "not_requested"
    if not candidate_region:
        return "unknown"
    return "match" if normalize(candidate_region) == normalize(requested_region) else "different_label"


def build_index(nodes, aliases):
    index = defaultdict(list)
    node_by_id = {node["id"]: node for node in nodes}
    for node in nodes:
        label = node.get("label", "")
        if label.strip():
            index[normalize(label)].append({
                "entity_id": node["id"], "matched_text": label,
                "match_source": "node_label", "alias_type": "canonical_label",
                "language": None, "script": None, "validity": {},
                "entity_period": node.get("temporal", {}),
                "region": node.get("region"), "entity_type": node.get("type")
            })
    for alias in aliases:
        if alias.get("status") == "deprecated":
            continue
        text = alias.get("text", "")
        if text.strip():
            entity = node_by_id.get(alias["entity_id"])
            index[normalize(text)].append({
                "entity_id": alias["entity_id"], "matched_text": text,
                "match_source": "alias_registry", "alias_type": alias["alias_type"],
                "language": alias.get("language"), "script": alias.get("script"),
                "validity": alias.get("validity", {}),
                "entity_period": (entity or {}).get("temporal", {}),
                "region": alias.get("region") or (entity or {}).get("region"),
                "entity_type": (entity or {}).get("type"),
                "alias_status": alias.get("status")
            })
    return index


def match(query: str, index, year=None, region=None, entity_type=None):
    key = normalize(query)
    if not key:
        return {"query": query, "normalized_query": key, "status": "no_candidate",
                "automatic_identity_assignment": False, "candidates": []}
    rows = index.get(key, [])
    by_entity = defaultdict(list)
    for row in rows:
        by_entity[row["entity_id"]].append(row)
    candidates = []
    for entity_id, evidence in sorted(by_entity.items()):
        entity_type_value = evidence[0].get("entity_type")
        entity_temporal = evidence[0].get("entity_period", {})
        alias_assessments = []
        for form in evidence:
            alias_assessments.append({
                "matched_text": form["matched_text"],
                "alias_type": form["alias_type"],
                "match_source": form["match_source"],
                "language": form.get("language"),
                "script": form.get("script"),
                "alias_validity": interval_assessment(form.get("validity"), year)
                    if form.get("validity") else ("not_applicable" if year is not None else "not_requested")
            })
        candidates.append({
            "entity_id": entity_id,
            "entity_type": entity_type_value,
            "match_kind": "exact_normalized",
            "matched_forms": alias_assessments,
            "context_assessment": {
                "year": year,
                "entity_period": interval_assessment(entity_temporal, year),
                "region": region_assessment(evidence[0].get("region"), region),
                "entity_type": (
                    "not_requested" if not entity_type else
                    "match" if entity_type_value == entity_type else "mismatch"
                )
            },
            "review_status": "review_required"
        })
    status = "no_candidate" if not candidates else ("collision" if len(candidates) > 1 else "review_required")
    return {"query": query, "normalized_query": key, "status": status,
            "context_is_not_identity_proof": True,
            "automatic_identity_assignment": False, "candidates": candidates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="Name or historical form to look up")
    parser.add_argument("--nodes", type=Path, default=ROOT / "data/nodes.json")
    parser.add_argument("--aliases", type=Path, default=ROOT / "data/entity_aliases.json")
    parser.add_argument("--year", type=int, help="Historical year; use negative years for BCE")
    parser.add_argument("--region", help="Region label to compare (not a geographic boundary)")
    parser.add_argument("--entity-type", help="Expected graph entity type")
    args = parser.parse_args()
    nodes, aliases = load_json(args.nodes), load_json(args.aliases)
    known = {node["id"] for node in nodes}
    for alias in aliases:
        if alias.get("entity_id") not in known:
            raise ValueError(f"Alias {alias.get('id')} references unknown entity {alias.get('entity_id')}")
    index = build_index(nodes, aliases)
    print(json.dumps([
        match(query, index, args.year, args.region, args.entity_type)
        for query in args.query
    ], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
