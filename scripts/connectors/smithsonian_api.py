"""Read-only Smithsonian Open Access API discovery adapter.

Requires a user-supplied API key in SMITHSONIAN_API_KEY. Candidate records are
not automatically imported into the graph or assigned as claim evidence.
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
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

BASE_URL = "https://api.si.edu/openaccess/api/v1.0/search"
PROVIDER_ID = "provider:smithsonian-open-access"
USER_AGENT = "FriendlyWorldHistoryKnowledgeGraph/0.1 (read-only research discovery)"


class SmithsonianApiError(RuntimeError):
    pass


def build_search_url(query: str, *, start: int = 0, rows: int = 10,
                     sort: str = "relevancy", record_type: str = "edanmdm",
                     row_group: str = "objects") -> str:
    if not query.strip():
        raise ValueError("query must not be empty")
    if start < 0 or start > 5000:
        raise ValueError("start must be between 0 and 5000")
    if not 1 <= rows <= 50:
        raise ValueError("rows must be between 1 and 50")
    if sort not in {"relevancy", "id", "newest", "updated", "random"}:
        raise ValueError("unsupported sort value")
    if record_type not in {"edanmdm", "ead_collection", "ead_component", "all"}:
        raise ValueError("unsupported record type")
    if row_group not in {"objects", "archives"}:
        raise ValueError("unsupported row_group")
    params = [
        ("q", query.strip()), ("start", str(start)), ("rows", str(rows)),
        ("sort", sort), ("type", record_type), ("row_group", row_group),
    ]
    return f"{BASE_URL}?{urlencode(params)}"


def _at(record: dict[str, Any], *path: str) -> Any:
    value: Any = record
    for key in path:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def _text(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, list):
        for item in value:
            found = _text(item)
            if found:
                return found
    if isinstance(value, dict):
        for key in ("content", "value", "name", "title"):
            found = _text(value.get(key))
            if found:
                return found
    return None


def extract_records(payload: dict[str, Any]) -> list[dict[str, Any]]:
    response = payload.get("response")
    if isinstance(response, dict) and isinstance(response.get("rows"), list):
        return [row for row in response["rows"] if isinstance(row, dict)]
    return []


def normalize_record(row: dict[str, Any], *, accessed: str) -> dict[str, Any] | None:
    content = row.get("content") if isinstance(row.get("content"), dict) else {}
    descriptive = content.get("descriptiveNonRepeating") or {}
    if not isinstance(descriptive, dict):
        descriptive = {}
    identifier = _text(row.get("id")) or _text(descriptive.get("record_ID"))
    title = _text(_at(content, "freetext", "title")) or _text(row.get("title"))
    title = title or _text(descriptive.get("title"))
    canonical = _text(descriptive.get("guid")) or _text(descriptive.get("record_link"))
    if not identifier or not title or not canonical:
        return None
    parsed = urlsplit(canonical)
    if parsed.scheme == "http" and parsed.netloc.lower() == "n2t.net":
        canonical = urlunsplit(("https", parsed.netloc, parsed.path, parsed.query, parsed.fragment))
    if urlsplit(canonical).scheme != "https":
        return None
    digest = hashlib.sha256(identifier.encode("utf-8")).hexdigest()[:20]
    source = {
        "id": f"source:smithsonian-{digest}",
        "title": title,
        "publisher": "Smithsonian Institution",
        "url": canonical,
        "source_type": "smithsonian_collection_record",
        "accessed": accessed,
        "provider_id": PROVIDER_ID,
        "notes": "Unreviewed Smithsonian Open Access discovery candidate. Verify object record, unit/department, creator, dates, context, and item-level rights.",
    }
    media = content.get("online_media") if isinstance(content.get("online_media"), dict) else {}
    media_items = media.get("media") if isinstance(media.get("media"), list) else []
    metadata = {
        "provider_record_id": identifier,
        "unit_code": _text(descriptive.get("unit_code")),
        "data_source": _text(descriptive.get("data_source")),
        "date": _text(_at(content, "freetext", "date")),
        "name": _text(_at(content, "freetext", "name")),
        "notes": _text(_at(content, "freetext", "notes")),
        "place": _text(_at(content, "freetext", "place")),
        "topic": _text(_at(content, "indexedStructured", "topic")),
        "culture": _text(_at(content, "indexedStructured", "culture")),
        "media_count": len(media_items),
        "media_rights": sorted({str(item.get("usage", "")) for item in media_items
                                if isinstance(item, dict) and item.get("usage")}),
    }
    metadata = {key: value for key, value in metadata.items() if value not in (None, "", [], {})}
    return {"source": source, "metadata": metadata, "raw_record": row}


def fetch_json(url: str, api_key: str, *, timeout: int = 30,
               retries: int = 2) -> dict[str, Any]:
    separator = "&" if "?" in url else "?"
    request = Request(f"{url}{separator}{urlencode({'api_key': api_key})}",
                      headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise SmithsonianApiError("expected JSON object response")
            if payload.get("status") == 403 or payload.get("error"):
                raise SmithsonianApiError("Smithsonian API rejected the request; check key and quota")
            return payload
        except HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(min(2 ** attempt * 2, 20))
                continue
            raise SmithsonianApiError(f"Smithsonian API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            if attempt < retries:
                time.sleep(min(2 ** attempt * 2, 20))
                continue
            raise SmithsonianApiError(f"Smithsonian API request failed: {exc}") from exc
    raise SmithsonianApiError("Smithsonian API request failed after retries")


def search(query: str, api_key: str, *, pages: int = 1, rows: int = 10,
           sort: str = "relevancy", record_type: str = "edanmdm",
           row_group: str = "objects", delay: float = 1.0,
           fetcher=fetch_json) -> dict[str, Any]:
    if not api_key:
        raise ValueError("Smithsonian API key is required")
    if not 1 <= pages <= 10:
        raise ValueError("pages must be between 1 and 10")
    if delay < 1:
        raise ValueError("delay must be at least 1 second")
    retrieved_at = datetime.now(timezone.utc).isoformat()
    candidates, seen, summaries = [], set(), []
    for page in range(pages):
        start = page * rows
        payload = fetcher(build_search_url(query, start=start, rows=rows,
                                           sort=sort, record_type=record_type,
                                           row_group=row_group), api_key)
        records = extract_records(payload)
        added = 0
        for row in records:
            candidate = normalize_record(row, accessed=retrieved_at[:10])
            if not candidate or candidate["source"]["id"] in seen:
                continue
            seen.add(candidate["source"]["id"])
            candidates.append(candidate)
            added += 1
        summaries.append({"page": page + 1, "start": start,
                          "results_returned": len(records), "candidates_added": added})
        if len(records) < rows:
            break
        if page < pages - 1:
            time.sleep(delay)
    return {
        "provider_id": PROVIDER_ID, "connector": "smithsonian_openaccess_api",
        "connector_version": "0.1.0", "query": query, "sort": sort,
        "record_type": record_type, "row_group": row_group,
        "retrieved_at": retrieved_at,
        "request_policy": {"read_only": True, "human_review_required": True,
                           "automatic_graph_import": False, "media_downloaded": False},
        "pages": summaries, "candidate_count": len(candidates),
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--pages", type=int, default=1)
    parser.add_argument("--rows", type=int, default=10)
    parser.add_argument("--sort", default="relevancy",
                        choices=["relevancy", "id", "newest", "updated", "random"])
    parser.add_argument("--type", dest="record_type", default="edanmdm",
                        choices=["edanmdm", "ead_collection", "ead_component", "all"])
    parser.add_argument("--row-group", default="objects", choices=["objects", "archives"])
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    key = os.environ.get("SMITHSONIAN_API_KEY")
    try:
        envelope = search(args.query, key or "", pages=args.pages, rows=args.rows,
                          sort=args.sort, record_type=args.record_type,
                          row_group=args.row_group, delay=args.delay)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
    except (ValueError, SmithsonianApiError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {envelope['candidate_count']} review candidates to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
