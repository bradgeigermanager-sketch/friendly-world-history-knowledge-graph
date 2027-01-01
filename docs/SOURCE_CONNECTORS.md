# Historical information providers and source connectors

This catalogue describes **discovery providers**, not individual historical sources and not verified historical claims. A provider can expose many records, and one record can lead to primary material, a later scholarly interpretation, a catalogue description, or an image with separate rights.

## Initial provider set

| Provider | Access | Strong use cases | Important limitation |
|---|---|---|---|
| Library of Congress | Public loc.gov JSON/YAML API; no key | Manuscripts, maps, photographs, newspapers, books, audiovisual and OCR | Not every loc.gov page is a historical collection item; respect API limits |
| U.S. National Archives Catalog | API key required for Catalog API v2 | Government records, archival hierarchy, digitized records, authority data | Preserve record group/series/file-unit context; do not use search API for bulk harvesting |
| Europeana | API key required | Aggregated European cultural heritage records and media | Follow through to the contributing institution; rights vary by item and media |
| World Digital Library collection | LOC collection and LOC API | Internationally contributed manuscripts, maps, books and other cultural objects | It is now a LOC collection, not a separate active WDL API |
| Smithsonian Open Access | API key required; weekly refreshed official data repository also available | Museum objects across art, history, culture, and science | Media rights and availability vary by object; not all collection records have downloadable media |

Machine-readable provider definitions live in `data/source_providers.json` and are validated by `schemas/source_provider.schema.json`.

## Keep three layers separate

1. **Provider** — the institution, aggregator, archive, collection, API, or dataset used to discover material.
2. **Source record** — one identifiable item, publication, archival unit, catalogue record, dataset, or stable landing page. Store this in `data/sources.json`.
3. **Claim and evidence relationship** — a specific proposition supported, qualified, challenged, or contextualized by one or more source records. Store the claim in `data/claims.json`; connect it from entities and edges as appropriate.

A provider listing is not itself evidence for every item returned by it. A search result is a lead until the underlying record has been inspected.

## Connector workflow

1. Select a provider and formulate a historically bounded query (topic, date range, region, actor, language, record type).
2. Query only documented endpoints. Respect authentication, rate limits, terms, robots/access rules, and licensing.
3. Preserve the original provider identifier, canonical record URL, contributing institution, archival hierarchy, title, creator, date, language, format, rights statement, and retrieval timestamp when available.
4. Save the raw response or a reproducible retrieval snapshot separately from normalized metadata. Record the query and connector version.
5. Deduplicate conservatively using provider identifiers first; use title/creator/date similarity only to suggest possible duplicates. Never merge distinct editions, copies, translations, or archival levels automatically.
6. Classify the returned object: primary material, archival description, scholarly work, reference synthesis, dataset, image/media asset, or research lead.
7. Inspect the item itself and its context. A catalogue record, OCR transcript, digitized copy, and scholarly interpretation are different evidentiary objects.
8. Create a source record only after enough metadata is verified. Link source IDs to atomic claims; do not turn search snippets into claims.
9. Record rights separately for metadata, text, image, audio/video, and downloaded derivative. A public API does not imply unrestricted reuse.
10. Submit additions as a reviewable branch/PR. Run schema, identifier, URL, provenance, and claim-source validation.

## Evidence and provenance fields to retain

The current source schema is intentionally compact. The connector design should preserve these fields in an immutable retrieval envelope even before the public source schema is expanded:

- provider ID and provider-native record ID;
- canonical item URL and original landing page;
- original holding/contributing institution;
- archival hierarchy or collection context;
- creator/author, title, date, date precision, language, format;
- source/object type and whether the item is primary, secondary, tertiary, or descriptive metadata;
- rights statement and license URL, separately for each media component;
- query, retrieval timestamp, HTTP status, response content type, and connector version;
- checksum/content hash for retained snapshots;
- normalization notes, translation/transcription status, OCR quality, and review status.

Do not store API keys, access tokens, private credentials, or personal data in the repository.

## Initial integration sequence

- **Phase 1:** provider registry, schemas, and editorial/connector protocol (this branch).
- **Phase 2:** read-only Library of Congress search and item-metadata adapter.
- **Phase 3:** National Archives API adapter with archival hierarchy preservation and API-key safeguards.
- **Phase 4:** transparent source-to-claim candidate matching and explicit claim-evidence relationships.
- **Phase 5:** Smithsonian and Europeana adapters after credentials are configured outside version control.
- **Phase 6:** source inspection/review queue, duplicate suggestions, and portal source browser.

## Source selection and global coverage

Do not let API availability dictate historical importance. Use coverage gaps to guide queries and include local archives, national libraries, Indigenous/community-held collections, oral-history projects, regional institutions, and scholarship in relevant languages. Respect community protocols, culturally sensitive materials, restrictions on sacred or sensitive knowledge, and applicable access conditions.

## Provider documentation

- [Library of Congress APIs](https://www.loc.gov/apis/)
- [Library of Congress JSON/YAML API](https://www.loc.gov/apis/json-and-yaml/)
- [U.S. National Archives Catalog API](https://www.archives.gov/research/catalog/help/api)\n- [Smithsonian Open Access developer tools](https://www.si.edu/openaccess/devtools)
- [Europeana APIs](https://www.europeana.eu/en/apis)
- [World Digital Library collection at the Library of Congress](https://www.loc.gov/collections/world-digital-library/about-this-collection/)

Provider access and documentation can change. Recheck before building automated production ingestion.
