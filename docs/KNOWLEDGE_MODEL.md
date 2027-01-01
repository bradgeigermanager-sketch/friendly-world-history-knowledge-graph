# Knowledge model

## Node types
Person; Group; Polity; Institution; Place; Event; Process; Period; Concept; Technology; Work; Source. Each type has a defined meaning. Group membership and identity must be contextualized; modern labels must not be projected backwards without explanation.

## Relationship vocabulary
PARTICIPATED_IN, LED, GOVERNED, MEMBER_OF, LOCATED_IN, OCCURRED_AT, CONTROLLED, BORDERED, PRECEDED, FOLLOWED, OVERLAPPED, PART_OF, INFLUENCED, ADAPTED, TRANSLATED, TRANSMITTED, TRADED_WITH, MIGRATED_TO, CONNECTED_BY, CAUSED_OR_CONTRIBUTED_TO, RESPONDED_TO, OPPOSED, CREATED, USED, DEVELOPED, SPREAD_TO, DOCUMENTED_BY, SUPPORTED_BY, DISPUTED_BY, INTERPRETED_AS.

Historical transformation relationships are defined separately below and are valid edge types in the schema. Relationships are directional where needed and can carry dates, claims, sources, and status. Causal links require an explanation of mechanism and distinguish direct cause, contributing condition, enabling factor, trigger, consequence, and later interpretation.

## Historical continuity and transformation

For these relationships, from is the earlier/source entity and to is the resulting or destination entity.

- RENAMED_TO: the same referent continues under a different name. This does not mean its institutions, territory, population, or constitution remained unchanged.
- CONTINUED_AS: a source-backed claim that an entity continued in a later form. Specify which dimensions continued.
- SUCCEEDED_BY: a later entity followed an earlier one. This asserts sequence/succession only, not identity or institutional continuity.
- REPLACED_BY: one entity was displaced or replaced. Do not infer continuity.
- SPLIT_INTO: one entity divided into multiple successor entities. Represent each successor with a separate edge; do not assume equal inheritance.
- MERGED_INTO: two or more entities combined into a resulting entity. Represent each predecessor separately.
- INCORPORATED_INTO: an entity was absorbed into another, which may or may not retain its identity or institutions.
- REORGANIZED_AS: an entity underwent structural or constitutional reorganization; describe what persisted and changed.
- JURISDICTION_TRANSFERRED_TO: a defined jurisdiction or governing responsibility moved to another entity. Specify the jurisdiction.
- RELOCATED_TO: an institution, seat, capital, or organization moved location. Do not use for a change in territorial extent.

Every transformation edge must include one or more source IDs, a continuity assessment, and a non-empty note. The assessment is one of asserted, partial, not_asserted, disputed, or not_applicable. Optional dimensions include legal, constitutional, administrative, institutional, organizational, territorial, dynastic, population, cultural, ideological, and economic. Optional temporal bounds must preserve uncertainty and open intervals. Reviewed or published transformation edges without source references are invalid.

RENAMED_TO and CONTINUED_AS require continuity to be asserted, partial, or disputed. A name change is not a safe substitute for SUCCEEDED_BY, REPLACED_BY, or REORGANIZED_AS. If evidence supports only a later sequence, use SUCCEEDED_BY.

Do not create a transformation record from chronology alone. Distinguish legal continuity from territorial, dynastic, institutional, population, cultural, and ideological continuity. These dimensions can diverge. A state can retain its name while its regime changes; a government can change while the state persists; a polity can lose territory while retaining legal identity; a successor can inherit institutions without being the same entity. Record disagreement and competing interpretations rather than collapsing them into a single identity assertion.

No automatic entity merges, node rewrites, or inferred successor links are permitted. Transformation edges are claims requiring source review, not identity-resolution shortcuts.

## Time
Support exact dates, ranges, approximate dates, year-only values, open intervals, alternate chronologies, and calendar notes. Store normalized values separately from display text. There is no year zero in BCE/CE display. If astronomical year numbering is used internally, document that astronomical year 0 corresponds to 1 BCE. An entity can have multiple time-bounded names, affiliations, statuses, and locations.

## Place
Places may have coordinates, historical names, language/script variants, and parent regions. Borders and political control are time-dependent relationships, not timeless properties. A point coordinate does not imply a historical boundary.

## Evidence
Keep source, claim, evidence link, interpretation, and confidence distinct. Confidence is an editorial assessment of evidence, not a numeric truth score. Attach uncertainty to the specific claim or relationship, not indiscriminately to an entire entity.

## Lifecycle
Statuses: draft, proposed, reviewed, published, contested, deprecated. Preserve prior versions and explain supersession. Corrections should be additive and traceable.
