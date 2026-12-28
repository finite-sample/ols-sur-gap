# Empirical Cases: OLS vs. SUR in Published Replication Packages

Each case below is a published paper with a public Harvard Dataverse replication package re-estimated in Python (`linearmodels.system.SUR` and `statsmodels.api.OLS`). Each case has a standalone runnable script under `scripts/`.

We explicitly separate:
- **Reproduced**: numbers computed directly from the authors' replication data and verified against their Stata logs or published tables.
- **Read in the paper / replication files**: exact code, logs, or published table/SI text inspected directly.
- **Inferred**: implications not explicitly stated in the paper text.

## Summary Table

| # | Paper | Journal | Regressors across equations | Primary finding | Classification | Script |
|---|---|---|---|---|---|---|
| 1 | Alexseev & Dembitskyi (2024) | *Perspectives on Politics* | Nested recursive mediation (6 mediators on $X$; outcome on all 6 mediators + $X$) | Exact OLS = SUR on common sample ($\max|\Delta b| \le 3.2\times 10^{-14}$), plus silent listwise deletion of 6.5%–7.9% of 2017 survey respondents | **(ii) Sample mismatch + algebraic equivalence** | [`scripts/case_alexseev_pop2024.py`](../scripts/case_alexseev_pop2024.py) |
| 2 | Magni & Reynolds (2018) | *APSR* | Party-specific candidate traits + common constituency controls | Minor-party missingness (Green Party absent in 31/532 districts) causes `sureg` to drop 5.8% of Labour/LibDem/UKIP districts; half of Labour's 55% attenuation is pure listwise deletion | **(ii) Sample mismatch** (+ modest 2.6%–6.4% genuine SUR SE gain) | [`scripts/case_magni_apsr2018.py`](../scripts/case_magni_apsr2018.py) |
| 3 | Philips, Rutherford, & Whitten (2016) | *AJPS* | Equation-specific lagged DV + common covariates | US lag SEs fall 16%–25% under SUR. In our two-sided tests, 20 of 60 raw slopes have $p<0.05$ under the defaults, 16 after changing the divisor and 13 after switching to $t_{32}$. | **(iv)/(v) Small-sample inference and SUR precision gains** | [`scripts/case_philips_ajps2016.py`](../scripts/case_philips_ajps2016.py) |
| 4 | Dao, Furceri, & Loungani (2017) | *REStat* | Identical in Fig. 4; 3 identical + 1 distinct in Table 2 | Fig. 4 SUR = OLS identically ($\max|\Delta b| = 2.6\times 10^{-13}$); Table 2 adds migration equation, dropping 51 state-years (`1071 -> 1020`) and shifting migration impact by -58% (`0.0318 -> 0.0134`); `.do` file also passes invalid `, r cl(id)` options to `sureg` | **(ii)/(iii) Sample mismatch + identical-regressor redundancy + invalid `sureg` options** | [`scripts/case_dao_restat2017.py`](../scripts/case_dao_restat2017.py) |
| 5 | Ryan (2017) | *AJPS* | Issue-specific regressors across 5 issues | Only 1 respondent dropped (`413 -> 412`), modest residual correlations (0.04–0.22), 1.6%–4.4% SE reduction, negligible coefficient shift, legitimate cross-equation equality constraints | **(v) Checked and fine** | [`scripts/case_ryan_ajps2017.py`](../scripts/case_ryan_ajps2017.py) |

---

## Case 1: Alexseev & Dembitskyi (2024), *Perspectives on Politics*

- **Citation**: Alexseev, Mikhail A., and Serhii Dembitskyi. 2024. "Geosocietal Support for Democracy: Survey Evidence from Ukraine." *Perspectives on Politics*. Article DOI: `10.1017/S1537592724000422`. Replication data: Harvard Dataverse, `doi:10.7910/DVN/GO0VG6`.
- **Script**: [`scripts/case_alexseev_pop2024.py`](../scripts/case_alexseev_pop2024.py)
- **What the paper / replication files say (read)**:
  - In `PoP 2023 Stata SUREG DEM commands.do`, the authors estimate six 7-equation mediation systems via `sureg`, regressing six demographic mediators (`EDUnorm`, `INCOMEnorm`, `AGEnorm`, `RURAL`, `SOME_UKR` or `FAMLANG_UKR`, `PoP_FEMALE`) on `RUSAGGR` or `PRIDEnorm`, and regressing `DEMnorm` on all six mediators plus the predictor:
    ```stata
    sureg (EDUnorm PRIDEnorm)(INCOMEnorm PRIDEnorm)(AGEnorm PRIDEnorm) ///
          (RURAL PRIDEnorm) (SOME_UKR PRIDEnorm) (PoP_FEMALE PRIDEnorm) ///
          (DEMnorm EDUnorm INCOMEnorm AGEnorm RURAL SOME_UKR PoP_FEMALE PRIDEnorm) ///
          if DONBAS==1 & YEAR==2017
    ```
  - They then compute indirect effects via `nlcom` and report in `PoP Ukraine 2024 STATA LOG 03.smcl` that mediation accounts for ~13% of total effects.
- **What we ran (reproduced)**:
  - Re-estimated all six 7-equation systems with `SUR(..., debiased=False)` (matching Stata's default divisor $N$) and compared against (a) common-sample OLS and (b) equation-by-equation own-sample OLS.
  - **Verification against Stata log**: For Donbas 2017 `PRIDEnorm` ($N=527$), our Python SUR reproduces `PoP Ukraine 2024 STATA LOG 03.smcl` to all 7 printed decimals (`EDUnorm:PRIDEnorm` = `0.0935800`, SE = `0.0442473`; `INCOMEnorm:PRIDEnorm` = `0.1206746`, SE = `0.0233246`; `DEMnorm:EDUnorm` = `0.1446925`, SE = `0.0394842`).
  - **Algebraic OLS = SUR identity**: Across all six systems, SUR is **identical to common-sample OLS to machine precision** ($\max|\hat\beta_{\text{SUR}} - \hat\beta_{\text{OLS,cc}}| \le 3.21\times 10^{-14}$; $\max|\text{SE}_{\text{SUR}} - \text{SE}_{\text{OLS,cc}}| \le 10^{-15}$). Not only do the 6 mediator equations share identical regressors, but each mediator's OLS residual $\hat u_j$ lies in the column space of the outcome equation's regressors $\{1, X, M_1,\dots,M_6\}$, forcing $\hat\Sigma_{j,7} = 0$ identically.
  - **Silent listwise deletion**: Because `INCOMEnorm` is missing for 29 Donbas 2017 respondents (and ~129 in Non-Donbas 2017), `sureg` drops 6.5%–7.9% of observations in the 2017 systems:

| System | $N_{\text{max, own}}$ | $N_{\text{SUR}}$ | Dropped | $\max|\hat\beta_{\text{SUR}}-\hat\beta_{\text{OLS,cc}}|$ |
|---|---:|---:|---:|---:|
| Donbas 2017 `RUSAGGR` | 565 | 528 | 37 (6.5%) | $1.12\times 10^{-14}$ |
| Donbas 2017 `PRIDEnorm` | 564 | 527 | 37 (6.6%) | $4.86\times 10^{-15}$ |
| Non-Donbas 2017 `RUSAGGR` | 1,634 | 1,505 | 129 (7.9%) | $1.86\times 10^{-14}$ |
| Non-Donbas 2017 `PRIDEnorm` | 1,634 | 1,505 | 129 (7.9%) | $1.56\times 10^{-14}$ |
| Non-Donbas 2018 `RUSAGGR` | 1,634 | 1,634 | 0 (0.0%) | $3.21\times 10^{-14}$ |
| Non-Donbas 2018 `PRIDEnorm` | 1,634 | 1,634 | 0 (0.0%) | $1.38\times 10^{-14}$ |

  - Effect of listwise deletion on Donbas 2017 `PRIDEnorm` mediator slopes:

| Mediator equation | $N_{\text{own}}$ | $\hat\beta_{\text{own OLS}}$ | $\text{SE}_{\text{own OLS}}$ | $N_{\text{SUR}}$ | $\hat\beta_{\text{SUR}} = \hat\beta_{\text{cc OLS}}$ | $\text{SE}_{\text{SUR}}$ ($N$) |
|---|---:|---:|---:|---:|---:|---:|
| `EDUnorm` | 563 | 0.10029 | 0.04277 | 527 | 0.09358 | 0.04425 |
| `INCOMEnorm` | 535 | 0.11707 | 0.02358 | 527 | 0.12067 | 0.02332 |
| `AGEnorm` | 564 | -0.06310 | 0.05097 | 527 | -0.03317 | 0.05211 |
| `RURAL` | 564 | 0.01119 | 0.07547 | 527 | 0.00348 | 0.07831 |
| `SOME_UKR` | 558 | 0.36293 | 0.07447 | 527 | 0.32905 | 0.07689 |
| `PoP_FEMALE` | 564 | 0.09741 | 0.07891 | 527 | 0.13079 | 0.08142 |

- **Classification**: **(ii) Sample mismatch via listwise deletion** + **exact algebraic OLS = SUR equivalence** in recursive mediation.
- **Confidence**: **High** (exact 7-decimal reproduction of the authors' Stata `.smcl` log). Note: using `sureg` solely as a wrapper to obtain cross-equation covariances for `nlcom` is a common Stata idiom (`mediation` via `sureg`), so the issue is not a coding bug, but that SUR delivers zero efficiency gain while silently discarding 6.5%–7.9% of observations in 2017.

---

## Case 2: Magni & Reynolds (2018), *American Political Science Review*

- **Citation**: Magni, Gabriele, and Andrew Reynolds. 2018. "Candidate Sexual Orientation Didn't Matter (in the Way You Might Think) in the 2015 UK General Election." *American Political Science Review* 112(3): 713–720. Article DOI: `10.1017/S0003055418000102`. Replication data: Harvard Dataverse, `doi:10.7910/DVN/CTZNJV`.
- **Script**: [`scripts/case_magni_apsr2018.py`](../scripts/case_magni_apsr2018.py)
- **What the paper / replication files say (read)**:
  - Following Tomz, Tucker, & Wittenberg (2002), `LGBTcandidates-UK2015-GM-AR-STATA.do` estimates a 4-equation compositional log-ratio system via `estsimp sureg` for England (Labour, LibDem, UKIP, and Green vote shares relative to Conservative), controlling for party-specific candidate characteristics (`Incumbent`, `LGB`, `Female`, `BME`), 2010 vote ratios, regional swings, and constituency demographics.
  - The `.do` file header comments `*ENGLAND (501 districts)`, even though the dataset contains 532 English constituencies.
- **What we ran (reproduced)**:
  - Re-estimated the baseline Conservative-reference 4-equation system using (1) own-sample OLS per equation, (2) common-sample OLS ($N=501$), and (3) SUR ($N=501$).
  - **Silent minor-party listwise deletion**: Labour, LibDem, and UKIP have complete data in all **532** English constituencies, while the Green Party has complete data in only **501** constituencies. Stacking `ygre` into `sureg` drops **31 constituencies (5.8%)** from the Labour, LibDem, and UKIP equations.
  - **Decomposition of the OLS-to-SUR shift on the headline `LGB` coefficient**:

| Equation (`LGB_*_con`) | $N_{\text{own}}$ | $N_{\text{SUR}}$ | Own-sample OLS | Common-sample OLS | SUR (`dfk`) | $\text{SE}_{\text{own}}$ | $\text{SE}_{\text{cc}}$ | $\text{SE}_{\text{SUR,dfk}}$ | $\text{SE}_{\text{SUR,dfk}}/\text{SE}_{\text{cc}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Labour (`lab`) | 532 | 501 | -0.0524 | -0.0380 | -0.0238 | 0.0505 | 0.0532 | 0.0518 | 0.974 |
| LibDem (`lib`) | 532 | 501 | -0.0730 | -0.0752 | -0.0777 | 0.0542 | 0.0568 | 0.0544 | 0.958 |
| UKIP (`ukip`) | 532 | 501 | +0.0168 | +0.0214 | +0.0534 | 0.0535 | 0.0553 | 0.0520 | 0.939 |
| Green (`gre`) | 501 | 501 | -0.0244 | -0.0244 | -0.0199 | 0.0556 | 0.0556 | 0.0521 | 0.936 |

  - Residual correlations across equations range from `-0.061` (`lab`–`lib`) to `+0.399` (`ukip`–`gre`).
  - For Labour, the `LGB` coefficient attenuates by 55% from own-sample OLS (`-0.0524`) to SUR (`-0.0238`), and **half of that movement** (`-0.0524 -> -0.0380`) is purely from dropping the 31 non-Green constituencies. Genuine SUR efficiency gains are modest (2.6%–6.4% SE reduction on the common sample). None of the baseline or interaction coefficients (`SSM`, `Urban`, `Muslim`, `white`) flip statistical significance at 5%.
- **Classification**: **(ii) Sample mismatch via listwise deletion** (coupled with modest, genuine SUR efficiency gains from party-specific regressors).
- **Confidence**: **High** (reproduced directly from the authors' `.dta` and `.do` file).

---

## Case 3: Philips, Rutherford, & Whitten (2016), *American Journal of Political Science*

- **Citation**: Philips, Andrew Q., Amanda Rutherford, and Guy D. Whitten. 2016. "Dynamic Pie: A Strategy for Modeling Trade-Offs in Compositional Variables Over Time." *American Journal of Political Science* 60(1): 268–283. Article DOI: `10.1111/ajps.12204`. Replication data: Harvard Dataverse, `doi:10.7910/DVN/MJSMJB`.
- **Script**: [`scripts/case_philips_ajps2016.py`](../scripts/case_philips_ajps2016.py)

In each US equation the change in a log spending ratio depends on its own lag, the lagged levels and first differences of six predictors, two political indicators and a constant. The four US ratios use defense as the denominator. Lagging costs 1960, and 2009 lacks `aged_dr`, leaving 48 annual changes (1961–2008) in each equation. The UK comparison uses Labour as the denominator and reindexes on monthly date `ts` before lagging, leaving 68 observations.

**What the supplement reports.** Table S4 (p. 19) reports short- and long-run effects and specifies one-tailed $t$-tests. Excluding constants, the four defense columns contain 3, 4, 4 and 8 starred entries. We use two-sided tests throughout our comparison. The [Stata manual](https://www.stata.com/manuals/rsureg.pdf) describes `dfk` (the divisor) and `small` (the reference distribution). With 16 parameters per equation, changing the divisor from 48 to 32 increases every model-based SUR SE by a factor of $\sqrt{48/32}$. Switching to $t_{32}$ uses the residual degrees of freedom of the first equation. Both steps leave the fitted coefficients unchanged here.

| Our tests with $p<0.05$, excluding constants | Raw slopes (60) | S4 effect scale (60) |
|---|---:|---:|
| SUR, divisor 48, $z$ | 20 | 19 |
| SUR, divisor 32, $z$ | 16 | 16 |
| SUR, divisor 32, $t_{32}$ | 13 | 13 |
| OLS, divisor 32, $t_{32}$ | 13 | 14 |

For example, the income security equation has an adjustment rate $\hat\alpha=-0.16370$. The long-run effect of a predictor with lag coefficient $\hat\beta$ is $-\hat\beta/\hat\alpha$. We use the [delta method](https://www.stata.com/manuals/rnlcom.pdf) with gradient $(-1/\hat\alpha,\hat\beta/\hat\alpha^2)$ and the full covariance of $(\hat\beta,\hat\alpha)$. With divisor 48, lagged GDP growth goes from 5.296 (SE 2.226) to 32.354 (SE 19.340), unstarred in S4. Old-age dependency goes from 7.180 (SE 2.915) to 43.862 (SE 14.729, printed 14.723). These are model-based tests without a multiple-testing adjustment.

**Which results match.** The adjustment rates and SEs in the four US equations match S4 to three decimals. In the 60 nonconstant entries, five estimates and three SEs differ when rounded to the displayed precision. The same 19 entries have stars in S4 and two-sided $p<0.05$ with divisor 48 on the effect scale. At 1%, S4 marks the Other adjustment rate with two stars and our two-sided $p$ is 0.0141. The note gives no direction for each test. The replication readme identifies `SI_replication.do` as the table source. We could not verify the star assignment because our copy of the replication files lacks that script. The two UK adjustment rates match S5 at its printed precision ($-0.43$, $-0.75$).

**Precision on the same sample.** In the UK, the residual correlation is 0.0958 and SUR reduces slope SEs by less than 0.5%. In the US, residual correlations range from 0.440 to 0.771. SUR reduces model-based SEs by 16.3%–24.7% on the four adjustment rates and by a median of 0.3% on the 56 common covariates. At divisor 32 with $t_{32}$, OLS and SUR agree on 12 of their 13 significant raw slopes. The lagged old-age dependency coefficient is below 0.05 for income security only under OLS and for interest only under SUR.

**Raw slopes crossing 0.05 between SUR conventions**

| US raw coefficient | $\hat\beta_{\text{OLS}}$ | $\hat\beta_{\text{SUR}}$ | $\text{SE}_{\text{OLS}}$ | $\text{SE}_{\text{SUR,dfk}}$ | $\text{SE}_{\text{SUR,}N}$ | $p_{\text{OLS},t}$ | $p_{\text{SUR,dfk},t}$ | $p_{\text{SUR,}N,z}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `otherpie: L.y_other` | -0.1517 | -0.1268 | 0.0756 | 0.0632 | 0.0516 | 0.0532 | 0.0535 | **0.0141** |
| `incstypie: L.aged_dr` | 8.3891 | 7.1802 | 3.9090 | 3.5701 | 2.9150 | 0.0395 | 0.0528 | **0.0138** |
| `incstypie: L.pctgdpchange` | 5.1943 | 5.2963 | 2.7298 | 2.7265 | 2.2262 | 0.0661 | 0.0609 | **0.0174** |
| `scsctypie: D.mood` | -0.0135 | -0.0135 | 0.0068 | 0.0068 | 0.0056 | 0.0561 | 0.0564 | **0.0153** |
| `interestpie: D.aged_dr` | 54.9197 | 55.0608 | 28.1775 | 28.1757 | 23.0053 | 0.0601 | 0.0595 | **0.0167** |
| `interestpie: D.mood` | -0.0165 | -0.0168 | 0.0092 | 0.0092 | 0.0075 | 0.0817 | 0.0767 | **0.0251** |
| `interestpie: presdem` | -0.0860 | -0.0857 | 0.0520 | 0.0520 | 0.0425 | 0.1081 | 0.1092 | **0.0436** |

**Reproduce the comparison.** From the repository root, run `uv run --frozen python scripts/case_philips_ajps2016.py` and `make test`. The script checks the SHA-256 digests of [Dataverse](https://doi.org/10.7910/DVN/MJSMJB) originals 2543071 (US) and 2671082 (UK). For the printed-cell comparison, place the article supplement at `cases/_work/dynamic_pie/dynamicpie_SI.pdf` and install Poppler's `pdftotext` before testing. [The checks](../scripts/test_philips.py) pin the supplement digest and identify the eight cells that differ. Data-dependent tests skip when their inputs are absent.

---

## Case 4: Dao, Furceri, & Loungani (2017), *The Review of Economics and Statistics*

- **Citation**: Dao, Mai, Davide Furceri, and Prakash Loungani. 2017. "Regional Labor Market Adjustment in the United States: Trend and Cycle." *The Review of Economics and Statistics* 99(2): 243–257. Article DOI: `10.1162/rest_a_00642`. Replication data: Harvard Dataverse, `doi:10.7910/DVN/ZVWOCH`.
- **Script**: [`scripts/case_dao_restat2017.py`](../scripts/case_dao_restat2017.py)
- **What the replication files say (read)**:
  - `Rep_Figure4.do` estimates a 3-equation state-level panel VAR (`relempgr`, `le`, `lp`) via `sureg` with **identical regressors** in all three equations (`imix_rel`, two lags of each variable, and state fixed effects `i.id`).
  - `Rep_Tables.do` (Table 2 overidentification tests, lines 32 and 58) adds a 4th equation (`dtdmigrate_new`) with different regressors (`l.dtdmigrate_new`, `i.year`, no lags of `relempgr`/`le`/`lp`).
  - Both `.do` files pass `, r` or `, r cl(id)` inside `sureg (...)` equation parentheses — options that Stata's `sureg` does not support (in Stata, `sureg` only allows `noconstant` inside equation parentheses and has no `robust` or `cluster()` option).
- **What we ran (reproduced)**:
  - **Figure 4 (identical regressors, $N=1,632$)**: Despite high residual correlations (`0.432` for `relempgr`–`le`, `0.626` for `relempgr`–`lp`), SUR equals OLS identically ($\max|\hat\beta_{\text{SUR}} - \hat\beta_{\text{OLS}}| = 2.58\times 10^{-13}$, $\max|\text{SE}_{\text{SUR}} - \text{SE}_{\text{OLS}}| = 4.73\times 10^{-15}$).
  - **Table 2 RFIV overidentification system (1990–2011)**: Adding `dtdmigrate_new` (which has 1,020 complete state-years vs. 1,071 for the three labor equations) drops **51 state-years (4.8%)** via listwise deletion. On the common sample ($N=1,020$), `relempgr`/`le`/`lp` coefficients on `imix2_i` move by $\le 0.0012$, whereas the migration equation's `imix2_i` coefficient shifts by **-58%** (`0.0318 -> 0.0134`) because `dtdmigrate_new` has different regressors and a `0.300` residual correlation with `relempgr`:

| Equation (`imix2_i`) | $N_{\text{own}}$ | $N_{\text{SUR}}$ | $\hat\beta_{\text{OLS,cc}}$ | $\hat\beta_{\text{SUR}}$ | $\Delta\hat\beta$ | $\text{SE}_{\text{OLS,cc}}$ | $\text{SE}_{\text{SUR,dfk}}$ | $\text{SE}_{\text{ratio}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `relempgr` | 1,071 | 1,020 | -0.1392 | -0.1404 | -0.0012 | 0.0257 | 0.0257 | 1.000 |
| `le` | 1,071 | 1,020 | -0.0608 | -0.0606 | +0.0002 | 0.0131 | 0.0131 | 1.000 |
| `lp` | 1,071 | 1,020 | -0.0001 | -0.0001 | -0.0000 | 0.0202 | 0.0202 | 1.000 |
| `dtdmigrate_new` | 1,020 | 1,020 | +0.0318 | +0.0134 | **-0.0183** | 0.0857 | 0.0800 | 0.934 |

- **Classification**: **(ii)/(iii) Identical-regressor redundancy (Fig. 4) + listwise deletion and -58% cross-equation coefficient shift in Table 2 + unsupported `r`/`cl(id)` options in `sureg` replication code**.
- **Confidence**: **High** for the econometric reproduction (exact data and equations); **medium** on how the authors executed the invalid `, r cl(id)` lines in Stata (inferred that they either edited the `.do` file after running or wrapped it in an older/custom environment; we did not run Stata directly).

---

## Case 5: Ryan (2017), *American Journal of Political Science* (Checked and Fine)

- **Citation**: Ryan, Timothy J. 2017. "No Compromise: Political Consequences of Moralized Attitudes." *American Journal of Political Science* 61(2): 409–423. Article DOI: `10.1111/ajps.12248`. Replication data: Harvard Dataverse, `doi:10.7910/DVN/QUHIIE`.
- **Script**: [`scripts/case_ryan_ajps2017.py`](../scripts/case_ryan_ajps2017.py)
- **What the replication files say (read)**:
  - `analyses-si.do` (lines 285–361) reshapes survey responses wide across 5 political issues (`cb`, `ss`, `gm`, `sc`, `af`) and estimates unconstrained and constrained (`c(1 2 3 4)`) 5-equation `sureg` systems to test whether the effect of moral conviction (`smor`) on opposition to compromise (`comp`) is equal across issues.
- **What we ran (reproduced)**:
  - Re-estimated the MTurk Study A 5-equation system via OLS and SUR (`debiased=True`).
  - Listwise deletion drops only **1 respondent** (`413 -> 412`). Regressors are genuinely issue-specific (`extfold`, `imp`, `relev`, `smor` for each issue). Cross-equation residual correlations range from `0.039` to `0.220`.

| Issue (`smor`) | $\hat\beta_{\text{OLS}}$ | $\hat\beta_{\text{SUR}}$ | $\Delta\hat\beta$ | $\text{SE}_{\text{OLS}}$ | $\text{SE}_{\text{SUR}}$ | $\text{SE}_{\text{ratio}}$ |
|---|---:|---:|---:|---:|---:|---:|
| `cb` | -0.0846 | -0.0806 | +0.0040 | 0.0543 | 0.0522 | 0.962 |
| `ss` | -0.1769 | -0.1789 | -0.0020 | 0.0514 | 0.0506 | 0.984 |
| `gm` | -0.0987 | -0.0935 | +0.0052 | 0.0681 | 0.0662 | 0.971 |
| `sc` | -0.1468 | -0.1695 | -0.0227 | 0.0500 | 0.0478 | 0.956 |
| `af` | -0.0469 | -0.0398 | +0.0071 | 0.0507 | 0.0496 | 0.979 |

- **Classification**: **(v) Checked and fine**. SUR is used for a valid reason (cross-equation equality constraints across distinct issue-specific regressors), sample loss is negligible (1 row), SEs drop modestly (1.6%–4.4%), and coefficients are stable.
- **Confidence**: **High**.
