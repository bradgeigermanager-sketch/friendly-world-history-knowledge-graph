# Historical entity aliases and identity resolution

## Purpose

Historical names are evidence-bearing labels, not identity keys. This registry records names used for an existing graph entity while preserving the distinction between a name variant and a claim that two records refer to the same person, place, institution, polity, group, or event.

## Alias record

Each record has a stable alias ID and an immutable target entity ID. It may record:
- language (BCP 47 where known) and script (ISO 15924 where known);
- alias class: endonym, exonym, historical/former official name, transliteration, transcription, spelling variant, abbreviation, title, epithet, or uncertain attribution;
- temporal validity and precision, plus region/context;
- transliteration system and method, when applicable;
- source IDs, confidence, review status, and notes.

The initial registry is intentionally empty. Do not populate it by guessing translations or treating modern labels as historically universal. Every proposed alias should cite one or more source records or be explicitly marked as an unverified research lead in a future extension.

## Identity safeguards

1. Same or similar names do not establish identity.
2. A name may refer to different entities in different periods, regions, languages, or institutional contexts.
3. One entity may have several names simultaneously; a name may also change meaning over time.
4. Distinguish language, script, transliteration, transcription, exonym/endonym, and official-name status.
5. Do not silently merge, split, rename, or rewrite node IDs based on a matcher score.
6. Treat transliteration as a candidate-generation aid, not proof of equivalence.
7. Keep disputed attribution and uncertain referents explicit.
8. Preserve the original source spelling and a locator when adding a source-derived alias.

## Candidate matching

`scripts/match_entity_aliases.py` compares a query to node labels and the alias registry. It applies conservative Unicode normalization and reports exact or normalized lexical matches. It does not translate, transliterate, infer identity, merge entities, or change graph data.

Candidates are marked:
- `review_required`: any candidate requiring a human identity/context check;
- `collision`: the same normalized string maps to more than one entity;
- `no_candidate`: no lexical candidate was found.

The tool reports temporal and regional metadata for reviewers but does not score or discard candidates based on them. A missing date or region is not evidence of mismatch. Reviewers should check entity type, language/script, period, geography, source wording, and competing referents before accepting an alias.

## Suggested review sequence

1. Preserve the exact source form and citation/locator.
2. Determine language and script without guessing.
3. Identify whether the form is an endonym, exonym, historical name, transliteration, title, or another class.
4. Establish the time span and region in which it is attested.
5. Compare against all plausible entities, including homonyms.
6. Record the alias as proposed; independent review is required before reviewed status.
7. Keep rejected/ambiguous candidates visible in research notes rather than deleting the evidence trail.

## Non-goals

This first implementation is not a multilingual translation service, entity-linking model, fuzzy phonetic matcher, or automatic reconciliation system. It deliberately favors explainable false negatives over confident-looking false identity matches.

## Temporal and geographic context checks

The matcher accepts optional `--year`, `--region`, and `--entity-type` arguments. These add transparent context assessments to every lexical candidate; they never remove a candidate or select a winner.

```bash
python scripts/match_entity_aliases.py "Alexander" --year -330 --region "Macedonia" --entity-type person
python scripts/match_entity_aliases.py "Springfield" --region "North America"
```

Temporal checks compare the requested integer year against the entity's `temporal.start/end` and an alias's optional `validity.start/end`. Bounds are inclusive. Signed years such as `-0323` represent BCE using astronomical year numbering; plain four-digit years are CE. Non-year values (for example, a century label or an approximate prose date) are treated as unknown rather than guessed. Missing bounds remain open; no bounds means unknown.

Geographic checks currently compare normalized region labels only. A `different_label` result is not a spatial contradiction: regional labels may overlap, change over time, or use different classification systems. Coordinates, historical boundary polygons, administrative succession, and spatial uncertainty are not yet evaluated.

Entity-type context is an exact graph-type comparison. A mismatch is surfaced for review, not used as a filter.

Interpretation:
- `within_interval`: requested year falls inside the recorded bounds; this is not proof the name was in use throughout that interval.
- `outside_interval`: requested year falls outside recorded bounds; check dating precision, alias validity, and whether the entity's continuity is being modeled correctly.
- `unknown`: insufficient temporal information.
- `match` / `different_label`: exact normalized region-label comparison only.
- `not_requested`: no context was supplied.

A contextual match never proves identity, and a contextual mismatch never silently eliminates a candidate. This conservative design avoids false certainty where dates, regional definitions, and entity continuity are contested or incomplete.
