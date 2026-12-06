"""Fetch Crossref-verified BibTeX and OpenAlex OA PDF status for census SUR papers.

Reads include_sur rows from tabs/census_screened.csv, queries Crossref for exact
bibliographic metadata and OpenAlex for open-access PDF URLs, and writes:
  tabs/census_papers.csv
  lit/census_refs.bib
"""

import json
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN_CSV = ROOT / "tabs" / "census_screened.csv"
OUT_CSV = ROOT / "tabs" / "census_papers.csv"
OUT_BIB = ROOT / "lit" / "census_refs.bib"


def fetch_json(url: str) -> dict:
    req = Request(url, headers={"User-Agent": "ols-sur-gap-bib/0.1 (research)"})
    with urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def make_bib_key(authors: list[dict], year: str, title: str) -> str:
    fam = (authors[0].get("family", "anon") if authors else "anon").lower()
    fam = re.sub(r"[^a-z]", "", fam)
    words = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", title)]
    stop = {"with", "from", "that", "this", "into", "over", "evidence", "study"}
    kw = next((w for w in words if w not in stop), "paper")
    return f"{fam}{year}{kw}"


def format_bibtex(key: str, meta: dict) -> str:
    authors = meta.get("author", [])
    auth_str = " and ".join(
        f"{a.get('family', '')}, {a.get('given', '')}".strip(", ") for a in authors
    )
    title = (meta.get("title") or [""])[0]
    journal = (meta.get("container-title") or [""])[0]
    issued = (
        meta.get("published-print")
        or meta.get("published-online")
        or meta.get("issued")
        or {}
    )
    parts = issued.get("date-parts", [[""]])[0]
    year = str(parts[0]) if parts else ""
    vol = meta.get("volume", "")
    num = meta.get("issue", "")
    pages = meta.get("page", "")
    doi = meta.get("DOI", "")

    lines = [
        f"@article{{{key},",
        f"  author  = {{{auth_str}}},",
        f"  title   = {{{title}}},",
        f"  journal = {{{journal}}},",
        f"  year    = {{{year}}},",
    ]
    if vol:
        lines.append(f"  volume  = {{{vol}}},")
    if num:
        lines.append(f"  number  = {{{num}}},")
    if pages:
        lines.append(f"  pages   = {{{pages.replace('-', '--')}}},")
    if doi:
        lines.append(f"  doi     = {{{doi}}}")
    lines.append("}")
    return "\n".join(lines)


def main() -> None:
    df = pd.read_csv(IN_CSV).fillna("")
    inc = df[df["status"] == "include_sur"].copy()
    records = []
    bib_entries = []

    for _, r in inc.iterrows():
        doi = r["article_doi"].strip()
        if not doi and "10.7910/DVN/G08D9T" in r["dataverse_doi"]:
            doi = "10.1093/pan/10.1.66"
        if not doi:
            continue
        cr = fetch_json(f"https://api.crossref.org/works/{doi}")["message"]
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{doi}")
        oa_info = oa.get("open_access") or {}
        pdf_url = oa_info.get("oa_url") or ""
        is_oa = bool(oa_info.get("is_oa", False))

        authors = cr.get("author", [])
        issued = (
            cr.get("published-print")
            or cr.get("published-online")
            or cr.get("issued")
            or {}
        )
        year = str(issued.get("date-parts", [[""]])[0][0])
        title = (cr.get("title") or [r["title"]])[0]
        journal = (cr.get("container-title") or [r["journal"]])[0]
        key = make_bib_key(authors, year, title)
        bib_entries.append(format_bibtex(key, cr))

        first_auth = authors[0].get("family", "") if authors else ""
        records.append(
            {
                "bib_key": key,
                "first_author": first_auth,
                "year": year,
                "journal": journal,
                "volume": cr.get("volume", ""),
                "issue": cr.get("issue", ""),
                "pages": cr.get("page", ""),
                "article_doi": doi,
                "dataverse_doi": r["dataverse_doi"],
                "is_oa": is_oa,
                "oa_url": pdf_url,
                "title": title,
            }
        )
        time.sleep(0.15)

    out_df = pd.DataFrame(records).sort_values(["journal", "year", "first_author"])
    out_df.to_csv(OUT_CSV, index=False)
    OUT_BIB.write_text("\n\n".join(bib_entries) + "\n")
    print(f"Wrote {len(out_df)} verified citations to {OUT_CSV} and {OUT_BIB}\n")
    print(
        out_df[
            ["bib_key", "year", "journal", "article_doi", "is_oa", "oa_url"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
