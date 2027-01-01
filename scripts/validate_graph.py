import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DATA, SCHEMAS = ROOT / "data", ROOT / "schemas"
ERRORS = []
TRANSFORMATION_TYPES = {"RENAMED_TO", "SUCCEEDED_BY", "SPLIT_INTO", "MERGED_INTO", "INCORPORATED_INTO", "REORGANIZED_AS", "CONTINUED_AS", "REPLACED_BY", "JURISDICTION_TRANSFERRED_TO", "RELOCATED_TO"}

def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        ERRORS.append(f"{path.relative_to(ROOT)}: {exc}")
        return []

def unique_ids(records, kind):
    found = set()
    for record in records:
        identifier = record.get("id")
        if not identifier:
            ERRORS.append(f"{kind}: record is missing an id")
        elif identifier in found:
            ERRORS.append(f"{kind}: duplicate id {identifier}")
        found.add(identifier)
    return found

def validate_schema(records, schema_name, label):
    schema = load(SCHEMAS / schema_name)
    if not schema:
        return
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    for index, record in enumerate(records):
        for error in validator.iter_errors(record):
            location = ".".join(str(part) for part in error.absolute_path)
            suffix = f" at {location}" if location else ""
            ERRORS.append(f"{label}[{index}]{suffix}: {error.message}")

def alias_reference_errors(aliases, node_ids, source_ids):
    errors = []
    for alias in aliases:
        identifier, entity_id = alias.get("id"), alias.get("entity_id")
        if entity_id not in node_ids:
            errors.append(f"{identifier}: unresolved entity {entity_id}")
        for source_id in alias.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{identifier}: unresolved source {source_id}")
    return errors

def transformation_edge_errors(edges, source_ids):
    """Require source provenance and explicit continuity semantics for transformation edges."""
    errors = []
    for edge in edges:
        if edge.get("type") not in TRANSFORMATION_TYPES:
            continue
        identifier = edge.get("id", "<missing id>")
        if not edge.get("source_ids"):
            errors.append(f"{identifier}: transformation edge requires at least one source")
        continuity = edge.get("continuity")
        if not isinstance(continuity, dict):
            errors.append(f"{identifier}: transformation edge requires a continuity assessment")
            continue
        assessment = continuity.get("assessment")
        if edge.get("type") in {"RENAMED_TO", "CONTINUED_AS"} and assessment not in {"asserted", "partial", "disputed"}:
            errors.append(f"{identifier}: {edge.get('type')} requires asserted, partial, or disputed continuity")
        for source_id in edge.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{identifier}: unresolved source {source_id}")
    return errors

def transformation_case_reference_errors(cases, node_ids, edge_ids, claim_ids, source_ids):
    """Validate all linked records in case-study wrappers without asserting their history."""
    errors = []
    for case in cases:
        identifier = case.get("id", "<missing id>")
        for field, known in (("entity_ids", node_ids), ("edge_ids", edge_ids),
                             ("claim_ids", claim_ids), ("source_ids", source_ids)):
            for reference in case.get(field, []):
                if reference not in known:
                    errors.append(f"{identifier}: unresolved {field} reference {reference}")
        if case.get("status") in {"reviewed", "published", "contested"}:
            for field in ("edge_ids", "claim_ids", "source_ids"):
                if not case.get(field):
                    errors.append(f"{identifier}: {case.get('status')} case requires at least one {field}")
    return errors

def continuity_assessment_reference_errors(assessments, edge_ids, claim_ids, source_ids):
    """Validate dimension-level assessments and enforce evidence gates for reviewed records."""
    errors = []
    seen = set()
    for assessment in assessments:
        identifier = assessment.get("id", "<missing id>")
        edge_id = assessment.get("edge_id")
        if edge_id not in edge_ids:
            errors.append(f"{identifier}: unresolved edge {edge_id}")
        key = (edge_id, assessment.get("dimension"), assessment.get("temporal_scope", ""))
        if key in seen:
            errors.append(f"{identifier}: duplicate edge/dimension/temporal_scope assessment {key}")
        seen.add(key)
        for claim_id in assessment.get("claim_ids", []):
            if claim_id not in claim_ids:
                errors.append(f"{identifier}: unresolved claim {claim_id}")
        for source_id in assessment.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{identifier}: unresolved source {source_id}")
        if assessment.get("status") in {"reviewed", "contested"}:
            if not assessment.get("claim_ids"):
                errors.append(f"{identifier}: {assessment.get('status')} assessment requires at least one claim")
            if not assessment.get("source_ids"):
                errors.append(f"{identifier}: {assessment.get('status')} assessment requires at least one source")
    return errors

def main():
    data = {name: load(DATA / f"{name}.json") for name in ("nodes", "edges", "claims", "sources")}
    evidence, aliases = load(DATA / "claim_evidence.json"), load(DATA / "entity_aliases.json")
    transformation_cases = load(DATA / "transformation_cases.json")
    continuity_assessments = load(DATA / "continuity_assessments.json")
    node_ids = unique_ids(data["nodes"], "node")
    unique_ids(data["edges"], "edge")
    claim_ids, source_ids = unique_ids(data["claims"], "claim"), unique_ids(data["sources"], "source")
    unique_ids(evidence, "claim-source evidence")
    unique_ids(aliases, "entity alias")
    unique_ids(transformation_cases, "transformation case")
    unique_ids(continuity_assessments, "continuity assessment")
    gaps, providers = load(DATA / "research_gaps.json"), load(DATA / "source_providers.json")
    unique_ids(gaps, "research gap")
    provider_ids = unique_ids(providers, "source provider")
    schemas = (("nodes","node.schema.json"),("edges","edge.schema.json"),("claims","claim.schema.json"),("sources","source.schema.json"),("research gaps","research_gap.schema.json"),("source providers","source_provider.schema.json"),("claim-source evidence","claim_evidence.schema.json"),("entity aliases","entity_alias.schema.json"),("transformation cases","transformation_case.schema.json"),("continuity assessments","continuity_assessment.schema.json"))
    for label, schema in schemas:
        records = gaps if label == "research gaps" else providers if label == "source providers" else evidence if label == "claim-source evidence" else aliases if label == "entity aliases" else transformation_cases if label == "transformation cases" else continuity_assessments if label == "continuity assessments" else data[label]
        validate_schema(records, schema, label)
    ERRORS.extend(alias_reference_errors(aliases, node_ids, source_ids))
    for edge in data["edges"]:
        for endpoint in ("from", "to"):
            if edge.get(endpoint) not in node_ids:
                ERRORS.append(f"{edge.get('id')}: unresolved {endpoint} node {edge.get(endpoint)}")
    ERRORS.extend(transformation_edge_errors(data["edges"], source_ids))
    edge_ids = {edge.get("id") for edge in data["edges"]}
    ERRORS.extend(transformation_case_reference_errors(transformation_cases, node_ids, edge_ids, claim_ids, source_ids))
    ERRORS.extend(continuity_assessment_reference_errors(continuity_assessments, edge_ids, claim_ids, source_ids))
    for kind in ("nodes", "edges", "claims"):
        for record in data[kind]:
            for identifier in record.get("claim_ids", []):
                if identifier not in claim_ids:
                    ERRORS.append(f"{record.get('id')}: unresolved claim {identifier}")
            for identifier in record.get("source_ids", []):
                if identifier not in source_ids:
                    ERRORS.append(f"{record.get('id')}: unresolved source {identifier}")
    for claim in data["claims"]:
        if claim.get("status") in ("reviewed", "published") and not claim.get("source_ids"):
            ERRORS.append(f"{claim.get('id')}: reviewed/published claim has no source")
    evidence_pairs, claims_by_id = set(), {claim.get("id"): claim for claim in data["claims"]}
    for link in evidence:
        claim_id, source_id = link.get("claim_id"), link.get("source_id")
        if claim_id not in claim_ids: ERRORS.append(f"{link.get('id')}: unresolved claim {claim_id}")
        if source_id not in source_ids: ERRORS.append(f"{link.get('id')}: unresolved source {source_id}")
        pair = (claim_id, source_id)
        if pair in evidence_pairs: ERRORS.append(f"{link.get('id')}: duplicate claim-source evidence pair {pair}")
        evidence_pairs.add(pair)
        claim = claims_by_id.get(claim_id)
        if claim and source_id not in claim.get("source_ids", []):
            ERRORS.append(f"{link.get('id')}: source {source_id} is not listed on claim {claim_id}")
    for source in data["sources"]:
        if not source.get("url", "").startswith("https://"): ERRORS.append(f"{source.get('id')}: source URL must use HTTPS")
        provider_id = source.get("provider_id")
        if provider_id and provider_id not in provider_ids: ERRORS.append(f"{source.get('id')}: unresolved provider {provider_id}")
    if ERRORS:
        print("\n".join(f"ERROR: {message}" for message in ERRORS))
        return 1
    print("OK: schema and reference validation passed")
    print(", ".join(f"{len(items)} {name}" for name, items in data.items()))
    print(f"{len(gaps)} research gaps")
    print(f"{len(providers)} source providers")
    print(f"{len(evidence)} claim-source evidence relationships")
    print(f"{len(aliases)} entity aliases")
    print(f"{len(transformation_cases)} historical transformation case studies")
    print(f"{len(continuity_assessments)} dimension-specific continuity assessments")
    print(f"{sum(1 for edge in data['edges'] if edge.get('type') in TRANSFORMATION_TYPES)} historical transformation relationships")
    return 0

if __name__ == "__main__":
    sys.exit(main())
