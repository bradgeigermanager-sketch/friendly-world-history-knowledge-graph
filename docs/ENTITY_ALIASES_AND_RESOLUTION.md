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
