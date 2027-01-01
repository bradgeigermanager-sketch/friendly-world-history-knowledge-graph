"""Read-only National Archives Catalog API discovery adapter.

Requires a user-supplied read-only NARA API key in NARA_API_KEY. Results are
candidate envelopes only; the connector never writes to NARA or the graph.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://catalog.archives.gov/api/v2/records/search"
PROVIDER_ID = "provider:national-archives-us"
USER_AGENT = "FriendlyWorldHistoryKnowledgeGraph/0.1 (read-only research discovery)"


class NaraApiError(RuntimeError):
    pass


def build_search_url(query: str, *, page: int = 1, limit: int = 10,
                     available_online: bool = False,
                     material_type: str | None = None) -> str:
    if not query.strip():
        raise ValueError("query must not be empty")
    if not 1 <= page <= 100:
        raise ValueError("page must be between 1 and 100")
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    params = [("q", query.strip()), ("page", str(page)), ("limit", str(limit))]
    if available_online:
        params.append(("availableOnline", "true"))
    if material_type:
        params.append(("typeOfMaterials", material_type))
    return f"{BASE_URL}?{urlencode(params)}"


def _walk(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _first(record: dict[str, Any], keys: tuple[str, ...]) -> str | None:
    for obj in _walk(record):
        for key in keys:
            value = obj.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
            if isinstance(value, (int, float)):
                return str(value)
    return None


def extract_records(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Handle the Catalog's common Elasticsearch-style and records-list shapes."""
    body = payload.get("body", payload)
    if isinstance(body, dict):
        hits = body.get("hits")
        if isinstance(hits, dict) and isinstance(hits.get("hits"), list):
            return [hit.get("_source", hit) for hit in hits["hits"] if isinstance(hit, dict)]
        for key in ("records", "results", "items"):
            if isinstance(body.get(key), list):
                return [item for item in body[key] if isinstance(item, dict)]
    return []


def normalize_record(record: dict[str, Any], *, accessed: str) -> dict[str, Any] | None:
    naid = _first(record, ("naId", "naid", "NAID", "objectIdentifier"))
    title = _first(record, ("title", "titleProper", "scopeAndContentNote"))
    if not naid or not title:
        return None
    naid = naid.removeprefix("NAID ")
    if not naid.isdigit():
        return None
    url = f"https://catalog.archives.gov/id/{naid}"
    digest = hashlib.sha256(naid.encode("utf-8")).hexdigest()[:20]
    source = {
        "id": f"source:nara-{digest}",
        "title": title,
        "publisher": "U.S. National Archives and Records Administration",
        "url": url,
        "source_type": "nara_catalog_record",
        "accessed": accessed,
        "provider_id": PROVIDER_ID,
        "notes": "Unreviewed NARA catalog discovery candidate; inspect archival hierarchy, creator, dates, item, and use restrictions before citing.",
    }
    metadata = {
        "naid": naid,
        "creator": _first(record, ("creator", "creatorName", "organizationName")),
        "date": _first(record, ("productionDate", "date", "inclusiveStartDate")),
        "scope_and_content": _first(record, ("scopeAndContentNote", "scopeAndContent")),
        "record_group": _first(record, ("recordGroup", "recordGroupNumber")),
        "series": _first(record, ("series", "seriesTitle")),
        "parent_naid": _first(record, ("parentNaId", "parentNAID")),
        "use_restrictions": _first(record, ("useRestriction", "useRestrictions")),
        "physical_description": _first(record, ("physicalDescription",)),
    }
    metadata = {key: value for key, value in metadata.items() if value}
    return {"source": source, "metadata": metadata, "raw_record": record}


def fetch_json(url: str, api_key: str, *, timeout: int = 30,
               retries: int = 2) -> dict[str, Any]:
    request = Request(url, headers={
        "Accept": "application/json",
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "User-Agent": USER_AGENT,
    })
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise NaraApiError("expected JSON object response")
            return payload
        except HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(min(2 ** attempt * 3, 20))
                continue
            raise NaraApiError(f"NARA API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            if attempt < retries:
                time.sleep(min(2 ** attempt * 3, 20))
                continue
            raise NaraApiError(f"NARA API request failed: {exc}") from exc
    raise NaraApiError("NARA API request failed after retries")


def search(query: str, api_key: str, *, pages: int = 1, limit: int = 10,
           available_online: bool = False, material_type: str | None = None,
           delay: float = 1.0, fetcher=fetch_json) -> dict[str, Any]:
    if not api_key:
        raise ValueError("NARA API key is required")
    if not 1 <= pages <= 10:
        raise ValueError("pages must be between 1 and 10")
    if delay < 1:
        raise ValueError("delay must be at least 1 second")
    retrieved_at = datetime.now(timezone.utc).isoformat()
    candidates, seen = [], set()
    page_summaries = []
    for page in range(1, pages + 1):
        payload = fetcher(build_search_url(query, page=page, limit=limit,
                                           available_online=available_online,
                                           material_type=material_type), api_key)
        records = extract_records(payload)
        added = 0
        for record in records:
            candidate = normalize_record(record, accessed=retrieved_at[:10])
            if not candidate or candidate["source"]["id"] in seen:
                continue
            seen.add(candidate["source"]["id"])
            candidates.append(candidate)
            added += 1
        page_summaries.append({"page": page, "results_returned": len(records),
                               "candidates_added": added})
        if not records:
            break
        if page < pages:
            time.sleep(delay)
    return {
        "provider_id": PROVIDER_ID, "connector": "nara_catalog_api",
        "connector_version": "0.1.0", "query": query,
        "retrieved_at": retrieved_at,
        "request_policy": {"read_only": True, "human_review_required": True,
                           "automatic_graph_import": False, "media_downloaded": False},
        "pages": page_summaries, "candidate_count": len(candidates),
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--pages", type=int, default=1)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--available-online", action="store_true")
    parser.add_argument("--material-type")
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    key = os.environ.get("NARA_API_KEY")
    try:
        envelope = search(args.query, key or "", pages=args.pages, limit=args.limit,
                          available_online=args.available_online,
                          material_type=args.material_type, delay=args.delay)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
    except (ValueError, NaraApiError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {envelope['candidate_count']} review candidates to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
