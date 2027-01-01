# Source-to-claim matching

`scripts/match_source_claims.py` compares retrieved source candidates with the existing claim statements and emits ranked review suggestions.

## Example

```bash
python scripts/match_source_claims.py \
  --candidates artifacts/loc-silk-roads.json \
  --claims data/claims.json \
  --output artifacts/loc-silk-roads-matches.json
```

The first implementation uses transparent token overlap. It reports matched terms and a normalized overlap score, with explicit limitations. It does **not** create claim-source links, alter claim confidence, or import sources into accepted graph data.

## Interpretation

- High overlap means only that the source metadata and claim use some of the same words.
- It does not establish that the item addresses the claim, that it is reliable, that it is independent, or that it supports the claim.
- Low overlap does not establish irrelevance; multilingual synonyms, transliterations, alternate names, and indirect relationships can be missed.
- Reviewers must inspect the item itself, its creator, date, archival context, rights, and evidentiary role before recording a relationship.

This matcher is a triage aid, not a semantic historian or evidence adjudicator. Future improvements should add multilingual aliases, historical name variants, date/period overlap, geographic overlap, entity resolution, and explicit contradiction/qualification discovery while retaining explainable reasons and review gates.
