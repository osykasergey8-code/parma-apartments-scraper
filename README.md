# Parma Apartments Scraper

Collects every 3-room apartment for sale in Parma (Italy) under a price cap from
immobiliare.it and delivers a clean, deduplicated Excel table that is ready to
filter and compare.

![Cover](docs/images/01_cover.png)

## Result

| Metric | Value |
|---|---|
| Clean listings | 360 (from 387 raw search results) |
| Fields per listing | 12 |
| Listings with surface (m²) | 360 / 360 |
| Listings with floor | 356 / 360 |
| Median asking price | €189,000 |
| Median size | 90 m² |
| Median price per m² | €2,111 |

Data snapshot: November 2026.

![Table preview](docs/images/02_table_preview.png)
![Market insights](docs/images/03_market_insights.png)

## How it works

1. **Collect** – search pages are opened in a real browser (Playwright) with a
   pause between requests. The site blocks plain HTTP clients.
2. **Parse** – each page embeds its results as JSON in a `__NEXT_DATA__` script
   tag, so fields are read from structured data instead of fragile CSS selectors.
3. **Clean** – explicit rules in [`src/clean.py`](src/clean.py): drop duplicates,
   auctions, non-apartments (villas, whole buildings, development projects) and
   records whose price is implausible (for example a €/m² figure typed as the price).
4. **Deliver** – Excel file sorted by price, plus an anonymized CSV sample.

![Process](docs/images/04_process.png)

## Output columns

`typology`, `address`, `zone`, `price_eur`, `surface_m2`, `price_per_m2`,
`rooms`, `bathrooms`, `floor`, `elevator`, `condition`, `url`

## Usage

```bash
pip install -r requirements.txt
playwright install chromium
python -m src.scrape --city parma --max-price 250000 --out data/listings
pytest
```

## Sample data and privacy

[`data/parma_trilocali_sample.csv`](data/parma_trilocali_sample.csv) contains the
360 cleaned listings **without** street addresses, listing IDs or links; only the
city zone is kept. The full table was delivered privately to the client.

## Notes

- Built for a one-off market research request. The site's terms of use may restrict
  automated collection: check them before running it, keep the request rate low,
  and do not republish listing content.
- Floor codes follow the portal: `T` ground floor, `R` raised ground floor,
  `S` basement level, numbers are upper floors.

## Author

Sergey Osyka – data extraction and web scraping.

Hire me on Upwork: [Python Web Scraping | Google Maps Leads & Price Monitoring](https://www.upwork.com/freelancers/~01cb8a46a01133c6f8)
