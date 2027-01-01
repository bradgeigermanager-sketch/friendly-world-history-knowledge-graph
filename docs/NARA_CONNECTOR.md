# National Archives Catalog read-only connector

The NARA adapter uses the Catalog API v2 search endpoint. A read-only API key is required. Request one from NARA and set it in the environment as `NARA_API_KEY`; never commit it or place it in a candidate artifact.

## Example

```bash
export NARA_API_KEY="your-read-only-key"
python scripts/connectors/nara_api.py '"Harriet Tubman"' \
  --available-online \
  --pages 2 \
  --output artifacts/nara-harriet-tubman.json
```

Optional `--material-type` can constrain the search to a Catalog material type such as photographs, textual records, maps and charts, sound recordings, or moving images. The exact value should follow NARA's current API vocabulary.

## Safeguards

- Sends GET requests only; no write/contribution endpoints are implemented.
- Requires the key through the environment; no key is stored in the repository or output.
- Limits a run to 10 pages and 50 records per page.
- Emits candidates only; no automatic graph import or claim support assignment.
- Preserves the raw record and NAID where returned.
- Keeps record-group and series context when exposed by the API; reviewers should inspect the full archival hierarchy and item-level restrictions.
- Does not download digital media.
- NARA documents a default 10,000-query monthly limit per key and explicitly prohibits scraping or attempting to download the entire Catalog through the search API. For bulk datasets, use NARA's official dataset distribution instead.

## Official documentation

- [NARA Catalog API overview and terms](https://www.archives.gov/research/catalog/help/api)
- [Getting started and read-only request example](https://www.archives.gov/research/catalog/help/api-getting-started)
- [NARA developer resources](https://www.archives.gov/developer)
