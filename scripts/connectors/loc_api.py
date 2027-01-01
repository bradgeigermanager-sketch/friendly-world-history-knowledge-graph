#!/usr/bin/env python3
"""Read-only Library of Congress JSON API discovery adapter.

Search results are emitted as reviewable candidate envelopes. This script never
writes to the graph's accepted sources, claims, nodes, or edges.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

BASE_URL = "https://www.loc.gov"
PROVIDER_ID = "provider:library-of-congress"
USER_AGENT = "FriendlyWorldHistoryKnowledgeGraph/0.1 (read-only research discovery)"
FORMATS = (
    "all", "audio", "books", "film-and-videos", "legislation",
    "manuscripts", "maps", "newspapers", "photos", "notated-music",
    "web-archives",
)


class LocApiError(RuntimeError):
    """Raised when the LOC API cannot return a usable JSON response."""


def build_search_url(query: str, *, item_format: str = "all",
                     facets: list[str] | None = None, page: int = 1,
                     page_size: int = 25) -> str:
    if not query.strip():
        raise ValueError("query must not be empty")
    if item_format not in FORMATS:
        raise ValueError(f"unsupported format: {item_format}")
    if not 1 <= page <= 100:
        raise ValueError("page must be between 1 and 100")
    if not 1 <= page_size <= 50:
        raise ValueError("page_size must be between 1 and 50")
    endpoint = "/search/" if item_format == "all" else f"/{item_format}/"
    params: list[tuple[str, str]] = [
        ("q", query.strip()), ("fo", "json"), ("c", str(page_size)),
        ("sp", str(page)), ("at", "results,pagination"),
    ]
    clean_facets = []
    for facet in facets or []:
        if not facet.strip() or ":" not in facet:
            raise ValueError(f"facet must use field:value syntax: {facet!r}")
        clean_facets.append(facet.strip())
    if clean_facets:
        params.append(("fa", "|".join(clean_facets)))
    return f"{BASE_URL}{endpoint}?{urlencode(params)}"


def _first_text(value: Any) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        for item in value:
            found = _first_text(item)
            if found:
                return found
    if isinstance(value, dict):
        for key in ("title", "name", "value", "label"):
            found = _first_text(value.get(key))
            if found:
                return found
    return None


def _record_url(record: dict[str, Any]) -> str | None:
    candidate = record.get("id") or record.get("url")
    if isinstance(candidate, str) and candidate.startswith("https://www.loc.gov/"):
        return candidate.split("?")[0]
    return None


def normalize_record(record: dict[str, Any], *, accessed: str) -> dict[str, Any] | None:
    """Create a minimal schema-compatible source candidate plus rich metadata."""
    url = _record_url(record)
    title = _first_text(record.get("title"))
    if not url or not title:
        return None
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
    source = {
        "id": f"source:loc-{digest}",
        "title": title,
        "publisher": "Library of Congress",
        "url": url,
        "source_type": "loc_catalog_record",
        "accessed": accessed,
        "provider_id": PROVIDER_ID,
        "notes": (
            "Unreviewed discovery candidate retrieved from the Library of Congress "
            "JSON API. Inspect the item and its context before citing it as evidence."
        ),
    }
    metadata = {
        "provider_record_id": _first_text(record.get("item_id")) or url.rstrip("/").split("/")[-1],
        "date": _first_text(record.get("date")),
        "dates": record.get("dates"),
        "contributors": record.get("contributor") or record.get("contributors"),
        "creators": record.get("creator") or record.get("creators"),
        "description": _first_text(record.get("description")),
        "subjects": record.get("subject") or record.get("subjects"),
        "language": record.get("language"),
        "original_format": record.get("original_format"),
        "online_format": record.get("online_format"),
        "location": record.get("location"),
        "rights": record.get("rights"),
        "image_url": record.get("image_url"),
        "part_of": record.get("partof") or record.get("part_of"),
    }
    metadata = {key: value for key, value in metadata.items() if value not in (None, "", [], {})}
    return {"source": source, "metadata": metadata, "raw_record": record}


def fetch_json(url: str, *, timeout: int = 30, retries: int = 3) -> dict[str, Any]:
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    })
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                content_type = response.headers.get("Content-Type", "")
                payload = response.read()
            if "json" not in content_type.lower():
                raise LocApiError(f"expected JSON response, received {content_type!r}")
            try:
                decoded = json.loads(payload.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise LocApiError(f"invalid JSON response: {exc}") from exc
            if not isinstance(decoded, dict):
                raise LocApiError("expected a JSON object response")
            return decoded
        except HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(min(2 ** attempt * 3, 30))
                continue
            raise LocApiError(f"LOC API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            if attempt < retries:
                time.sleep(min(2 ** attempt * 3, 30))
                continue
            reason = getattr(exc, "reason", str(exc))
            raise LocApiError(f"LOC API request failed: {reason}") from exc
    raise LocApiError("LOC API request failed after retries")


def fetch_item(item_url: str, *, fetcher=fetch_json) -> dict[str, Any]:
    """Fetch one LOC item/resource record without downloading its media."""
    parsed = urlsplit(item_url)
    if parsed.scheme != "https" or parsed.netloc.lower() not in ("www.loc.gov", "loc.gov"):
        raise ValueError("item URL must be an HTTPS Library of Congress URL")
    if not (parsed.path.startswith("/item/") or parsed.path.startswith("/resource/")):
        raise ValueError("item URL path must begin with /item/ or /resource/")
    request_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "fo=json", ""))
    payload = fetcher(request_url)
    item = payload.get("item")
    if not isinstance(item, dict):
        item = payload
    item = dict(item)
    item.setdefault("id", urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", "")))
    retrieved_at = datetime.now(timezone.utc).isoformat()
    candidate = normalize_record(item, accessed=retrieved_at[:10])
    return {
        "provider_id": PROVIDER_ID,
        "connector": "loc_api",
        "connector_version": "0.1.0",
        "retrieval_type": "single_item",
        "request_url": request_url,
        "retrieved_at": retrieved_at,
        "request_policy": {
            "read_only": True,
            "human_review_required": True,
            "automatic_graph_import": False,
            "media_downloaded": False,
        },
        "candidate_count": 1 if candidate else 0,
        "candidates": [candidate] if candidate else [],
        "raw_response": payload,
    }


def search(query: str, *, item_format: str = "all",
           facets: list[str] | None = None, pages: int = 1,
           page_size: int = 25, delay: float = 3.1,
           fetcher=fetch_json) -> dict[str, Any]:
    if not 1 <= pages <= 10:
        raise ValueError("pages must be between 1 and 10")
    if delay < 3:
        raise ValueError("delay must be at least 3 seconds to respect the documented 20 requests/minute limit")
    retrieved_at = datetime.now(timezone.utc).isoformat()
    candidates: list[dict[str, Any]] = []
    page_summaries: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for page in range(1, pages + 1):
        url = build_search_url(query, item_format=item_format, facets=facets,
                               page=page, page_size=page_size)
        payload = fetcher(url)
        results = payload.get("results")
        if not isinstance(results, list):
            raise LocApiError("LOC response did not contain a results array")
        added = 0
        for record in results:
            if not isinstance(record, dict):
                continue
            candidate = normalize_record(record, accessed=retrieved_at[:10])
            if not candidate:
                continue
            item_url = candidate["source"]["url"]
            if item_url in seen_urls:
                continue
            seen_urls.add(item_url)
            candidates.append(candidate)
            added += 1
        pagination = payload.get("pagination") or {}
        page_summaries.append({
            "page": page,
            "results_returned": len(results),
            "candidates_added": added,
            "total": pagination.get("total"),
            "total_pages": pagination.get("total_pages"),
        })
        if not results or (pagination.get("total_pages") is not None
                           and page >= int(pagination["total_pages"])):
            break
        if page < pages:
            time.sleep(delay)
    return {
        "provider_id": PROVIDER_ID,
        "connector": "loc_api",
        "connector_version": "0.1.0",
        "query": query,
        "format": item_format,
        "facets": facets or [],
        "retrieved_at": retrieved_at,
        "request_policy": {
            "read_only": True,
            "minimum_inter_request_delay_seconds": 3,
            "human_review_required": True,
            "automatic_graph_import": False,
        },
        "pages": page_summaries,
        "candidate_count": len(candidates),
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="historical topic or keyword query")
    parser.add_argument("--item-url", help="retrieve one LOC /item/ or /resource/ JSON record")
    parser.add_argument("--format", dest="item_format", choices=FORMATS, default="all")
    parser.add_argument("--facet", action="append", default=[], help="LOC facet in field:value form; repeatable")
    parser.add_argument("--pages", type=int, default=1, help="number of pages (1-10)")
    parser.add_argument("--page-size", type=int, default=25, help="results per page (1-50)")
    parser.add_argument("--delay", type=float, default=3.1, help="seconds between requests (minimum 3)")
    parser.add_argument("--output", type=Path, required=True, help="write candidate envelope to this JSON file")
    args = parser.parse_args(argv)
    if bool(args.query) == bool(args.item_url):
        parser.error("provide exactly one positional query or --item-url")
    try:
        if args.item_url:
            envelope = fetch_item(args.item_url)
        else:
            envelope = search(args.query, item_format=args.item_format,
                              facets=args.facet, pages=args.pages,
                              page_size=args.page_size, delay=args.delay)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
    except (ValueError, LocApiError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {envelope['candidate_count']} review candidates to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
