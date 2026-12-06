"""Generate LaTeX tables and decomposition figure for the research note.

Writes:
  ms/generated/tab_grunfeld.tex
  ms/generated/tab_philips_flips.tex
  ms/generated/tab_assumptions.tex
  ms/generated/fig_decomposition.pdf
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyreadstat  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from linearmodels.system import SUR  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "ms" / "generated"
WORK = ROOT / "cases" / "_work"


def write_grunfeld_table() -> None:
    df = pd.read_csv(ROOT / "tabs" / "grunfeld_cases.csv")
    labels = {
        "A_different": "Panel A: Different regressors (Zellner 1962)",
        "B_identical": "Panel B: Identical regressors (all four covariates in both)",
        "C_nested": "Panel C: Nested regressors (GE subset of WH)",
        "D_misspecified_ge": "Panel D: Misspecified GE (capital omitted from GE)",
    }
    term_labels = {
        "GE_const": "GE: Intercept",
        "GE_F_ge": "GE: Value ($F_{\\text{GE}}$)",
        "GE_C_ge": "GE: Capital ($C_{\\text{GE}}$)",
        "GE_F_wh": "GE: Value ($F_{\\text{WH}}$)",
        "GE_C_wh": "GE: Capital ($C_{\\text{WH}}$)",
        "WH_const": "WH: Intercept",
        "WH_F_ge": "WH: Value ($F_{\\text{GE}}$)",
        "WH_C_ge": "WH: Capital ($C_{\\text{GE}}$)",
        "WH_F_wh": "WH: Value ($F_{\\text{WH}}$)",
        "WH_C_wh": "WH: Capital ($C_{\\text{WH}}$)",
    }
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Parameter & $\hat{\beta}_{\mathrm{OLS}}$ & $\mathrm{SE}_{\mathrm{OLS}}$"
        r" & $\hat{\beta}_{\mathrm{SUR}}$ & $\mathrm{SE}_{\mathrm{SUR}}$"
        r" & SE change (\%) \\",
        r"\midrule",
    ]
    for i, (spec, title) in enumerate(labels.items()):
        sub = df[df["spec"] == spec]
        if i > 0:
            lines.append(r"\addlinespace[4pt]")
        lines.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{title}}}}} \\")
        for _, r in sub.iterrows():
            pct = (r["se_sur"] / r["se_ols"] - 1.0) * 100.0
            lines.append(
                f"{term_labels[r['term']]} & {r['b_ols']:.4f} & {r['se_ols']:.4f} & "
                f"{r['b_sur']:.4f} & {r['se_sur']:.4f} & {pct:+.1f} \\\\"
            )
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    (GEN / "tab_grunfeld.tex").write_text("\n".join(lines) + "\n")


def load_magni():
    df, _ = pyreadstat.read_dta(str(WORK / "magni_apsr" / "data.dta"))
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

    rows = []
    for p, (y, xs) in eq_vars.items():
        sub = df[[y] + xs].replace([np.inf, -np.inf], np.nan).dropna()
        r_own = sm.OLS(sub[y], sm.add_constant(sub[xs])).fit()
        v = f"LGB_{p}_con"
        k = f"{p}_{v}"
        rows.append(
            {
                "party": p,
                "b_own": r_own.params[v],
                "se_own": r_own.bse[v],
                "b_cc": ols_cc.params[k],
                "se_cc": ols_cc.std_errors[k],
                "b_sur": sur_dfk.params[k],
                "se_sur": sur_dfk.std_errors[k],
            }
        )
    # Pairs-bootstrap robust Hausman test across all 24 party-specific slopes
    pspec = [
        f"{p}_{v}"
        for p in parties
        for v in [
            f"Incumbent_{p}_con",
            f"LGB_{p}_con",
            f"Female_{p}_con",
            f"BME_{p}_con",
            f"y_{p}_con2010",
            f"region_partyvote_15_10_{p}",
        ]
    ]
    rng = np.random.default_rng(42)
    diff_hat = (ols_cc.params[pspec] - sur_dfk.params[pspec]).to_numpy()
    n_cc = len(cc)
    n_boot = 300
    diffs = np.empty((n_boot, len(pspec)))
    for b in range(n_boot):
        idx = rng.integers(0, n_cc, size=n_cc)
        ccb = cc.iloc[idx].reset_index(drop=True)
        eqsb = {
            p: {"dependent": ccb[y], "exog": sm.add_constant(ccb[xs])}
            for p, (y, xs) in eq_vars.items()
        }
        mb = SUR(eqsb)
        ob = mb.fit(method="ols", cov_type="unadjusted", debiased=True)
        sb = mb.fit(method="gls", cov_type="unadjusted", iterate=False, debiased=True)
        diffs[b] = (ob.params[pspec] - sb.params[pspec]).to_numpy()
    cov_b = np.cov(diffs, rowvar=False)
    stat_all = float(diff_hat @ np.linalg.solve(cov_b, diff_hat))
    pval_all = float(1.0 - stats.chi2.cdf(stat_all, df=len(pspec)))
    print(
        f"Magni bootstrap Hausman (24 party-specific slopes): "
        f"chi2(24)={stat_all:.2f}, p={pval_all:.2e}"
    )

    # MCAR balance check: 31 Green-missing seats vs 501 kept seats
    gre_cols = [
        "ygre",
        "Incumbent_gre_con",
        "LGB_gre_con",
        "Female_gre_con",
        "BME_gre_con",
        "y_gre_con2010",
        "region_partyvote_15_10_gre",
    ]
    dropped = df[gre_cols].replace([np.inf, -np.inf], np.nan).isna().any(axis=1)
    _, p_ylab = stats.ttest_ind(
        df.loc[dropped, "ylab"].dropna(),
        df.loc[~dropped, "ylab"].dropna(),
        equal_var=False,
    )
    _, p_white = stats.ttest_ind(
        df.loc[dropped, "white_const"].dropna(),
        df.loc[~dropped, "white_const"].dropna(),
        equal_var=False,
    )
    r_lib_gre, p_lib_gre = stats.pearsonr(cc["y_lib_con2010"], ols_cc.resids["gre"])
    print(
        f"Magni MCAR: p(ylab)={p_ylab:.4f}, p(white)={p_white:.2e}; "
        f"corr(y_lib_2010, u_gre)={r_lib_gre:+.3f} (p={p_lib_gre:.2e})"
    )
    return pd.DataFrame(rows), {
        "stat_all": stat_all,
        "pval_all": pval_all,
        "p_ylab": p_ylab,
        "p_white": p_white,
        "r_lib_gre": r_lib_gre,
    }


def load_philips_us():
    df = pd.read_stata(
        WORK / "dynamic_pie" / "US_AJPS.dta", convert_categoricals=False
    ).reset_index(drop=True)
    ys = ["otherpie", "incstypie", "scsctypie", "interestpie"]
    for c in ys:
        df[f"y_{c}"] = np.log(df[c] / df["defensepie"])
        df[f"D_y_{c}"] = df[f"y_{c}"].diff()
        df[f"L_y_{c}"] = df[f"y_{c}"].shift(1)
    xbase = ["aged_dr", "popgrowth", "hostlev", "natunempct", "mood", "pctgdpchange"]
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
    dof = len(cc) - 16
    tab = pd.DataFrame(
        {
            "b_ols": ols.params,
            "b_sur": sur_n.params,
            "se_ols": ols.std_errors,
            "se_sur_dfk": sur_dfk.std_errors,
            "se_sur_N": sur_n.std_errors,
            "ratio_dfk": sur_dfk.std_errors / ols.std_errors,
            "p_ols_t": 2
            * (1 - stats.t.cdf(np.abs(ols.params / ols.std_errors), df=dof)),
            "p_sur_dfk_t": 2
            * (1 - stats.t.cdf(np.abs(sur_dfk.params / sur_dfk.std_errors), df=dof)),
            "p_sur_N_z": 2
            * (1 - stats.norm.cdf(np.abs(sur_n.params / sur_n.std_errors))),
        }
    )
    return tab.loc[~tab.index.str.endswith("_const")]


def write_philips_flips_table(slopes: pd.DataFrame) -> None:
    flips = slopes.loc[(slopes["p_sur_N_z"] < 0.05) & (slopes["p_sur_dfk_t"] >= 0.05)]
    pretty = {
        "otherpie_L_y_otherpie": r"Other: $L.y_{\text{other}}$",
        "incstypie_L_aged_dr": r"Income Sec.: $L.\text{Aged DR}$",
        "incstypie_L_pctgdpchange": r"Income Sec.: $L.\Delta\text{GDP}$",
        "scsctypie_D_mood": r"Social Sec.: $\Delta\text{Mood}$",
        "interestpie_D_aged_dr": r"Interest: $\Delta\text{Aged DR}$",
        "interestpie_D_mood": r"Interest: $\Delta\text{Mood}$",
        "interestpie_presdem": r"Interest: Dem.\ Pres.",
    }
    lines = [
        r"\begin{tabular}{lrrrrrrr}",
        r"\toprule",
        r"Equation: covariate & $\hat{\beta}_{\mathrm{SUR}}$"
        r" & $\mathrm{SE}_{\mathrm{OLS}}$ & $\mathrm{SE}_{\mathrm{SUR,dfk}}$"
        r" & $\mathrm{SE}_{\mathrm{SUR},N}$ & Ratio & $p_{\mathrm{dfk},t}$"
        r" & $p_{N,z}$ \\",
        r"\midrule",
    ]
    for idx, r in flips.iterrows():
        lines.append(
            f"{pretty[idx]} & {r['b_sur']:.4f} & {r['se_ols']:.4f} & "
            f"{r['se_sur_dfk']:.4f} & {r['se_sur_N']:.4f} & {r['ratio_dfk']:.3f} & "
            f"{r['p_sur_dfk_t']:.3f} & {r['p_sur_N_z']:.3f} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    (GEN / "tab_philips_flips.tex").write_text("\n".join(lines) + "\n")


def make_figure(magni: pd.DataFrame, philips_slopes: pd.DataFrame) -> None:
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.size": 9.5,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.7,
        }
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.3), constrained_layout=True)
    fig.set_constrained_layout_pads(w_pad=0.14)

    # Panel A: Magni & Reynolds (2018) decomposition
    party_names = {"lab": "Labour", "lib": "Lib. Dem.", "ukip": "UKIP", "gre": "Green"}
    y_pos = np.arange(len(magni))
    offsets = [-0.20, 0.0, 0.20]
    specs = [
        ("b_own", "se_own", "Own-sample OLS (N=532/501)", "#555555", "o"),
        ("b_cc", "se_cc", "Common-sample OLS (N=501)", "#0072B2", "s"),
        ("b_sur", "se_sur", "SUR, dfk (N=501)", "#D55E00", "^"),
    ]
    for (bc, sc, lbl, col, mk), off in zip(specs, offsets):
        ax1.errorbar(
            magni[bc],
            y_pos + off,
            xerr=1.96 * magni[sc],
            fmt=mk,
            color=col,
            ecolor=col,
            elinewidth=1.2,
            capsize=2.5,
            markersize=5.5,
            label=lbl,
        )
    ax1.axvline(0, color="#888888", linestyle="--", linewidth=0.8)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([party_names[p] for p in magni["party"]])
    ax1.invert_yaxis()
    ax1.set_xlabel("LGB candidate coefficient (95% CI)")
    ax1.set_title("A. Listwise deletion vs. GLS (Magni & Reynolds)", loc="left")
    ax1.legend(
        frameon=False,
        fontsize=8.0,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.20),
        ncol=1,
    )
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Philips et al. (2016) US budget p-value comparison
    flips = (philips_slopes["p_sur_N_z"] < 0.05) & (
        philips_slopes["p_sur_dfk_t"] >= 0.05
    )
    keep = ~flips
    ax2.scatter(
        philips_slopes.loc[keep, "p_sur_N_z"],
        philips_slopes.loc[keep, "p_sur_dfk_t"],
        color="#666666",
        alpha=0.7,
        s=28,
        label="Unchanged significance (53 slopes)",
    )
    ax2.scatter(
        philips_slopes.loc[flips, "p_sur_N_z"],
        philips_slopes.loc[flips, "p_sur_dfk_t"],
        color="#D55E00",
        s=46,
        zorder=4,
        label="Significant only under default N, z (7 slopes)",
    )
    ax2.plot([0, 0.25], [0, 0.25], color="#999999", linestyle=":", linewidth=0.9)
    ax2.axvline(0.05, color="#444444", linestyle="--", linewidth=0.8)
    ax2.axhline(0.05, color="#444444", linestyle="--", linewidth=0.8)
    ax2.set_xlim(-0.005, 0.20)
    ax2.set_ylim(-0.005, 0.25)
    ax2.set_xlabel(r"Default $\mathtt{sureg}$ $p$-value (divisor $N$, normal $z$)")
    ax2.set_ylabel(r"Debiased $\mathtt{sureg, dfk\ small}$ $p$-value ($N-K$, $t_{32}$)")
    ax2.set_title("B. Degrees-of-freedom deflation (Philips et al. 2016)", loc="left")
    ax2.legend(
        frameon=False,
        fontsize=8.0,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.20),
        ncol=1,
    )
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.savefig(GEN / "fig_decomposition.pdf", bbox_inches="tight")
    plt.close(fig)


def write_assumptions_table(magni_diag: dict) -> None:
    lines = [
        r"\begin{tabular}{@{}p{3.0cm}p{4.3cm}p{4.3cm}p{3.0cm}@{}}",
        r"\toprule",
        r"Study & MCAR check (dropped vs.\ kept) & Cross-equation exogeneity"
        r" ($\hat{\beta}_{\mathrm{OLS,cc}}=\hat{\beta}_{\mathrm{SUR}}$)"
        r" & Verdict \\",
        r"\midrule",
        r"\raggedright\citet{alexseev2024geosocietal} (\textit{PoP}) & "
        r"\raggedright 6.5--7.9\% dropped in 2017; Non-Donbas female share"
        r" $p=0.034$ & \raggedright Vacuous: $\hat{\Sigma}_{M,Y}\equiv 0$"
        r" (SUR = OLS on common sample) & Listwise deletion shifts $\hat{\beta}$ \\",
        r"\addlinespace[4pt]",
        rf"\raggedright\citet{{magni2018candidate}} (\textit{{APSR}}) & "
        rf"\raggedright \textbf{{Rejected}} (31 seats): \texttt{{ylab}}"
        rf" $p={magni_diag['p_ylab']:.3f}$; \texttt{{white}} $p<0.001$ & "
        rf"\raggedright \textbf{{Rejected}} (24 slopes): boot.\ $\chi^2_{{24}}"
        rf"={magni_diag['stat_all']:.1f}$, $p<10^{{-8}}$;"
        rf" $\max|r(X_m,\hat{{u}}_\ell)|={abs(magni_diag['r_lib_gre']):.2f}$ & "
        r"Both MCAR \& exogeneity fail \\",
        r"\addlinespace[4pt]",
        r"\raggedright\citet{philips2016dynamic} (\textit{AJPS}) & "
        r"\raggedright No listwise deletion (0\% dropped) & "
        r"\raggedright Not rejected (4 US EC rates): $\chi^2_4=6.30$, $p=0.178$ & "
        r"Divisor-$N$ / $z$ SE deflation \\",
        r"\addlinespace[4pt]",
        r"\raggedright\citet{dao2017regional} (\textit{REStat}) & "
        r"\raggedright \textbf{Rejected}: all 51 dropped rows are"
        r" recession year 1991 (\texttt{imix2\_i} $p<0.001$) & "
        r"\raggedright \textbf{Rejected} (Tab.\ 2):"
        r" \texttt{L2.imix2\_i} $-48\%$ ($z_H=2.97$, $p=0.003$) & "
        r"Both MCAR \& exogeneity fail \\",
        r"\addlinespace[4pt]",
        r"\raggedright\citet{ryan2017no} (\textit{AJPS}) & "
        r"\raggedright MTurk~A: 1/413 (0.2\%); SSI: 37/640 (5.8\%) & "
        r"\raggedright MTurk~A passes ($p=0.576$); SSI ($N=603$): "
        r"SS \texttt{smor} $-0.014 \to -0.072$ ($z_{\mathrm{boot}}=3.44$, "
        r"$\chi^2_{20}=31.2$, $p=0.053$) & "
        r"Clean on MTurk~A; SSI shifts $\hat{\beta}$ \\",
        r"\bottomrule",
        r"\end{tabular}",
    ]
    (GEN / "tab_assumptions.tex").write_text("\n".join(lines) + "\n")


def main() -> None:
    GEN.mkdir(parents=True, exist_ok=True)
    write_grunfeld_table()
    magni, magni_diag = load_magni()
    philips_slopes = load_philips_us()
    write_philips_flips_table(philips_slopes)
    write_assumptions_table(magni_diag)
    make_figure(magni, philips_slopes)
    print(f"Wrote exhibits to {GEN}")


if __name__ == "__main__":
    main()
