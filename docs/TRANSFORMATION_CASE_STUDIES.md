# Historical transformation case studies

This register organizes research into cases where political, institutional, territorial, or organizational entities change over time. It complements (but does not replace) individual graph nodes, claims, sources, and typed edges.

The initial registry is intentionally empty. A case is not a historical assertion, and no case should be populated merely because two entities appear sequentially in a chronology.

## Case-study method

1. State a precise research question. Avoid assuming the conclusion; ask which dimensions of continuity persisted rather than presupposing that a later state was the same state.
2. Identify entities and temporal scopes. Separate state, government, regime, ruling party, dynasty, territory, population, institution, and capital when they are not the same referent.
3. Record claims individually. Each claim should be falsifiable, bounded, and linked to sources. Keep primary evidence, scholarly interpretation, and editorial synthesis distinguishable.
4. Use typed transformation edges only for relationships supported by evidence. Every transformation edge requires source IDs and a continuity assessment.
5. Compare dimensions independently: legal, constitutional, administrative, institutional, organizational, territorial, dynastic, population, cultural, ideological, economic, and international recognition. Record each assessment separately in the [dimension-level continuity register](CONTINUITY_DIMENSION_ASSESSMENTS.md); do not let a summary assessment imply that every dimension has the same status.
6. Record counterevidence, competing interpretations, uncertainty, and unresolved dates. Do not force a single conclusion where historians disagree or sources address different questions.
7. Review whether modern terminology, national narratives, retrospective labels, or translated names distort the entities being compared.
8. Publish only after source, claim, edge, and entity references validate and human review checks the interpretation.

## Case types

- **Renaming:** a referent changes designation. Distinguish official name change from a new entity adopting an old or similar name.
- **Succession:** a later polity follows an earlier one. Succession alone does not establish identity or continuity.
- **State split:** one political entity fragments. Model each resulting entity separately; avoid implying equal inheritance.
- **Political union:** separate entities combine. Examine treaty, constitutional, administrative, and popular dimensions separately.
- **Incorporation:** one entity is absorbed by another. Identify which legal or institutional structures persist, if any.
- **Regime change:** governing system changes while state continuity may or may not persist. Never equate a government with the state.
- **Constitutional reorganization:** formal governing structure changes; record continuity and discontinuity dimension by dimension.
- **Institutional continuity:** an organization persists, changes remit, or is replaced. Distinguish institutional name, legal personality, personnel, functions, and assets.
- **Jurisdiction transfer:** identify the specific territory, competence, or responsibility transferred and effective dates.
- **Capital or seat relocation:** distinguish relocation of an administrative seat from territorial expansion or a change in state identity.
- **Territorial change:** model boundaries and control as time-dependent; do not infer that territorial continuity establishes state continuity.
- **Multi-stage:** use when several distinct transitions occurred and a single edge would hide intermediate steps.

## Suggested comparative research queue

These are research prompts, not pre-judged findings or populated graph relationships:

- Dissolution and successor-state formation in the Soviet Union (1991): compare union-level institutions, republic-level independence, international recognition, citizenship, armed forces, assets, and borders.
- The union and later separation of Serbia and Montenegro (2003–2006): distinguish constitutional succession, state continuity claims, and Montenegro's later independence.
- The United Arab Republic (1958–1961): examine the union's legal structure, constituent political institutions, and dissolution.
- The transformation of the Ottoman Empire into the Republic of Türkiye (1918–1923): distinguish imperial collapse, nationalist movement, abolition of the sultanate, new republican constitutional order, and claims about institutional/legal continuity.
- The end of apartheid and constitutional transition in South Africa (1990–1996): separate state continuity, constitutional transformation, political representation, and institutional restructuring.
- China across late Qing, Republic, civil war, and People's Republic periods: distinguish dynastic state, competing governments, revolutionary movements, territorial control, and international recognition.
- Movement of capitals and administrative seats in multiple regions: examine what moved, why, and what remained in place.

The queue is intentionally varied and is not a ranking of historical importance. Select cases according to evidence availability, research gaps, and comparative value.

## Required review questions

- Are source and destination entities defined at the same analytical level?
- Is the edge type more specific than generic succession where evidence allows?
- Are simultaneous processes incorrectly compressed into one date or relationship?
- Which continuity dimensions are asserted, partial, disputed, or not asserted?
- Are legal claims distinguished from effective control and international recognition?
- Are territorial, institutional, population, and cultural continuities being conflated?
- Are sources contemporaneous, retrospective, partisan, legal, administrative, or scholarly? What can each establish?
- Are contradictory sources and historiographical disagreements represented?
- Would a reader mistake a proposed relationship for an established fact?

## Data lifecycle

The machine-readable register is data/transformation_cases.json. Cases link to existing graph entities, edges, claims, and sources by stable IDs. Do not duplicate underlying historical assertions in the case record. The case record is a research and comparison wrapper; claims and edges remain the authoritative graph assertions.

An empty register is valid. A case marked reviewed, published, or contested must have at least one source, claim, and transformation edge. The validator checks references but cannot judge historical accuracy or interpretation quality. Dimension-level assessments live in data/continuity_assessments.json, link to one transformation edge each, and are validated independently. Reviewed or contested assessments require at least one claim and source. The register may remain empty until researched.
