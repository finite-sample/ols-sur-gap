"""Reproduce Alexseev & Dembitskyi (2024, Perspectives on Politics) SUR vs OLS.

Article DOI: 10.1017/S1537592724000422
Dataverse DOI: 10.7910/DVN/GO0VG6

Tests the authors' six 7-equation recursive mediation `sureg` specifications
against (a) common-sample equation-by-equation OLS and (b) own-sample OLS.
"""

from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.system import SUR

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "cases" / "_work" / "ukraine_pop"
DATA_PATH = WORK / "data.dta"
DATA_URL = "https://dataverse.harvard.edu/api/access/datafile/8141156?format=original"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(DATA_URL, DATA_PATH)
    return pd.read_stata(DATA_PATH, convert_categoricals=False)


def main() -> None:
    df = load_data()
    meds_donbas = [
        "EDUnorm",
        "INCOMEnorm",
        "AGEnorm",
        "RURAL",
        "SOME_UKR",
        "PoP_FEMALE",
    ]
    meds_other = [
        "EDUnorm",
        "INCOMEnorm",
        "AGEnorm",
        "RURAL",
        "FAMLANG_UKR",
        "PoP_FEMALE",
    ]
    specs = [
        (
            "Donbas 2017 RUSAGGR",
            (df["DONBAS"] == 1) & (df["YEAR"] == 2017),
            "RUSAGGR",
            meds_donbas,
        ),
        (
            "Donbas 2017 PRIDEnorm",
            (df["DONBAS"] == 1) & (df["YEAR"] == 2017),
            "PRIDEnorm",
            meds_donbas,
        ),
        (
            "Non-Donbas 2017 RUSAGGR",
            (df["DONBAS"] == 0) & (df["YEAR"] == 2017),
            "RUSAGGR",
            meds_other,
        ),
        (
            "Non-Donbas 2017 PRIDEnorm",
            (df["DONBAS"] == 0) & (df["YEAR"] == 2017),
            "PRIDEnorm",
            meds_other,
        ),
        (
            "Non-Donbas 2018 RUSAGGR",
            (df["DONBAS"] == 0) & (df["YEAR"] == 2018) & (df["ATO2018"] == 0),
            "RUSAGGR",
            meds_other,
        ),
        (
            "Non-Donbas 2018 PRIDEnorm",
            (df["DONBAS"] == 0) & (df["YEAR"] == 2018) & (df["ATO2018"] == 0),
            "PRIDEnorm",
            meds_other,
        ),
    ]

    print("=== Summary across all 6 sureg systems ===")
    for name, mask, xvar, meds in specs:
        sub = df.loc[mask]
        cc = sub[meds + ["DEMnorm", xvar]].dropna()
        eqs = {
            m: {"dependent": cc[m], "exog": sm.add_constant(cc[[xvar]])} for m in meds
        }
        eqs["DEMnorm"] = {
            "dependent": cc["DEMnorm"],
            "exog": sm.add_constant(cc[meds + [xvar]]),
        }
        mod = SUR(eqs)
        ols_cc = mod.fit(method="ols", cov_type="unadjusted", debiased=False)
        sur = mod.fit(
            method="gls", cov_type="unadjusted", iterate=False, debiased=False
        )
        n_max = max(sub[[m, xvar]].dropna().shape[0] for m in meds)
        max_b = float(np.max(np.abs(sur.params - ols_cc.params)))
        max_se = float(np.max(np.abs(sur.std_errors - ols_cc.std_errors)))
        dropped = n_max - len(cc)
        pct = 100.0 * dropped / n_max
        print(
            f"{name:27s} | N_max_own={n_max:4d} N_sur={len(cc):4d} "
            f"(drop {dropped:3d}, {pct:4.1f}%) | "
            f"max|b_sur-b_ols_cc|={max_b:.2e} max|se_diff|={max_se:.2e}"
        )

    print("\n=== Detail: Donbas 2017 PRIDEnorm (matches Stata log03.smcl) ===")
    sub = df.loc[(df["DONBAS"] == 1) & (df["YEAR"] == 2017)]
    cc = sub[meds_donbas + ["DEMnorm", "PRIDEnorm"]].dropna()
    eqs = {
        m: {"dependent": cc[m], "exog": sm.add_constant(cc[["PRIDEnorm"]])}
        for m in meds_donbas
    }
    eqs["DEMnorm"] = {
        "dependent": cc["DEMnorm"],
        "exog": sm.add_constant(cc[meds_donbas + ["PRIDEnorm"]]),
    }
    sur = SUR(eqs).fit(
        method="gls", cov_type="unadjusted", iterate=False, debiased=False
    )
    rows = []
    for m in meds_donbas:
        d_m = sub[[m, "PRIDEnorm"]].dropna()
        r_own = sm.OLS(d_m[m], sm.add_constant(d_m[["PRIDEnorm"]])).fit()
        rows.append(
            {
                "equation": m,
                "N_own": len(d_m),
                "b_own_ols": r_own.params["PRIDEnorm"],
                "se_own_ols": r_own.bse["PRIDEnorm"],
                "N_sur": len(cc),
                "b_sur": sur.params[f"{m}_PRIDEnorm"],
                "se_sur_N": sur.std_errors[f"{m}_PRIDEnorm"],
            }
        )
    print(pd.DataFrame(rows).set_index("equation").round(5).to_string())


if __name__ == "__main__":
    main()
