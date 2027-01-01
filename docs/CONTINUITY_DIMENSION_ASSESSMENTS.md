# Dimension-by-dimension continuity assessments

## Purpose

A transformation edge can connect entities while leaving several distinct continuity questions unresolved. This register records those questions independently. It does not replace the edge's concise continuity summary, and it does not decide whether two entities are the same entity.

Examples of dimensions that can diverge:

- A legal claim of succession may coexist with substantial territorial discontinuity.
- Administrative personnel or functions may persist while constitutional arrangements change.
- International recognition may be divided, delayed, or contested even when domestic institutions claim continuity.
- Population, cultural, ideological, and economic continuity are not interchangeable with state or institutional continuity.

These are analytical possibilities, not claims about any particular historical case.

## Dimensions and assessment values

Each record addresses exactly one dimension for exactly one transformation edge.

Dimensions: legal, constitutional, administrative, institutional, organizational, territorial, dynastic, population, cultural, ideological, economic, international_recognition, or other.

Assessment values:

- **asserted:** the bounded claim of continuity is supported by the linked evidence.
- **partial:** continuity applies only to a specified aspect, place, group, function, or period.
- **not_asserted:** this record makes no continuity claim for the dimension. This is not proof of discontinuity.
- **disputed:** credible sources or interpretations conflict, or the claim is materially contested.
- **unknown:** evidence presently does not permit a responsible assessment.
- **not_applicable:** the dimension does not meaningfully apply to this relationship; explain why.

Do not use `not_asserted` as a synonym for `discontinued`, or `unknown` as a synonym for `false`.

## Record requirements

The machine-readable register is `data/continuity_assessments.json`; its schema is `schemas/continuity_assessment.schema.json`.

Every record has a stable ID, an existing transformation edge ID, one dimension, one assessment, claim/source references, an explanation, review status, and version. Use `temporal_scope` when the assessment is limited to a particular period. Explain counterevidence where relevant.

A record marked `reviewed` or `contested` must link at least one claim and one source. All references must resolve. A source link establishes provenance, not that the source proves the assessment; claims and explanations must state what the evidence supports and what it does not.

Multiple records may address the same edge and dimension when they concern distinct periods or explicitly different interpretations. Do not overwrite earlier assessments: create a new versioned record or a clearly scoped additional record, preserving the review history. Human review is required to reconcile overlaps or apparent contradictions.

## Editorial safeguards

1. Keep state, government, regime, ruling party, dynasty, territory, population, institution, and capital distinct.
2. State the exact subject of continuity; avoid unqualified statements such as "the country continued."
3. Separate formal legal status from effective control, administrative practice, and international recognition.
4. Record counterevidence and competing interpretations instead of averaging them into a false consensus.
5. Preserve uncertainty and temporal limits. Do not infer continuity in one dimension from continuity in another.
6. Treat automated validation as structural checking only. It cannot establish historical truth or source quality.

The initial register is intentionally empty until individual assessments are researched and reviewed.
