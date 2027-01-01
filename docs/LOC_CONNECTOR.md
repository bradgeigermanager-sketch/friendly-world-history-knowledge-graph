# Library of Congress read-only connector

The connector in `scripts/connectors/loc_api.py` searches the Library of Congress JSON/YAML API and writes **candidate envelopes** for human review. It does not edit accepted graph records.

## Requirements

Python 3.10+; standard library only. The repository's existing development requirements remain sufficient.

## Examples

Search all loc.gov search endpoints:

```bash
python scripts/connectors/loc_api.py "Silk Roads" --pages 2 --page-size 25 --output artifacts/loc-silk-roads.json
```

Search maps with a facet:

```bash
python scripts/connectors/loc_api.py "Central Asia trade routes" --format maps --facet "location:Asia" --output artifacts/loc-maps.json
```

Search manuscripts:

```bash
python scripts/connectors/loc_api.py "Mali manuscript" --format manuscripts --pages 2 --output artifacts/loc-manuscripts.json
```

Retrieve a single item record (metadata only; no image/audio/video download):

```bash
python scripts/connectors/loc_api.py --item-url "https://www.loc.gov/item/2014717546/" --output artifacts/loc-item.json
```

Single-item retrieval is restricted to HTTPS LOC `/item/` and `/resource/` URLs. The output folder is intentionally not part of the accepted graph dataset. Review a candidate, verify the item page and context, then manually promote an appropriate `source` object into `data/sources.json` and connect it to specific claims. Do not infer claims from titles, snippets, OCR alone, or catalogue descriptions.

## Output structure

Each candidate envelope contains:
- provider ID, query, format, facets, connector version, and retrieval timestamp;
- page-level result counts and pagination metadata;
- a minimal source object compatible with the current source schema;
- normalized discovery metadata (date, creators/contributors, description, subjects, language, format, rights, location);
- the original raw provider record for audit and later re-normalization.

Stable candidate IDs are derived from the canonical item URL. The raw record is preserved because LOC metadata is heterogeneous and normalization is necessarily lossy.

## API behavior and safeguards

- Uses documented `/search/` or format-specific endpoints with `fo=json`.
- Supports documented `q`, `fa`, `c`, `sp`, and `at` parameters.
- Maximum 10 pages per invocation and 50 results per page.
- Enforces at least a 3-second delay between page requests (20 requests/minute maximum per LOC guidance).
- Retries transient 429/5xx and network errors with bounded exponential backoff.
- Requires HTTPS canonical item URLs; skips records without a stable item URL and title.
- Deduplicates identical canonical item URLs within one search.
- Does not download media, bypass access controls, or automatically publish claims.
- Rights, primary/secondary status, creator, date, archival context, and source reliability must be checked for each item.

## Validation

```bash
python -m unittest discover -s tests -p 'test_loc_connector.py' -v
python scripts/validate_graph.py
```

## Official documentation

- [LOC JSON/YAML API overview](https://www.loc.gov/apis/json-and-yaml/)
- [Making API requests](https://www.loc.gov/apis/json-and-yaml/requests/)
- [API endpoints](https://www.loc.gov/apis/json-and-yaml/requests/endpoints/)
- [Query and facet parameters](https://www.loc.gov/apis/json-and-yaml/requests/parameters/)
- [Understanding API responses](https://www.loc.gov/apis/json-and-yaml/responses/)
- [Working within API limits](https://www.loc.gov/apis/json-and-yaml/working-within-limits/)
