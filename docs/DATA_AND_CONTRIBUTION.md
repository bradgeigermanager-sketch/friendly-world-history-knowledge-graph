# Data and contribution workflow

Use UTF-8 JSON. IDs are stable and namespaced by type, such as person:cleopatra-vii or event:example. Nodes contain identity, type, label, summary, names, temporal/spatial context, claim/source references, status, and version. Edges contain identity, type, endpoints, temporal scope, claim/source references, explanation, status, and version. Claims and sources are separate records; do not make source-free fact dumps.

## Contribution steps
1. Open an issue or draft branch describing the topic and intended coverage.
2. Research sources before writing definitive claims.
3. Add stable records and typed relationships.
4. Run schema and referential-integrity validation.
5. Review chronology, geography, language, cultural context, and evidence quality.
6. Submit a pull request with summary, sources, uncertainty notes, and validation output.
7. Merge only after review and retain traceable history.

## Quality gates
Every edge endpoint resolves to a node; every published claim has evidence; source metadata is real; date precision is explicit; relationship types use the controlled vocabulary; duplicate entities and alternate names are checked. Automated validation complements, but never replaces, historical review.
