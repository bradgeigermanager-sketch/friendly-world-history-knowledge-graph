# Curated data collections

Canonical machine-readable records live in this directory.

- `nodes.json`: people, groups, polities, institutions, places, events, processes, periods, concepts, technologies, works, and sources.
- `edges.json`: typed relationships among nodes.
- `claims.json`: atomic historical propositions with status, confidence, and source links.
- `sources.json`: bibliographic, archival, and institutional source records.
- `research_gaps.json`: research questions and coverage priorities. These are agenda records, not historical claims.

Schemas live in `schemas/`. The validation script checks record shape and graph references. Research-gap records must never be treated as evidence. Do not bulk-import unsourced summaries as reviewed or published facts.
