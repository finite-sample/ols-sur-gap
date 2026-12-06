"""Principled three-route census of SUR papers in APSR, AJPS, JOP, and PA (2015-2025).

Combines three reproducible, non-cherry-picked search routes:
  1. OpenAlex citation graph (covers paywalled and open-access articles): all works
     in APSR/AJPS/JOP/PA (2015-2025) citing Zellner (1962), Tomz, Tucker, &
     Wittenberg (2002), or Philips, Rutherford, & Whitten (2016).
  2. OpenAlex exact-phrase full-text search: "seemingly unrelated regression",
     "seemingly unrelated regressions", or "sureg".
  3. Harvard Dataverse Search API across the four official journal subtrees
     (apsr, ajps, jop, pan) for SUR terms.

Writes the deduplicated candidate list to tabs/census_candidates.csv.
"""

import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tabs" / "census_candidates.csv"

JOURNALS = {
    "apsr": ("APSR", "0003-0554"),
    "ajps": ("AJPS", "0092-5853"),
    "jop": ("JOP", "0022-3816"),
    "pan": ("PA", "1047-1987"),
}
ISSNS = "|".join(issn for _, issn in JOURNALS.values())
ISSN_TO_J = {issn: jname for jname, issn in JOURNALS.values()}

CITE_SEEDS = [
    ("cite:zellner1962", "W2094514178"),
    ("cite:tomz2002", "W2121688723"),
    ("cite:philips2016", "W1894882682"),
]

OA_PHRASES = [
    ("ft:sur_sg", '"seemingly unrelated regression"'),
    ("ft:sur_pl", '"seemingly unrelated regressions"'),
    ("ft:sureg", "sureg"),
]

DV_QUERIES = ['"seemingly unrelated"', "sureg", "systemfit", "dynsimpie"]


def fetch_json(url: str) -> dict:
    req = Request(url, headers={"User-Agent": "ols-sur-gap-census/0.2 (research)"})
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_oa_work(w: dict, tag: str) -> dict:
    src = (w.get("primary_location") or {}).get("source") or {}
    src_issns = src.get("issn") or []
    jname = next(
        (ISSN_TO_J[i] for i in src_issns if i in ISSN_TO_J),
        src.get("display_name", ""),
    )
    doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
    return {
        "journal": jname,
        "year": str(w.get("publication_year", "")),
        "title": w.get("title", ""),
        "dataverse_doi": "",
        "article_doi": doi,
        "source": tag,
    }


def query_openalex_filter(filter_expr: str, tag: str) -> list[dict]:
    rows = []
    page = 1
    base_filter = (
        f"{filter_expr},primary_location.source.issn:{ISSNS},"
        "from_publication_date:2015-01-01,to_publication_date:2025-12-31"
    )
    while True:
        params = urlencode({"filter": base_filter, "per-page": 100, "page": page})
        data = fetch_json(f"https://api.openalex.org/works?{params}")
        results = data.get("results", [])
        rows.extend(parse_oa_work(w, tag) for w in results)
        if len(results) < 100 or page >= 5:
            break
        page += 1
        time.sleep(0.15)
    return rows


def query_dataverse() -> list[dict]:
    rows = []
    for subtree, (jname, _) in JOURNALS.items():
        for q in DV_QUERIES:
            params = urlencode(
                {"q": q, "subtree": subtree, "type": "dataset", "per_page": 100}
            )
            data = fetch_json(f"https://dataverse.harvard.edu/api/search?{params}")
            for it in data.get("data", {}).get("items", []):
                rows.append(
                    {
                        "journal": jname,
                        "year": it.get("published_at", "")[:4],
                        "title": it.get("name", ""),
                        "dataverse_doi": it.get("global_id", ""),
                        "article_doi": "",
                        "source": f"dv:{q}",
                    }
                )
            time.sleep(0.1)
    return rows


def main() -> None:
    rows = []
    for tag, oid in CITE_SEEDS:
        rows.extend(query_openalex_filter(f"cites:{oid}", tag))
    for tag, phrase in OA_PHRASES:
        rows.extend(query_openalex_filter(f"fulltext.search:{phrase}", tag))
    rows.extend(query_dataverse())

    df = pd.DataFrame(rows)
    df["year_num"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[(df["year_num"] >= 2015) & (df["year_num"] <= 2025)].copy()
    df["key"] = df["article_doi"].where(df["article_doi"] != "", df["dataverse_doi"])
    df["key"] = df["key"].where(df["key"] != "", df["title"].str.lower().str[:80])

    agg = (
        df.groupby("key", as_index=False)
        .agg(
            journal=("journal", "first"),
            year=("year", "first"),
            title=("title", "first"),
            article_doi=("article_doi", lambda s: next((x for x in s if x), "")),
            dataverse_doi=("dataverse_doi", lambda s: next((x for x in s if x), "")),
            sources=("source", lambda s: "; ".join(sorted(set(s)))),
        )
        .drop(columns=["key"])
        .sort_values(["journal", "year", "title"])
        .reset_index(drop=True)
    )
    OUT.parent.mkdir(exist_ok=True)
    agg.to_csv(OUT, index=False)
    print(f"Wrote {len(agg)} unique candidates (2015-2025) to {OUT}\n")
    print(agg["journal"].value_counts().to_string())
    print("\nFull candidate list:")
    print(agg[["journal", "year", "sources", "title"]].to_string(index=True))


if __name__ == "__main__":
    main()
