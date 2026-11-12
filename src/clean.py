"""Cleaning rules: deduplicate, keep real apartments, drop bad records."""
from __future__ import annotations

import pandas as pd

APARTMENT_TYPES = {"Trilocale", "Appartamento", "Attico", "Mansarda", "Loft"}
MIN_PLAUSIBLE_PRICE = 20_000  # below this the "price" is a typo or a €/m² figure


def clean(records: list[dict], max_price: int) -> pd.DataFrame:
    df = pd.DataFrame(records).drop_duplicates(subset="id")
    df = df[df["typology"].isin(APARTMENT_TYPES)]          # no villas, buildings, projects
    df = df[df["contract"] == "sale"]                       # no auctions
    df = df[df["price_eur"].between(MIN_PLAUSIBLE_PRICE, max_price)]
    df = df[df["surface_m2"].notna()]
    df["surface_m2"] = df["surface_m2"].astype(int)
    df["price_per_m2"] = (df["price_eur"] / df["surface_m2"]).round().astype(int)
    return df.sort_values(["price_eur", "id"]).reset_index(drop=True)


def anonymize(df: pd.DataFrame) -> pd.DataFrame:
    """Public sample: keep the zone, drop street address, listing id and URL."""
    return df.drop(columns=["id", "title", "address", "url"])
