# Claim–source evidence relationships

The graph previously stored a list of source IDs on each claim. That establishes a citation association, but does not record *how* a source relates to the claim. This additive evidence-link registry makes that relationship explicit.

## Record shape

Each record in `data/claim_evidence.json` links exactly one claim to one source and records:

- `relationship`: supports, qualifies, contradicts, contextualizes, mentions, derivative_of, or unrelated;
- `evidence_role`: primary evidence, secondary scholarship, reference work, catalogue metadata, later testimony, interpretation, or unknown;
- `locator`: page, chapter, archive identifier, item number, URL fragment, or other precise location where available;
- `assessment`: concise explanation of what the source actually contributes and what it does not establish;
- `independence_note`: whether the source is independent or derives from another source;
- `status`: lifecycle state.

## Rules

1. A source attached to a claim is not automatically supporting evidence.
2. A source may qualify, contradict, contextualize, merely mention, or be unrelated to a claim.
3. Catalogue metadata is not automatically evidence for the historical content of an item.
4. Multiple copies, translations, aggregations, and derivative summaries do not count as independent corroboration merely because they have different URLs.
5. Preserve the original source record and provenance. A new relationship must not overwrite the source or claim.
6. Use precise locators. Never invent page numbers, quotations, archive identifiers, or dates.
7. An unreviewed candidate match is not an evidence link. Promotion requires a human assessment.
8. Confidence remains an editorial assessment on the claim; this relationship records the nature and reasoning of the evidence, not a numeric truth score.

The existing `source_ids` arrays remain intact for backward compatibility. The new registry is additive and will be checked for referential integrity by the graph validator.
