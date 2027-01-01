"""Transparent lexical candidate matching between retrieved sources and graph claims.

Scores are triage hints only, not evidence assessments or automatic assignments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
STOPWORDS = {
    "about", "after", "against", "among", "also", "and", "are", "around",
    "been", "between", "during", "from", "into", "its", "many", "more",
    "most", "often", "over", "that", "their", "them", "there", "these",
    "this", "through", "under", "were", "which", "with", "within", "would",
    "the", "for", "was", "were", "has", "have", "had", "his", "her", "they",
    "who", "when", "where", "what", "some", "such", "than", "then", "both",
    "each", "other", "while", "can", "may", "not", "its", "one", "two",
}


def tokens(value: Any) -> set[str]:
    if isinstance(value, dict):
        parts = [tokens(item) for item in value.values()]
        return set().union(*parts) if parts else set()
    if isinstance(value, list):
        parts = [tokens(item) for item in value]
        return set().union(*parts) if parts else set()
    if not isinstance(value, str):
        return set()
    words = re.findall(r"[a-z0-9]{3,}", value.casefold())
    return {word for word in words if word not in STOPWORDS}


def candidate_text(candidate: dict[str, Any]) -> str:
    return json.dumps({
        "source": candidate.get("source", {}),
        "metadata": candidate.get("metadata", {}),
    }, ensure_ascii=False)


def match_candidates(envelope: dict[str, Any], claims: list[dict[str, Any]],
                     *, minimum_score: float = 0.12,
                     max_matches: int = 10) -> dict[str, Any]:
    if not 0 <= minimum_score <= 1:
        raise ValueError("minimum_score must be between 0 and 1")
    if not 1 <= max_matches <= 50:
        raise ValueError("max_matches must be between 1 and 50")
    output = []
    for candidate in envelope.get("candidates", []):
        source_tokens = tokens(candidate_text(candidate))
        matches = []
        for claim in claims:
            claim_tokens = tokens(claim.get("statement", ""))
            if not source_tokens or not claim_tokens:
                continue
            overlap = source_tokens & claim_tokens
            score = len(overlap) / len(claim_tokens)
            if score < minimum_score:
                continue
            matches.append({
                "claim_id": claim.get("id"),
                "claim_statement": claim.get("statement"),
                "lexical_overlap_score": round(score, 4),
                "matched_terms": sorted(overlap),
                "review_status": "unreviewed_candidate",
                "warning": "Lexical similarity is not proof of relevance or support. Inspect the source itself and assess whether it supports, qualifies, contradicts, contextualizes, or is unrelated to this claim.",
            })
        matches.sort(key=lambda item: (-item["lexical_overlap_score"], item["claim_id"] or ""))
        output.append({
            "candidate_source": candidate.get("source"),
            "metadata": candidate.get("metadata", {}),
            "claim_match_candidates": matches[:max_matches],
            "automatic_evidence_assignment": False,
        })
    return {
        "matching_method": "transparent_token_overlap_v1",
        "method_limitations": [
            "Lexical matching misses synonyms, translations, transliteration variants, and implicit historical relationships.",
            "Shared vocabulary can produce false positives, especially for broad periods, places, and political terms.",
            "A high score does not establish source reliability, independence, chronology, or evidentiary support.",
            "A low score does not establish irrelevance.",
        ],
        "human_review_required": True,
        "candidate_matches": output,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--claims", type=Path, default=ROOT / "data/claims.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--minimum-score", type=float, default=0.12)
    parser.add_argument("--max-matches", type=int, default=10)
    args = parser.parse_args(argv)
    try:
        envelope = json.loads(args.candidates.read_text(encoding="utf-8"))
        claims = json.loads(args.claims.read_text(encoding="utf-8"))
        result = match_candidates(envelope, claims, minimum_score=args.minimum_score,
                                  max_matches=args.max_matches)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote match suggestions for {len(result['candidate_matches'])} source candidates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
