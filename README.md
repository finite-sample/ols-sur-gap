# When OLS and SUR Disagree

Seemingly unrelated regressions (SUR) estimates a system of linear equations jointly to exploit correlated errors across equations. In textbook settings with different regressors and correlated shocks, SUR improves precision over equation-by-equation ordinary least squares (OLS). In practice, however, OLS and SUR often diverge for reasons that have nothing to do with efficiency: silent listwise deletion across equations, software degrees-of-freedom defaults, overfitting a large error covariance matrix in small panels, or specification errors.

This repository brings together the econometric theory, a benchmark on Zellner's (1962) Grunfeld investment data, and empirical audits of published papers across political science, economics, finance, and health.

## What's Inside

- **Research note** — [`ms/ols_sur_gap.tex`](ms/ols_sur_gap.tex): LaTeX manuscript integrating the theory, Grunfeld benchmark, Dataverse replication audits, and five-step diagnostic protocol (`make paper` builds the PDF and generated exhibits in `ms/generated/`).
- **Essay** — [`essay/essay.md`](essay/essay.md): A standalone guide to how SUR works, when it must match OLS, when it rightly diverges, and how to diagnose an unexpected gap.
- **Grunfeld benchmark** — [`scripts/grunfeld_cases.py`](scripts/grunfeld_cases.py) and [`tabs/grunfeld_cases.csv`](tabs/grunfeld_cases.csv): Side-by-side OLS and SUR estimates on Zellner's (1962) General Electric and Westinghouse investment series across distinct, identical, and nested regressor sets.
- **Replication studies** — [`cases/README.md`](cases/README.md): Re-estimations of five published papers using their public Harvard Dataverse replication packages, separating sample-composition shifts and degrees-of-freedom conventions from genuine SUR efficiency gains:
  - [`scripts/case_alexseev_pop2024.py`](scripts/case_alexseev_pop2024.py) — Alexseev & Dembitskyi (2024), *Perspectives on Politics*
  - [`scripts/case_magni_apsr2018.py`](scripts/case_magni_apsr2018.py) — Magni & Reynolds (2018), *American Political Science Review*
  - [`scripts/case_philips_ajps2016.py`](scripts/case_philips_ajps2016.py) — Philips, Rutherford, & Whitten (2016), *American Journal of Political Science*
  - [`scripts/case_dao_restat2017.py`](scripts/case_dao_restat2017.py) — Dao, Furceri, & Loungani (2017), *Review of Economics and Statistics*
  - [`scripts/case_ryan_ajps2017.py`](scripts/case_ryan_ajps2017.py) — Ryan (2017), *American Journal of Political Science*
- **Published table and claims audit** — [`cases/text_claims.md`](cases/text_claims.md): Seven open-access papers with internal inconsistencies between their reported tables and SUR or panel FGLS theory, paired with four clean control cases and rendered page excerpts in [`cases/evidence/`](cases/evidence/).
- **Literature review** — [`lit/review.md`](lit/review.md) and [`lit/refs.bib`](lit/refs.bib): A survey of the foundational results on OLS–SUR equivalence, finite-sample behavior, panel FGLS overconfidence, and cross-equation restrictions.

## Reproducing the Results

Install dependencies with [uv](https://docs.astral.sh/uv/) and run the Grunfeld benchmark:

```bash
uv sync
make analysis
```

To reproduce any of the five Dataverse replication cases, run its script directly—for example:

```bash
uv run python scripts/case_alexseev_pop2024.py
```

Each script fetches its public replication files automatically and prints the side-by-side OLS and SUR comparison.
