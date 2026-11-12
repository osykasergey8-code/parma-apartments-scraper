import json

from src.clean import anonymize, clean
from src.parser import parse_page


def _page(results, max_pages=1):
    data = {"props": {"pageProps": {"dehydratedState": {"queries": [
        {"state": {"data": {"results": results, "maxPages": max_pages}}}]}}}}
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></html>'


def _item(id_, price, surface="84 m²", typology="Trilocale", contract="sale"):
    return {
        "realEstate": {
            "id": id_, "title": "Trilocale via Test 1, Zona, Parma", "contract": contract,
            "price": {"value": price},
            "properties": [{
                "surface": surface, "rooms": "3", "bathrooms": "1", "elevator": True,
                "floor": {"abbreviation": "2"}, "ga4Condition": "Buono / Abitabile",
                "typology": {"name": typology},
                "location": {"address": "Via Test", "microzone": "Zona", "city": "Parma"},
            }],
        },
        "seo": {"url": f"https://www.immobiliare.it/annunci/{id_}/"},
    }


def test_parse_page_flattens_listing():
    rows, max_pages = parse_page(_page([_item(1, 165000)], max_pages=16))
    assert max_pages == 16
    assert rows[0]["surface_m2"] == 84
    assert rows[0]["price_per_m2"] == 1964
    assert rows[0]["zone"] == "Zona"


def test_clean_drops_duplicates_auctions_and_bad_prices():
    items = [
        _item(1, 165000), _item(1, 165000),            # duplicate
        _item(2, 2990),                                 # €/m² typed as price
        _item(3, 120000, contract="auction"),
        _item(4, 200000, typology="Villa a schiera"),
        _item(5, 300000),                               # over budget
        _item(6, 110000, surface=None),
    ]
    rows, _ = parse_page(_page(items))
    df = clean(rows, max_price=250000)
    assert df["id"].tolist() == [1]


def test_anonymize_removes_identifying_columns():
    rows, _ = parse_page(_page([_item(1, 165000)]))
    public = anonymize(clean(rows, 250000))
    assert not {"id", "title", "address", "url"} & set(public.columns)
