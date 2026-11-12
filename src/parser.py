"""Parse immobiliare.it search-result pages into flat listing records.

Every search page embeds its results as JSON inside a
``<script id="__NEXT_DATA__">`` tag, so no fragile CSS selectors are needed.
"""
from __future__ import annotations

import json
import re
from typing import Any

NEXT_DATA_RE = re.compile(
    r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.DOTALL
)


def extract_next_data(html: str) -> dict[str, Any]:
    """Return the search payload (results, maxPages, count) from a page."""
    match = NEXT_DATA_RE.search(html)
    if not match:
        raise ValueError("__NEXT_DATA__ block not found (blocked or layout changed)")
    payload = json.loads(match.group(1))
    queries = payload["props"]["pageProps"]["dehydratedState"]["queries"]
    return queries[0]["state"]["data"]


def _surface_to_int(surface: str | None) -> int | None:
    if not surface:
        return None
    digits = re.sub(r"[^\d]", "", surface.split("m")[0])
    return int(digits) if digits else None


def parse_listing(item: dict[str, Any]) -> dict[str, Any]:
    """Flatten one search result into a single record."""
    estate = item["realEstate"]
    prop = (estate.get("properties") or [{}])[0]
    location = prop.get("location") or {}
    floor = prop.get("floor") or {}
    price = (estate.get("price") or {}).get("value")
    surface = _surface_to_int(prop.get("surface"))
    return {
        "id": estate["id"],
        "title": estate.get("title"),
        "typology": (prop.get("typology") or {}).get("name"),
        "contract": estate.get("contract"),
        "price_eur": price,
        "surface_m2": surface,
        "price_per_m2": round(price / surface) if price and surface else None,
        "rooms": prop.get("rooms"),
        "bathrooms": prop.get("bathrooms"),
        "floor": floor.get("abbreviation"),
        "elevator": prop.get("elevator"),
        "condition": prop.get("ga4Condition"),
        "address": location.get("address"),
        "zone": location.get("microzone") or location.get("city"),
        "url": (item.get("seo") or {}).get("url"),
    }


def parse_page(html: str) -> tuple[list[dict[str, Any]], int]:
    """Return (records, max_pages) for one search-result page."""
    data = extract_next_data(html)
    return [parse_listing(r) for r in data["results"]], int(data["maxPages"])
