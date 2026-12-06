"""Reproduce Ryan (2017, AJPS) SUR vs OLS (checked-and-fine benchmark).

Article DOI: 10.1111/ajps.12248
Dataverse DOI: 10.7910/DVN/QUHIIE

Replicates the 5-issue unconstrained `sureg` model on MTurk Study A from
`analyses-si.do`. Regressors are issue-specific, listwise deletion drops only
1 respondent (413 -> 412), and SUR yields a modest 1.6%-4.4% SE reduction
with minimal coefficient movement.
"""

from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
import statsmodels.api as sm
from linearmodels.system import SUR

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "cases" / "_work" / "ryan_ajps"
DATA_PATH = WORK / "mturka_working.dta"
DATA_URL = "https://dataverse.harvard.edu/api/access/datafile/2732309?format=original"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(DATA_URL, DATA_PATH)
    return pd.read_stata(DATA_PATH, convert_categoricals=False)


def main() -> None:
    df = load_data()
    wide = df[["idno", "imp", "comp", "extfold", "relev", "smor", "issuetag2"]].pivot(
        index="idno", columns="issuetag2"
    )
    wide.columns = [f"{a}{b}" for a, b in wide.columns]

    issues = ["cb", "ss", "gm", "sc", "af"]
    print("=== Own-sample N per issue ===")
    for iss in issues:
        cols = [f"{v}{iss}" for v in ("comp", "extfold", "imp", "relev", "smor")]
        print(f"  {iss}: {wide[cols].dropna().shape[0]}")

    all_cols = [
        f"{v}{iss}"
        for iss in issues
        for v in ("comp", "extfold", "imp", "relev", "smor")
    ]
    cc = wide[all_cols].dropna()
    print(f"Common sample N (sureg): {len(cc)} (out of {len(wide)} respondents)")

    eqs = {
        iss: {
            "dependent": cc[f"comp{iss}"],
            "exog": sm.add_constant(
                cc[[f"extfold{iss}", f"imp{iss}", f"relev{iss}", f"smor{iss}"]]
            ),
        }
        for iss in issues
    }
    mod = SUR(eqs)
    ols = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    sur_it = mod.fit(method="gls", cov_type="unadjusted", iterate=True, debiased=True)
    print("\nResidual correlation matrix:")
    print(sur.resids.corr().round(3).to_string())
    print(
        f"Max |b_sur_iterated - b_sur_2step| = "
        f"{(sur_it.params - sur.params).abs().max():.6f}"
    )

    smor_idx = [f"{iss}_smor{iss}" for iss in issues]
    comp = pd.DataFrame(
        {
            "b_ols": ols.params[smor_idx],
            "b_sur": sur.params[smor_idx],
            "diff": (sur.params - ols.params)[smor_idx],
            "se_ols": ols.std_errors[smor_idx],
            "se_sur": sur.std_errors[smor_idx],
            "se_ratio": (sur.std_errors / ols.std_errors)[smor_idx],
        }
    )
    print("\nMoral conviction (smor) coefficients (debiased SEs):")
    print(comp.round(4).to_string())


if __name__ == "__main__":
    main()
