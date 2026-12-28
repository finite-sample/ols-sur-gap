"""Re-estimate the defense- and Labour-baseline systems in Philips et al. (2016).

Article 10.1111/ajps.12204, Harvard Dataverse 10.7910/DVN/MJSMJB.
Our two-sided coefficient tests are distinct from the effects in Tables S4 and S5.
"""

from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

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
INPUTS = {
    US_PATH: (
        2543071,
        "d7055e67eb38abb4a64db86d1c33de983ce5cce253116c8891d1c86eff75937b",
    ),
    UK_PATH: (
        2671082,
        "dc0edc9f1b98998b688373853cbe607a5506cefe0578a8dc5c29bf33f818639d",
    ),
}
US_OUTCOMES = ["otherpie", "incstypie", "scsctypie", "interestpie"]
US_PREDICTORS = [
    "aged_dr",
    "popgrowth",
    "hostlev",
    "natunempct",
    "mood",
    "pctgdpchange",
]
UK_OUTCOMES = ["Con_Lab", "lDM_Lab"]
UK_PREDICTORS = [
    "all_LabLeaderEval_W",
    "all_ConLeaderEval_W",
    "all_LDLeaderEval_W",
    "all_pidW",
    "all_nat_retW",
    "all_b_mii_lab_pct",
]


def fetch(path: Path) -> Path:
    file_id, expected = INPUTS[path]
    url = f"https://dataverse.harvard.edu/api/access/datafile/{file_id}?format=original"
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected contents for {path.name} (Dataverse {file_id})")
    if not path.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path


def us_model():
    data = pd.read_stata(fetch(US_PATH), convert_categoricals=False).set_index("year")
    data = data.astype(float).reindex(range(data.index.min(), data.index.max() + 1))
    for y in US_OUTCOMES:
        data[y] = np.log(data[y] / data["defensepie"])
    return fit(data, US_OUTCOMES, US_PREDICTORS, ["demcongress", "presdem"])


def uk_model():
    data, _ = pyreadstat.read_dta(str(fetch(UK_PATH)))
    # Missing months must break both Stata time-series operators, D. and L.
    data["ts"] = data["ts"].astype(int)
    data = data.set_index("ts").reindex(range(data["ts"].min(), data["ts"].max() + 1))
    return fit(data, UK_OUTCOMES, UK_PREDICTORS, [])


def fit(data, outcomes, predictors, indicators):
    for c in outcomes:
        data[f"D_y_{c}"] = data[c].diff()
        data[f"L_y_{c}"] = data[c].shift()
    for c in predictors:
        data[f"D_{c}"] = data[c].diff()
        data[f"L_{c}"] = data[c].shift()
    common = [f"{p}_{x}" for p in ("L", "D") for x in predictors] + indicators
    cols = [f"{p}_y_{y}" for y in outcomes for p in ("D", "L")] + common
    cc = data[cols].dropna()
    eqs = {
        y: {
            "dependent": cc[f"D_y_{y}"],
            "exog": sm.add_constant(cc[[f"L_y_{y}"] + common]),
        }
        for y in outcomes
    }
    mod = SUR(eqs)
    ols = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur_dfk = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    sur_n = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=False)
    # sureg, small takes the residual df of the first equation. All have equal K.
    dof = len(cc) - eqs[outcomes[0]]["exog"].shape[1]
    return ols, sur_dfk, sur_n, dof


def long_run(beta, alpha, cov):
    """Effect of a permanent change and delta SE, covariance ordered beta, alpha."""
    if alpha == 0:
        raise ValueError("No finite long-run effect with zero adjustment rate")
    grad = np.array([-1 / alpha, beta / alpha**2])
    return -beta / alpha, np.sqrt(grad @ cov @ grad)


def compare(fits, ratios=None):
    """Compare slopes or replace lagged predictors with long-run effects."""
    ols, sur_dfk, sur_n, dof = fits
    tab = pd.DataFrame(index=sur_n.params.index)
    for name, fit_result in (("ols", ols), ("sur_dfk", sur_dfk), ("sur_N", sur_n)):
        estimate = fit_result.params.copy()
        se = fit_result.std_errors.copy()
        for beta, alpha in (ratios or {}).items():
            pair = [beta, alpha]
            estimate[beta], se[beta] = long_run(
                estimate[beta], estimate[alpha], fit_result.cov.loc[pair, pair].values
            )
        tab[f"b_{name}"] = estimate
        tab[f"se_{name}"] = se
        stat = estimate / se
        if name != "ols":
            tab[f"p_{name}_z"] = 2 * stats.norm.sf(abs(stat))
        if name != "sur_N":
            tab[f"p_{name}_t"] = 2 * stats.t.sf(abs(stat), dof)
    tab["ratio_dfk"] = tab["se_sur_dfk"] / tab["se_ols"]
    if ratios:
        tab = tab.rename(index={key: key.replace("_L_", "_long_") for key in ratios})
    return tab.loc[~tab.index.str.endswith("_const")]


def effects(fits, outcomes, predictors):
    ratios = {f"{y}_L_{x}": f"{y}_L_y_{y}" for y in outcomes for x in predictors}
    return compare(fits, ratios)


def run_us():
    fits = us_model()
    ols, sur_dfk, sur_n, dof = fits
    slopes = compare(fits)
    aligned = effects(fits, US_OUTCOMES, US_PREDICTORS)
    print(f"US federal budget (N={len(sur_n.resids)}, residual df per equation={dof})")
    print("SUR residual correlations")
    print(sur_n.resids.corr().round(3).to_string())
    ec = [f"{y}_L_y_{y}" for y in US_OUTCOMES]
    print("Error-correction rates")
    print(slopes.loc[ec].round(4).to_string())
    delta = (ols.params - sur_dfk.params).loc[ec]
    variance = (ols.cov - sur_dfk.cov).loc[ec, ec]
    hausman = delta @ np.linalg.solve(variance, delta)
    print(f"Hausman chi2(4)={hausman:.2f}, p={stats.chi2.sf(hausman, 4):.3f}")
    print("Common-covariate SE ratios, SUR dfk / OLS")
    print(slopes.drop(ec)["ratio_dfk"].agg(["min", "median", "max"]).round(5))
    tests = ["p_sur_N_z", "p_sur_dfk_z", "p_sur_dfk_t", "p_ols_t"]
    print("Our two-sided tests below .05, excluding constants")
    for name, tab in [("Raw coefficients", slopes), ("S4 effect scale", aligned)]:
        print(name, (tab[tests] < 0.05).sum().to_dict())
    flips = slopes.loc[(slopes["p_sur_N_z"] < 0.05) & (slopes["p_sur_dfk_t"] >= 0.05)]
    print("Raw coefficients crossing .05 between SUR conventions")
    print(flips.round(5).to_string())
    print("Raw coefficients crossing .05 between SUR and OLS with the same convention")
    print(
        slopes.loc[(slopes["p_sur_dfk_t"] < 0.05) != (slopes["p_ols_t"] < 0.05)]
        .round(5)
        .to_string()
    )
    print("US long-run effects, including uncertainty in the adjustment rate")
    print(aligned.filter(like="_long_", axis=0).round(5).to_string())


def run_uk():
    fits = uk_model()
    _, _, sur_n, dof = fits
    rho = sur_n.resids.corr().iloc[0, 1]
    ratios = compare(fits)["ratio_dfk"]
    print(
        f"UK party support (N={len(sur_n.resids)}, residual df per equation={dof}, "
        f"rho={rho:.4f})"
    )
    print(f"SUR dfk / OLS slope SE range {ratios.min():.4f} to {ratios.max():.4f}")
    print("UK short- and long-run effects and adjustment rates, Labour baseline")
    print(effects(fits, UK_OUTCOMES, UK_PREDICTORS)["b_sur_N"].round(5).to_string())


if __name__ == "__main__":
    run_us()
    run_uk()
