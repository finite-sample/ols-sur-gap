"""Screen the 27 census candidates against Harvard Dataverse replication code.

For each row in tabs/census_candidates.csv:
  1. Resolves the Harvard Dataverse dataset persistent ID (if not already known).
  2. Lists files in the dataset and downloads small code files (.do, .R, .r, .py)
     into memory to scan for linear SUR commands (sureg, systemfit, dynsimpie,
     suest, mvreg).
     A match is a lead for manual review. The screen checks at most 25 files
     and cannot rule out SUR elsewhere in the archive.
  3. Writes the auditable screening log to tabs/census_screened.csv.
"""

import json
import re
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN_CSV = ROOT / "tabs" / "census_candidates.csv"
OUT_CSV = ROOT / "tabs" / "census_screened.csv"

JOURNAL_SUBTREE = {
    "APSR": "apsr",
    "AJPS": "ajps",
    "JOP": "jop",
    "PA": "pan",
}

CODE_EXTS = {".do", ".r", ".py"}
SUR_PATTERNS = {
    "sureg": re.compile(
        r"(?i)^\s*(?:xi:\s*)?(?:qui(?:etly)?\s+)?"
        r"(?:eststo[^:]*:\s*)?(?:estsimp\s+)?sureg\b"
    ),
    "systemfit": re.compile(r"(?i)\bsystemfit\s*\("),
    "dynsimpie": re.compile(r"(?i)\bdynsimpie\b"),
    "suest": re.compile(r"(?i)\bsuest\b"),
    "mvreg": re.compile(r"(?i)\bmvreg\b"),
}


def fetch_bytes(url: str, timeout: int = 25) -> bytes:
    req = Request(url, headers={"User-Agent": "ols-sur-gap-screen/0.1 (research)"})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_json(url: str) -> dict:
    return json.loads(fetch_bytes(url).decode("utf-8"))


def find_dataverse_pid(journal: str, title: str) -> str:
    # Use clean title words to search inside the journal's official dataverse
    clean = re.sub(r"[^A-Za-z0-9\s]", " ", title)
    words = [w for w in clean.split() if len(w) > 2][:10]
    if not words:
        return ""
    subtree = JOURNAL_SUBTREE.get(journal, "")
    q = " ".join(words)
    for sub in ([subtree, ""] if subtree else [""]):
        params = {"q": q, "type": "dataset", "per_page": 5}
        if sub:
            params["subtree"] = sub
        try:
            data = fetch_json(
                f"https://dataverse.harvard.edu/api/search?{urlencode(params)}"
            )
        except Exception:
            continue
        items = data.get("data", {}).get("items", [])
        target_tokens = {w.lower() for w in words if len(w) > 3}
        for it in items:
            name = it.get("name", "").lower()
            overlap = sum(1 for t in target_tokens if t in name)
            if target_tokens and overlap / len(target_tokens) >= 0.55:
                return it.get("global_id", "")
    return ""


def scan_dataset_code(pid: str) -> tuple[int, int, list[str], str]:
    url = "https://dataverse.harvard.edu/api/datasets/:persistentId/?" + urlencode(
        {"persistentId": pid}
    )
    data = fetch_json(url)
    files = data.get("data", {}).get("latestVersion", {}).get("files", [])
    code_files = []
    for f in files:
        df = f.get("dataFile", {})
        fname = df.get("filename", "")
        size = df.get("filesize", 0)
        ext = Path(fname).suffix.lower()
        if ext in CODE_EXTS and 0 < size <= 500_000 and not f.get("restricted", False):
            code_files.append((df.get("id"), fname))

    n_read = 0
    found_cmds = set()
    first_match = ""
    for fid, fname in code_files[:25]:
        try:
            raw = fetch_bytes(
                f"https://dataverse.harvard.edu/api/access/datafile/{fid}"
            )
            text = raw.decode("utf-8", errors="ignore")
        except Exception:
            continue
        n_read += 1
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("*") or s.startswith("//") or s.startswith("#"):
                continue
            for name, pat in SUR_PATTERNS.items():
                if pat.search(line):
                    found_cmds.add(name)
                    if not first_match and name in ("sureg", "systemfit", "dynsimpie"):
                        first_match = f"{fname}: {s[:110]}"
        time.sleep(0.08)
    return len(code_files), n_read, sorted(found_cmds), first_match


def main() -> None:
    df = pd.read_csv(IN_CSV).fillna("")
    out_rows = []
    for idx, r in df.iterrows():
        j, yr, title = r["journal"], r["year"], r["title"]
        pid = r["dataverse_doi"]
        if not pid and title.lower() != "corrigendum":
            pid = find_dataverse_pid(j, title)
            time.sleep(0.1)

        n_read = 0
        if title.lower() == "corrigendum":
            status, n_code, cmds, match = "exclude_corrigendum", 0, [], ""
        elif not pid:
            status, n_code, cmds, match = "no_dataverse_found", 0, [], ""
        else:
            try:
                n_code, n_read, cmds, match = scan_dataset_code(pid)
            except Exception as exc:
                status, n_code, cmds, match = f"api_error:{exc}", 0, [], ""
            else:
                if any(c in cmds for c in ("sureg", "systemfit", "dynsimpie")):
                    status = "include_sur"
                elif "suest" in cmds:
                    status = "suest_only"
                elif not n_code:
                    status = "no_eligible_code"
                elif n_read < n_code:
                    status = "incomplete_scan"
                else:
                    status = "no_sur_match"

        print(f"[{idx:2d}] {j:4s} {yr} | {status:19s} | {pid:22s} | {title[:55]}")
        out_rows.append(
            {
                "journal": j,
                "year": yr,
                "title": title,
                "article_doi": r["article_doi"],
                "dataverse_doi": pid,
                "sources": r["sources"],
                "n_code_files": n_code,
                "n_files_read": n_read,
                "sur_cmds": "; ".join(cmds),
                "sample_match": match,
                "status": status,
            }
        )

    out_df = pd.DataFrame(out_rows)
    out_df.to_csv(OUT_CSV, index=False)
    print(f"\nWrote screened census to {OUT_CSV}")
    print("\nScreening summary:")
    print(out_df["status"].value_counts().to_string())


if __name__ == "__main__":
    main()
