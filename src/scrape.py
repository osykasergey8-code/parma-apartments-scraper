"""Collect 3-room apartments for sale from immobiliare.it and export to Excel/CSV.

Usage:
    python -m src.scrape --city parma --max-price 250000 --out data/listings

The site blocks plain HTTP clients, so pages are loaded in a real browser
(Playwright). Requests are paced to stay polite.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from .clean import anonymize, clean
from .parser import parse_page

BASE = "https://www.immobiliare.it/vendita-trilocali/{city}/?prezzoMassimo={max_price}"
DELAY_SECONDS = 1.5


def collect(city: str, max_price: int, headless: bool = False) -> list[dict]:
    records: list[dict] = []
    url = BASE.format(city=city, max_price=max_price)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded")
        first, max_pages = parse_page(page.content())
        records.extend(first)
        for number in range(2, max_pages + 1):
            time.sleep(DELAY_SECONDS)
            page.goto(f"{url}&pag={number}", wait_until="domcontentloaded")
            rows, _ = parse_page(page.content())
            records.extend(rows)
            print(f"page {number}/{max_pages}: {len(records)} listings")
        browser.close()
    return records


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--city", default="parma")
    ap.add_argument("--max-price", type=int, default=250_000)
    ap.add_argument("--out", default="data/listings")
    ap.add_argument("--headless", action="store_true")
    args = ap.parse_args()

    df = clean(collect(args.city, args.max_price, args.headless), args.max_price)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(out.with_suffix(".xlsx"), index=False)
    anonymize(df).to_csv(out.with_name(out.name + "_sample.csv"), index=False)
    print(f"saved {len(df)} listings -> {out.with_suffix('.xlsx')}")


if __name__ == "__main__":
    main()
