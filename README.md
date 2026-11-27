# When OLS and SUR Disagree

Theory, a verified literature review, and published empirical cases where the
gap between equation-by-equation ordinary least squares (OLS) and seemingly
unrelated regressions (SUR) reveals an error or an inconsistency with the
authors' stated assumptions.

## Contents

- **Revised essay:** [`essay/essay.md`](essay/essay.md) — corrected version of
  the [May 2024 Gojiberries post](https://www.gojiberries.io/when-ols-and-sur-disagree/),
  anchored to Zellner's (1962) Grunfeld investment data
  ([`scripts/grunfeld_cases.py`](scripts/grunfeld_cases.py),
  [`tabs/grunfeld_cases.csv`](tabs/grunfeld_cases.csv)).
- **Literature review:** [`lit/review.md`](lit/review.md) and verified BibTeX
  [`lit/refs.bib`](lit/refs.bib) — covers Zellner (1962), Telser (1964),
  Kruskal (1968), Revankar (1974), Dwivedi & Srivastava (1978), Kakwani (1967),
  Kmenta & Gilbert (1968), Oberhofer & Kmenta (1974), Parks (1967),
  Beck & Katz (1995), Reed & Ye (2011), Schmidt (1977), Conniffe (1985),
  Hausman (1978), Barten (1969), Deaton & Muellbauer (1980),
  Gibbons, Ross & Shanken (1989), and Weesie (1999).
- **Reproduced replication cases:** [`cases/README.md`](cases/README.md) — 5
  published papers re-estimated from public Harvard Dataverse packages
  ([`scripts/case_alexseev_pop2024.py`](scripts/case_alexseev_pop2024.py),
  [`scripts/case_magni_apsr2018.py`](scripts/case_magni_apsr2018.py),
  [`scripts/case_philips_ajps2016.py`](scripts/case_philips_ajps2016.py),
  [`scripts/case_dao_restat2017.py`](scripts/case_dao_restat2017.py),
  [`scripts/case_ryan_ajps2017.py`](scripts/case_ryan_ajps2017.py)).
- **Text and table audit:** [`cases/text_claims.md`](cases/text_claims.md) — 7
  published open-access papers with internal text/table inconsistencies and 4
  clean control cases, with rendered PDF evidence pages in
  [`cases/evidence/`](cases/evidence/).

## Reproduce

```bash
uv sync
make analysis   # runs Grunfeld benchmark (writes tabs/grunfeld_cases.csv)
make lint       # black, isort, flake8
```

Each replication script under `scripts/case_*.py` downloads its public
Dataverse files into `cases/_work/` (gitignored) and prints the side-by-side
OLS vs. SUR comparison.
