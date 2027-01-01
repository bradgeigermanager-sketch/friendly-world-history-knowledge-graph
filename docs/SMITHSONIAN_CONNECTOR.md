# Smithsonian Open Access read-only connector

The Smithsonian adapter queries the Open Access API and writes candidate envelopes for human review. It requires an API key from api.data.gov. Set it as `SMITHSONIAN_API_KEY`; do not commit the key or include it in logs, output envelopes, or source records.

## Example

```bash
export SMITHSONIAN_API_KEY="your-api-key"
python scripts/connectors/smithsonian_api.py "Maya ceramics" \
  --pages 2 --rows 10 --output artifacts/smithsonian-maya-ceramics.json
```

The adapter supports Smithsonian record types (`edanmdm`, `ead_collection`, `ead_component`, `all`), row groups (`objects`, `archives`), sorting, and bounded offset pagination. It preserves the provider record ID, persistent HTTPS GUID/record link, department/unit code, descriptive metadata, media count, rights labels exposed in the response, and the complete raw record.

## Safeguards and limitations

- GET/search only; no contribution or write endpoints.
- API key supplied at runtime from the environment and never persisted.
- Up to 10 pages and 50 rows per page per invocation.
- Does not download media.
- Skips rows without a title, stable provider identifier, and persistent HTTPS item URL.
- Media availability and rights vary by object. Inspect each object and the actual media rights statement before reuse.
- A Smithsonian object record or metadata description is not automatically primary evidence for every historical claim about the object.
- Search results are candidates only; no automatic graph import or evidence assignment.

## Official documentation

- [Smithsonian Open Access developer tools](https://www.si.edu/openaccess/devtools)
- [Smithsonian Open Access API Python client and parameter documentation](https://github.com/Smithsonian/smithsonian-openaccess)
