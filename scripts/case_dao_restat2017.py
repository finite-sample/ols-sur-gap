"""Reproduce Dao, Furceri, & Loungani (2017, REStat) SUR vs OLS.

Article DOI: 10.1162/rest_a_00642
Dataverse DOI: 10.7910/DVN/ZVWOCH

Checks:
  1. Rep_Figure4.do: 3-equation labor adjustment system (`relempgr`, `le`, `lp`)
     with identical regressors -> SUR equals OLS identically.
  2. Rep_Tables.do Table 2 RFIV overidentification system: adds `dtdmigrate_new`
     with different regressors (year FEs, lagged migration), causing listwise
     deletion of 51 state-years (1071 -> 1020) and shifting the migration
     impact coefficient by -58% (0.0318 -> 0.0134).
"""

from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.system import SUR

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "cases" / "_work" / "dao_restat"
DATA_PATH = WORK / "statedat.dta"
DATA_URL = "https://dataverse.harvard.edu/api/access/datafile/2863518"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(DATA_URL, DATA_PATH)
    df = pd.read_stata(DATA_PATH, convert_categoricals=False)
    df = df.sort_values(["id", "year"]).copy()
    df["imix_avg"] = df.groupby("year")["imix2_i"].transform("mean")
    df["imix_rel"] = df["imix2_i"] - df["imix_avg"]
    for c in [
        "imix_rel",
        "relempgr",
        "le",
        "lp",
        "imix2_i",
        "dtdmigrate_new",
    ]:
        df[f"L1_{c}"] = df.groupby("id")[c].shift(1)
        df[f"L2_{c}"] = df.groupby("id")[c].shift(2)
    return df


def main() -> None:
    df = load_data()

    # 1. Rep_Figure4.do: identical regressors across 3 equations
    x_fig4 = [
        "imix_rel",
        "L1_imix_rel",
        "L2_imix_rel",
        "L1_relempgr",
        "L2_relempgr",
        "L1_le",
        "L2_le",
        "L1_lp",
        "L2_lp",
    ]
    cc4 = df[["relempgr", "le", "lp"] + x_fig4 + ["id"]].dropna()
    X4 = sm.add_constant(
        pd.get_dummies(
            cc4[x_fig4 + ["id"]], columns=["id"], drop_first=True, dtype=float
        )
    )
    eqs4 = {y: {"dependent": cc4[y], "exog": X4} for y in ["relempgr", "le", "lp"]}
    mod4 = SUR(eqs4)
    ols4 = mod4.fit(method="ols", cov_type="unadjusted", debiased=False)
    sur4 = mod4.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=False)
    print(f"=== Figure 4 (identical regressors, N={len(cc4)}) ===")
    print("Residual corr:\n", sur4.resids.corr().round(3).to_string())
    print(f"max|b_sur - b_ols| = {np.max(np.abs(sur4.params - ols4.params)):.2e}")
    print(
        f"max|se_sur - se_ols| = "
        f"{np.max(np.abs(sur4.std_errors - ols4.std_errors)):.2e}"
    )

    # 2. Rep_Tables.do Table 2 RFIV overid system (1990-2011)
    sub = df.loc[(df["year"] >= 1990) & (df["year"] <= 2011)]
    x1 = [
        "imix2_i",
        "L1_imix2_i",
        "L2_imix2_i",
        "L1_relempgr",
        "L2_relempgr",
        "L1_le",
        "L2_le",
        "L1_lp",
        "L2_lp",
    ]
    x2 = ["L1_dtdmigrate_new", "imix2_i", "L1_imix2_i", "L2_imix2_i"]
    print("\n=== Table 2 RFIV overid system (1990-2011) ===")
    for y, xs in [
        ("relempgr", x1),
        ("le", x1),
        ("lp", x1),
        ("dtdmigrate_new", x2),
    ]:
        n_own = sub[[y] + xs + ["id", "year"]].dropna().shape[0]
        print(f"  Own-sample N ({y:14s}): {n_own}")

    cc2 = sub[
        ["relempgr", "le", "lp", "dtdmigrate_new"]
        + list(dict.fromkeys(x1 + x2))
        + ["id", "year"]
    ].dropna()
    print(f"  Common-sample N (sureg)       : {len(cc2)}")
    X1 = sm.add_constant(
        pd.get_dummies(cc2[x1 + ["id"]], columns=["id"], drop_first=True, dtype=float)
    )
    X2 = sm.add_constant(
        pd.get_dummies(
            cc2[x2 + ["id", "year"]],
            columns=["id", "year"],
            drop_first=True,
            dtype=float,
        )
    )
    eqs2 = {
        "relempgr": {"dependent": cc2["relempgr"], "exog": X1},
        "le": {"dependent": cc2["le"], "exog": X1},
        "lp": {"dependent": cc2["lp"], "exog": X1},
        "dtdmigrate_new": {"dependent": cc2["dtdmigrate_new"], "exog": X2},
    }
    mod2 = SUR(eqs2)
    ols2 = mod2.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur2 = mod2.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    keys = [
        "relempgr_imix2_i",
        "le_imix2_i",
        "lp_imix2_i",
        "dtdmigrate_new_imix2_i",
    ]
    comp = pd.DataFrame(
        {
            "b_ols": ols2.params[keys],
            "b_sur": sur2.params[keys],
            "diff": (sur2.params - ols2.params)[keys],
            "se_ols": ols2.std_errors[keys],
            "se_sur": sur2.std_errors[keys],
            "se_ratio": (sur2.std_errors / ols2.std_errors)[keys],
        }
    )
    print("\nTable 2 residual correlation matrix:")
    print(sur2.resids.corr().round(3).to_string())
    print("\nImpact of imix2_i (debiased SEs):")
    print(comp.round(4).to_string())


if __name__ == "__main__":
    main()
