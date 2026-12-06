"""OLS vs SUR on Zellner's (1962) General Electric / Westinghouse equations.

Four specifications isolate when the two estimators agree and when they move:
A. different regressors (Zellner's spec), B. identical regressors,
C. nested regressors, D. one misspecified equation.
Case A is also re-estimated with a two-step FGLS written from the formula,
as a check that shares no code with linearmodels.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.system import SUR

OUT = Path(__file__).resolve().parents[1] / "tabs" / "grunfeld_cases.csv"

g = sm.datasets.grunfeld.load_pandas().data
g["year"] = g["year"].astype(int)
ge = g[g.firm == "General Electric"].set_index("year")
wh = g[g.firm == "Westinghouse"].set_index("year")
assert (ge.index == wh.index).all() and len(ge) == 20

F_ge, C_ge = ge.value.rename("F_ge"), ge.capital.rename("C_ge")
F_wh, C_wh = wh.value.rename("F_wh"), wh.capital.rename("C_wh")


def X(*cols):
    return sm.add_constant(pd.concat(cols, axis=1))


SPECS = {
    "A_different": ([F_ge, C_ge], [F_wh, C_wh]),
    "B_identical": ([F_ge, C_ge, F_wh, C_wh], [F_ge, C_ge, F_wh, C_wh]),
    "C_nested": ([F_ge, C_ge], [F_ge, C_ge, F_wh, C_wh]),
    "D_misspecified_ge": ([F_ge], [F_wh, C_wh]),
}


def compare(name, ge_cols, wh_cols):
    mod = SUR(
        {
            "GE": {"dependent": ge.invest, "exog": X(*ge_cols)},
            "WH": {"dependent": wh.invest, "exog": X(*wh_cols)},
        }
    )
    ols = mod.fit(method="ols", cov_type="unadjusted", debiased=True)
    sur = mod.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
    out = pd.DataFrame(
        {
            "b_ols": ols.params,
            "b_sur": sur.params,
            "se_ols": ols.std_errors,
            "se_sur": sur.std_errors,
        }
    )
    out.insert(0, "spec", name)
    rho = sur.resids.corr().iloc[0, 1]
    print(f"\n=== {name}  (residual correlation {rho:.3f}) ===")
    print(out.drop(columns="spec").round(4).to_string())
    return out


def hand_fgls(ge_cols, wh_cols):
    y = [ge.invest.values, wh.invest.values]
    xs = [X(*ge_cols).values, X(*wh_cols).values]
    e = np.column_stack(
        [yi - xi @ np.linalg.lstsq(xi, yi, rcond=None)[0] for yi, xi in zip(y, xs)]
    )
    n = len(e)
    k1, k2 = xs[0].shape[1], xs[1].shape[1]
    denom = np.sqrt(np.outer([n - k1, n - k2], [n - k1, n - k2]))
    sigma = (e.T @ e) / denom
    xb = np.zeros((2 * n, k1 + k2))
    xb[:n, :k1], xb[n:, k1:] = xs
    w = np.kron(np.linalg.inv(sigma), np.eye(n))
    return np.linalg.solve(xb.T @ w @ xb, xb.T @ w @ np.concatenate(y))


if __name__ == "__main__":
    tab = pd.concat([compare(k, *v) for k, v in SPECS.items()])
    tab.index.name = "term"
    hand = hand_fgls(*SPECS["A_different"])
    lm = tab.loc[tab.spec == "A_different", "b_sur"].values
    assert np.allclose(hand, lm), (hand, lm)
    print("\nHand-written FGLS reproduces case A:", hand.round(4))
    OUT.parent.mkdir(exist_ok=True)
    tab.round(6).to_csv(OUT)
    print(f"wrote {OUT}")
