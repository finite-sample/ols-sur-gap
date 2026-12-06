"""Reproduce Magni & Reynolds (2018, APSR) SUR vs OLS.

Article DOI: 10.1017/S0003055418000102
Dataverse DOI: 10.7910/DVN/CTZNJV

Decomposes the gap between own-sample OLS and the authors' 4-equation
compositional log-ratio `sureg` model (Conservative baseline) into:
  (1) listwise deletion from the Green Party missing in 31 of 532 districts,
  (2) genuine SUR weighting from cross-equation error correlation.
"""

from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import pyreadstat
import statsmodels.api as sm
from linearmodels.system import SUR

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "cases" / "_work" / "magni_apsr"
DATA_PATH = WORK / "data.dta"
DATA_URL = "https://dataverse.harvard.edu/api/access/datafile/3092607?format=original"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(DATA_URL, DATA_PATH)
    # Dataverse file is Stata format 110 (written by R), which pandas rejects.
    df, _ = pyreadstat.read_dta(str(DATA_PATH))
    return df


def main() -> None:
    df = load_data()
    parties = ["lab", "lib", "ukip", "gre"]
    derived = {"Depriv_real": 100.0 - df["Deprivation"]}
    for p in parties:
        derived[f"y{p}"] = np.log(df[f"Votes_perc_{p}"] / df["Votes_perc_con"])
        derived[f"y_{p}_con2010"] = (
            df[f"X2010_Vote_perc_{p}"] / df["X2010_Vote_perc_con"]
        )
    df = pd.concat([df, pd.DataFrame(derived, index=df.index)], axis=1)

    common = [
        "Urban",
        "Depriv_real",
        "white_const",
        "Muslim",
        "Ukborn",
        "SSM_const",
        "region_partyvote_15_10_con",
    ]
    eq_vars = {}
    for p in parties:
        xs = (
            [
                f"Incumbent_{p}_con",
                f"LGB_{p}_con",
                f"Female_{p}_con",
                f"BME_{p}_con",
            ]
            + common
            + [f"y_{p}_con2010", f"region_partyvote_15_10_{p}"]
        )
        eq_vars[p] = (f"y{p}", xs)

    all_cols = list(dict.fromkeys([c for y, xs in eq_vars.values() for c in [y] + xs]))
    cc = df[all_cols].replace([np.inf, -np.inf], np.nan).dropna()

    eqs = {
        p: {"dependent": cc[y], "exog": sm.add_constant(cc[xs])}
        for p, (y, xs) in eq_vars.items()
    }
    mod = SUR(eqs)
    ols_cc = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur_dfk = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    sur_n = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=False)

    print("=== Residual correlation matrix (N_cc =", len(cc), ") ===")
    print(sur_n.resids.corr().round(3).to_string())

    rows = []
    for p, (y, xs) in eq_vars.items():
        sub = df[[y] + xs].replace([np.inf, -np.inf], np.nan).dropna()
        r_own = sm.OLS(sub[y], sm.add_constant(sub[xs])).fit()
        v = f"LGB_{p}_con"
        k = f"{p}_{v}"
        rows.append(
            {
                "party": p,
                "N_own": len(sub),
                "N_cc": len(cc),
                "b_own_ols": r_own.params[v],
                "se_own_ols": r_own.bse[v],
                "b_cc_ols": ols_cc.params[k],
                "se_cc_ols": ols_cc.std_errors[k],
                "b_sur": sur_dfk.params[k],
                "se_sur_dfk": sur_dfk.std_errors[k],
                "se_sur_N": sur_n.std_errors[k],
                "se_ratio_dfk": sur_dfk.std_errors[k] / ols_cc.std_errors[k],
            }
        )
    print("\n=== LGB candidate coefficient decomposition ===")
    print(pd.DataFrame(rows).set_index("party").round(4).to_string())


if __name__ == "__main__":
    main()
