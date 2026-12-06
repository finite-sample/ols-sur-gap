"""Reproduce Philips, Rutherford, & Whitten (2016, AJPS) SUR vs OLS.

Article DOI: 10.1111/ajps.12204
Dataverse DOI: 10.7910/DVN/MJSMJB

Compares OLS (divisor N-k, t-test), debiased SUR (`dfk`, divisor N-k, t-test),
and Stata default `sureg` (divisor N, z-test) across both applications in the
paper: UK party support (Table 2 / Table S5) and US federal budget (Table S4).
"""

from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import pyreadstat
import statsmodels.api as sm
from linearmodels.system import SUR
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "cases" / "_work" / "dynamic_pie"
UK_PATH = WORK / "UK_AJPS.dta"
US_PATH = WORK / "US_AJPS.dta"
UK_URL = "https://dataverse.harvard.edu/api/access/datafile/2671082?format=original"
US_URL = "https://dataverse.harvard.edu/api/access/datafile/2543071?format=original"


def fetch(path: Path, url: str) -> pd.DataFrame:
    if not path.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(url, path)
    return pd.read_stata(path, convert_categoricals=False)


def run_uk() -> None:
    if not UK_PATH.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        urlretrieve(UK_URL, UK_PATH)
    # Reindex on Stata monthly date `ts` so two missing months (2005-05, 2006-09)
    # break D./L. operators exactly as Stata's tsset does (N=68, Table S5).
    df, _ = pyreadstat.read_dta(str(UK_PATH))
    df["ts"] = df["ts"].astype(int)
    df = df.set_index("ts").reindex(range(df["ts"].min(), df["ts"].max() + 1))
    vars_dl = [
        "Con_Lab",
        "lDM_Lab",
        "all_LabLeaderEval_W",
        "all_ConLeaderEval_W",
        "all_LDLeaderEval_W",
        "all_pidW",
        "all_nat_retW",
        "all_b_mii_lab_pct",
    ]
    for c in vars_dl:
        df[f"D_{c}"] = df[c].diff()
        df[f"L_{c}"] = df[c].shift(1)
    common_x = [f"{p}_{c}" for c in vars_dl[2:] for p in ("D", "L")]
    cols = ["D_Con_Lab", "L_Con_Lab", "D_lDM_Lab", "L_lDM_Lab"] + common_x
    cc = df[cols].dropna()
    eqs = {
        "Con_Lab": {
            "dependent": cc["D_Con_Lab"],
            "exog": sm.add_constant(cc[["L_Con_Lab"] + common_x]),
        },
        "lDM_Lab": {
            "dependent": cc["D_lDM_Lab"],
            "exog": sm.add_constant(cc[["L_lDM_Lab"] + common_x]),
        },
    }
    mod = SUR(eqs)
    ols = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur_dfk = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    sur_n = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=False)
    rho = sur_n.resids.corr().iloc[0, 1]
    ratios = sur_dfk.std_errors / ols.std_errors
    print(f"=== UK Party Support (N={len(cc)}, K=14, rho={rho:.4f}) ===")
    print(
        f"Debiased SE ratio (SUR/OLS): min={ratios.min():.4f}, "
        f"median={ratios.median():.4f}, max={ratios.max():.4f}"
    )
    print(
        f"Stata default divisor-N factor sqrt((N-K)/N)="
        f"{np.sqrt((len(cc) - 14) / len(cc)):.4f}"
    )


def run_us() -> None:
    df = fetch(US_PATH, US_URL).reset_index(drop=True)
    ys = ["otherpie", "incstypie", "scsctypie", "interestpie"]
    for c in ys:
        df[f"y_{c}"] = np.log(df[c] / df["defensepie"])
        df[f"D_y_{c}"] = df[f"y_{c}"].diff()
        df[f"L_y_{c}"] = df[f"y_{c}"].shift(1)
    xbase = [
        "aged_dr",
        "popgrowth",
        "hostlev",
        "natunempct",
        "mood",
        "pctgdpchange",
    ]
    for c in xbase:
        df[f"D_{c}"] = df[c].diff()
        df[f"L_{c}"] = df[c].shift(1)
    common_x = (
        [f"L_{c}" for c in xbase]
        + [f"D_{c}" for c in xbase]
        + ["demcongress", "presdem"]
    )
    cols = [f"D_y_{y}" for y in ys] + [f"L_y_{y}" for y in ys] + common_x
    cc = df[cols].dropna()
    eqs = {
        y: {
            "dependent": cc[f"D_y_{y}"],
            "exog": sm.add_constant(cc[[f"L_y_{y}"] + common_x]),
        }
        for y in ys
    }
    mod = SUR(eqs)
    ols = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur_dfk = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    sur_n = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=False)

    n_obs, k_par = len(cc), 16
    dof = n_obs - k_par
    print(
        f"\n=== US Federal Budget (N={n_obs}, K={k_par}, dof={dof}, "
        f"sqrt((N-K)/N)={np.sqrt(dof / n_obs):.4f}) ==="
    )
    print("Residual correlation matrix:")
    print(sur_n.resids.corr().round(3).to_string())

    p_ols = 2 * (1 - stats.t.cdf(np.abs(ols.params / ols.std_errors), df=dof))
    p_sur_dfk = 2 * (
        1 - stats.t.cdf(np.abs(sur_dfk.params / sur_dfk.std_errors), df=dof)
    )
    p_sur_n = 2 * (1 - stats.norm.cdf(np.abs(sur_n.params / sur_n.std_errors)))
    tab = pd.DataFrame(
        {
            "b_ols": ols.params,
            "b_sur": sur_n.params,
            "se_ols": ols.std_errors,
            "se_sur_dfk": sur_dfk.std_errors,
            "se_sur_N": sur_n.std_errors,
            "ratio_dfk": sur_dfk.std_errors / ols.std_errors,
            "p_ols_t": p_ols,
            "p_sur_dfk_t": p_sur_dfk,
            "p_sur_N_z": p_sur_n,
        }
    )
    slopes = tab.loc[~tab.index.str.endswith("_const")]
    print(
        f"\nSlopes significant at p<0.05 (out of {len(slopes)}): "
        f"Stata default sureg (N, z)={(slopes['p_sur_N_z'] < 0.05).sum()}, "
        f"sureg dfk (N-K, t)={(slopes['p_sur_dfk_t'] < 0.05).sum()}, "
        f"OLS (N-K, t)={(slopes['p_ols_t'] < 0.05).sum()}"
    )
    ec = [f"{y}_L_y_{y}" for y in ys]
    print("\nError-correction rates (matches Table S4):")
    print(tab.loc[ec].round(4).to_string())
    flips = slopes.loc[(slopes["p_sur_N_z"] < 0.05) & (slopes["p_sur_dfk_t"] >= 0.05)]
    print("\nSlopes significant at 5% ONLY under divisor-N / z-test:")
    print(flips.round(4).to_string())
    common_idx = [f"{y}_{x}" for y in ys for x in common_x]
    c_ratios = tab.loc[common_idx, "ratio_dfk"]
    print(
        f"\nCommon-covariate debiased SE ratios (N={len(c_ratios)}): "
        f"min={c_ratios.min():.4f}, median={c_ratios.median():.4f}, "
        f"max={c_ratios.max():.4f} ({(c_ratios < 0.995).sum()} with ratio < 0.995)"
    )


if __name__ == "__main__":
    run_uk()
    run_us()
