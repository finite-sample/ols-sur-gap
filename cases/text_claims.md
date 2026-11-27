# Text- and Table-Based SUR Inconsistencies in Published Papers

This document catalogs published open-access papers whose **text claims** or **reported regression tables** are internally inconsistent with Seemingly Unrelated Regressions (SUR) and Parks–Kmenta Feasible Generalized Least Squares (FGLS) theory. All quotes, sample sizes, and table entries were verified directly from the published open-access PDFs, official supplementary tables, or Europe PMC JATS full-text XML. For every case, evidence is explicitly separated into **Read** (directly observed in the document), **Computed from tables** (arithmetic derived from reported table entries), and **Inferred** (econometric diagnosis).

Rendered PNGs of key PDF evidence pages (150 DPI via `pdftoppm`) are stored in `cases/evidence/`.

---

## Summary Table of Cases

| # | Paper | Field | Classification | Key Inconsistency | Confidence |
|---|---|---|---|---|---|
| 1 | Adams et al. (2026), *Plant-Environment Interactions* | Ag. Economics | False efficiency / "OLS unsuitable" claim | Claims OLS is "unsuitable" and SUR is "best fit" via Breusch–Pagan test, yet both equations in Table 4 have the exact same 14 regressors ($n=297$). | High |
| 2 | Karki Nepal et al. (2025), *PLOS ONE* | Ag. Economics / Dev. | False efficiency / interdependence claim | Justifies two SUR systems (3 and 2 equations) by input interdependence, yet S1 Table confirms all 5 equations share the exact same 23 regressors ($N=1{,}396$). | High |
| 3 | Memmott (2025), *PLOS ONE* | Health / Urban Policy | False OVB claim + undisclosed sample difference | Claims SUR with identical RHS tests whether "common unobserved factors" bias OLS; S2 Table silently drops 221 obs. via listwise deletion ($N=10{,}326$ vs. $10{,}547$), explaining small coefficient shifts. | High |
| 4 | Ţarcă, Țarcă, & Moscalu (2024), *Healthcare* | Health Economics | Parks / panel SUR overconfidence ($T/N = 1.62$) | Estimates 91 covariance parameters ($N=13$) from $T=21$ periods via EViews Panel EGLS Cross-section SUR; SEs collapse 2.0×–5.8× vs. FE OLS (Tables 6 vs. 8) and $t$-stats jump to 14.6–18.9. | High |
| 5 | Wu, Nguyen, & Nguyen (2022), *Heliyon* | Banking / Finance | Impossible `xtgls, panels(correlated)` ($N > T$) + silent collapse to pooled OLS | Specifies Stata `xtgls, panels(correlated)` for $N=29$ banks, $T=11$ years (singular $\hat{\Sigma}$); Tables 4–5 GLS coefs match OLS to 3 sig. figs. and every GLS SE $= \text{OLS SE} \times \sqrt{314/319} = 0.9921$. | High |
| 6 | Rahman, Rana, & Khanam (2022), *PLOS ONE* | Env. / Health Econ. | Parks FGLS with $N > T$ + self-contradiction | Notes Beck–Katz overconfidence for FGLS when $T < N$, yet runs FGLS for $N=31$ countries, $T=18$ years in Table 5 as a robustness check for cross-sectional dependence; $z$-stats more than double vs. PCSE. | High |
| 7 | Hasan, Politsidis, & Sharma (2021), *J. Banking & Finance* | Finance | Other: SUR misused for simultaneity + undisclosed FE omission | Claims SUR/FGLS controls for simultaneous loan-term determination by putting endogenous `AISD`, `Loan amount`, `Maturity`, `Collateral` on each other's RHS without instruments, and silently drops fixed effects (`Bank size` jumps from $-397.29$ to $-2.95$). | High |

---

## Case 1: Adams et al. (2026) — False "OLS Unsuitable" Claim with Identical Regressors

- **Citation:** Adams, F., Mensah, A., Ullah, A., Laryea, M. A. M., & Donkor, E. (2026). Drivers and Impacts of Postharvest Losses in Mango Production for Poverty Reduction Among Smallholder Farmers in Kintampo North Municipality, Ghana. *Plant-Environment Interactions*, 7(6), e70244.
- **DOI / URL:** `https://doi.org/10.1002/pei3.70244` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC13752554/`
- **Classification:** False efficiency claim (claims OLS is "unsuitable" and SUR is "best fit" when $X_1 = X_2$).
- **Confidence:** High.
- **Source verified:** Europe PMC full-text JATS XML (`PMC13752554`; Wiley direct PDF returned HTTP 403 to automated clients).

### Exact Quotes (Read)
- **Methods (Section 2, SUR specification):**
  > "We employed the Seemingly Unrelated Regression (SUR) model to investigate the factors influencing both qualitative and quantitative postharvest losses. Since these two postharvest indicators are measured as continuous variables, their residuals may be correlated when estimated simultaneously. This interdependence can violate the assumptions of Ordinary Least Squares (OLS) regression, making it unsuitable for independent estimation of each loss type (Manu et al. 2023). To address this, the SUR model is ideal, as it accounts for the simultaneous relationship between the residuals, recognizing that the likelihood of experiencing qualitative and quantitative losses is not mutually exclusive."
- **Results (discussion of Table 4):**
  > "Table 4 presents the results of the seemingly unrelated regression (SUR) model used to analyze factors influencing both qualitative and quantitative mango postharvest losses. The Prusch-Pagan Chi-square test was employed to assess the model fit, and the significant chi-square results at the 1% level indicate contemporaneous correlation among the residuals of the two equations. This confirms that the SUR model is the best fit for the data."
- **Table 4 ("Result of SURE on determinants of quantitative and qualitative mango postharvest losses", note: `n = 297`):**
  Lists the exact same 14 independent variables plus `_cons` in both columns (`Qualitative loss` and `Quantitative loss`): `Sex`, `Age`, `Marital status`, `Household size`, `Land ownership`, `Years of education`, `Mango farm size`, `Access to market information`, `Experience`, `FBO membership`, `Access to extension Services`, `Access to credit`, `Type of laborer`, `Quantity of harvest (50 kg box)`.

### Why It Is Inconsistent with SUR Theory
- **Read:** Both equations are estimated on the same sample ($n = 297$) with the identical set of 14 regressors plus intercept ($X_1 = X_2$). No cross-equation parameter restrictions are imposed, and no cross-equation Wald tests are conducted.
- **Computed from tables:** Not applicable (no OLS column is printed alongside Table 4).
- **Inferred:** By Zellner's (1962) equivalence theorem, when $X_1 = X_2$ on a common sample, the SUR (FGLS) estimator is **algebraically identical** to equation-by-equation OLS—both point estimates and asymptotic standard errors are identical, regardless of how large or statistically significant the Breusch–Pagan residual correlation is. Cross-equation residual correlation does **not** violate OLS assumptions, does **not** make OLS unsuitable, and does **not** make SUR a better fit when the regressors are identical.

---

## Case 2: Karki Nepal et al. (2025) — Identical Regressors in Two Agricultural-Extension SUR Systems

- **Citation:** Karki Nepal, A., Choudhary, D., Pandit, N. R., & Khanal, N. (2025). Impact of training and digital extension services on agricultural technology adoption and rice yields. *PLOS ONE*, 20(12), e0337456.
- **DOI / URL:** `https://doi.org/10.1371/journal.pone.0337456` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC12680215/`
- **Classification:** False efficiency / unnecessary SUR claim with identical regressors.
- **Confidence:** High.
- **Evidence PNGs:** `cases/evidence/karki_nepal_2025_p8_sur_methods.png`, `cases/evidence/karki_nepal_2025_p13_table5_sur.png` (from `cases/_work/PMC12680215.pdf`; full regressor list also verified in `cases/_work/PMC12680215_s001.docx`).

### Exact Quotes (Read)
- **Methods, Section 2.3.3.2 ("Robustness", p. 8):**
  > "The split applications of urea at different states of rice plant growth are inter-dependent and the decision needs to be made at the beginning of the crop establishment. Therefore, we use a seemingly unrelated regression (SUR) model, which accounts for three possible but interdependent decisions that farmers can make, represented by Y1, Y2 and Y3."
- **Results, Robustness check (p. 13, introducing Table 5):**
  > "As indicated in the methods section, the decisions to apply majority of farm inputs including urea at different stages of rice plant growth are not independent of each other. ... The choice of seed varieties is also interdependent. Therefore, we estimated three interdependent equations for SAU and two equations for seed varieties using two separate seemingly unrelated regressions (SURs). Table 5 reports these two sets of SUR results..."
- **Supplementary Information, S1 Table (`journal.pone.0337456.s001.docx`):**
  All five columns (`Urea land prep 21days`, `Urea21 50days`, `Urea_all stages`, `Hybrid rice`, `OPV rice`) have `Observations = 1,396` and the **exact same 23 regressors** plus `Constant` (`Agricultural extension training`, `Access to digital agri-extension services`, `Control-in subsample`, `Travel to get fertilizer more than once`, `Female respondent`, `Respondent's age`, `Hill dalit`, `Madheshi`, `Hill Janajati`, `Terai Janajati`, `Number of household members`, `Farm experience (years)`, `Female land ownership`, `Respondent's years of schooling`, `Share of land for rice cultivation`, `Canal irrigation`, `Canal and deep tubewell irrigation`, `Number of land parcels`, `Less fertile land`, `Use of mini-tiller`, `Use of thresher`, `Enough fertilizer available`, `Distance between household & cooperative`).

### Why It Is Inconsistent with SUR Theory
- **Read:** Both SUR systems (3 urea-application equations and 2 seed-choice equations) use the identical covariate vector and identical sample ($N = 1{,}396$) in every equation. No cross-equation hypothesis tests are reported in Table 5 or S1 Table.
- **Inferred:** Because $X_1 = X_2 = X_3$ (for urea) and $X_1 = X_2$ (for seeds) on the same sample, neither SUR system "accounts for" interdependence in any way that alters the estimates or standard errors relative to separate OLS regressions. Running SUR here is algebraically equivalent to five separate linear probability models estimated by OLS.

---

## Case 3: Memmott (2025) — False Omitted-Variable-Bias Claim + Undisclosed Sample Drop in SUR

- **Citation:** Memmott, T. (2025). The impact of material hardship severity and frequency on health outcomes: Evidence from New York City. *PLOS ONE*, 20(10), e0335790.
- **DOI / URL:** `https://doi.org/10.1371/journal.pone.0335790` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC12574881/`
- **Classification:** False OVB claim + undisclosed sample difference (listwise deletion).
- **Confidence:** High.
- **Evidence PNG:** `cases/evidence/memmott_2025_p12_sur_claim.png` (from `cases/_work/PMC12574881.pdf`; S2 Table verified directly from `cases/_work/PMC12574881_s003.docx`).

### Exact Quotes (Read)
- **Results / Robustness (p. 12):**
  > "Further, there may be concern that, across the three health models, there are common unobserved factors that influence results in the same direction (like chronic health conditions), leading to biased estimates. To account for this, Seemingly Unrelated Regression (SUR) models are run to model potential interdependence and resulting correlation in error terms across all three outcomes. Results, displayed in S2 Table, remain robust and are similar to the estimates in Fig 2 above, suggesting that results are not substantively driven by unobserved factors jointly affecting health outcomes."
- **Main models sample sizes (pp. 8–10):**
  - Fig 2 (General Health Rating, logistic regression, borough-clustered SEs): `N = 10,493`.
  - Fig 3 (Life Rating and Distress scale, OLS, borough-clustered SEs): `N = 10,547`. Reported text OLS estimates (p. 9): medical hardship on life rating $\beta = -0.75$ ($p < 0.001$); severe financial hardship on life rating $\beta = -1.69$ ($p < 0.001$); moderate energy hardship on distress $\beta = 1.77$ ($p = 0.001$).
- **S2 Table (`journal.pone.0335790.s003.docx`, "Seemingly Unrelated Regression Predicting Health Outcomes"):**
  - `Observations = 10,326` across all three columns (`General Health Rating`, `Life Rating`, `Distress scale`); note states `Robust standard errors in parentheses`.
  - Reported SUR estimates: medical hardship on life rating `-0.769*** (0.048)`; severe financial hardship on life rating `-1.679*** (0.058)`; moderate energy hardship on distress `1.728*** (0.127)`.

### Why It Is Inconsistent with SUR Theory
- **Computed from tables:**
  - Sample size shrinks by **221 observations** ($10{,}547 - 10{,}326 = 221$, or 2.1%) relative to the OLS regressions in Fig 3, and by **167 observations** ($10{,}493 - 10{,}326 = 167$) relative to Fig 2, without disclosure in the main text.
  - Coefficient shifts between OLS (Fig 3 text) and SUR (S2 Table): medical hardship on life rating moves from $-0.75$ to $-0.769$; severe financial hardship on life rating moves from $-1.69$ to $-1.679$; moderate energy hardship on distress moves from $1.77$ to $1.728$.
- **Inferred:** This is a double error:
  1. **SUR cannot test or cure omitted-variable bias.** If an omitted variable (such as chronic health conditions) is correlated with material hardship, both OLS and SUR are identically biased—SUR only models the covariance matrix of the disturbances, not correlation between $X$ and $\varepsilon$.
  2. **Identical regressors $\implies$ SUR = OLS on a common sample.** Because all three health equations share the exact same hardship indicators, sociodemographic controls, and fixed effects, linear SUR cannot change the point estimates on the same sample. The small differences between the OLS text numbers and S2 Table arise solely from **undisclosed listwise deletion** (dropping 221 observations missing any of the three outcomes) and switching the SE estimator (from borough-clustered to unclustered robust SEs).

---

## Case 4: Ţarcă, Țarcă, & Moscalu (2024) — Parks / Panel EGLS Cross-Section SUR Overconfidence ($N=13, T=21$)

- **Citation:** Ţarcă, V., Țarcă, E., & Moscalu, M. (2024). Social and Economic Determinants of Life Expectancy at Birth in Eastern Europe. *Healthcare*, 12(11), 1148.
- **DOI / URL:** `https://doi.org/10.3390/healthcare12111148` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC11171643/`
- **Classification:** Parks FGLS / Panel SUR overconfidence ($T$ not $\gg N$; $T/N = 1.62$).
- **Confidence:** High.
- **Source verified:** Europe PMC full-text JATS XML (`PMC11171643`; MDPI direct PDF returned HTTP 403 to automated clients).

### Exact Quotes and Tables (Read)
- **Sample (Abstract & Methods):** 13 Eastern European countries ($N = 13$) over 2000–2020 ($T = 21$, balanced panel $NT = 273$).
- **Methods (Section 2):**
  > "By using OLS at the initial stage of each individual-specific equation, the SUR technique yields a workable GLS estimator. This estimator includes consistent estimates of the parameters, such as the $N \cdot (N+1)/2$ separate entries in the error covariance matrix. As a result, the resultant $\beta_i$ estimator is asymptotically efficient and consistent. SUR (seemingly unrelated regression) suggests a method for estimating panel data models with a large number of time periods but few cross-sectional units. GLS improves statistical efficiency and reduces the risk of drawing inadequate inferences compared to weighted least squares methods and conventional least squares [45]."
- **Results (Tables 6, 8, and 9; EViews output):**

| Variable | Table 6: FE OLS Coef. (SE) | Table 6: FE OLS $t$-stat | Table 8: Panel EGLS Cross-section SUR Coef. (SE) | Table 8: SUR $t$-stat | SE Ratio (OLS / SUR) |
|---|---|---|---|---|---|
| Health expenditure | `0.43795` (`0.09725`) | `4.50` | `0.37579` (`0.02405`) | `15.62` | **4.04×** |
| Doctors per 1,000 | `0.09840` (`0.02897`) | `3.40` | `0.08775` (`0.00498`) | `17.63` | **5.82×** |
| GDP per capita | `0.00021` (`0.00002`) | `12.08` | `0.00018` (`0.00001`) | `18.91` | **~2.0×** |
| CO2 per capita | `−0.26070` (`0.06844`) | `−3.81` | `−0.23972` (`0.01641`) | `−14.61` | **4.17×** |

- **Table 9 ("Residual cross-section dependence tests", footnote: "Null hypothesis: No cross-section dependence (correlation) in weighted residuals"):**
  - Breusch–Pagan LM = `13.80523` (df = 78, `Prob. = 1.0000`); Pesaran CD = `0.30217` (`Prob. = 0.7625`).
  - Text claim: *"As can be seen from Table 9, both tests fail to reject the null hypothesis of no cross-sectional dependence (p = 1.00 and p = 0.76). Thus, we can presume that in our fixed-effects model with LEB as the dependent variable using GLS with SUR weights, the cross-sectional dependence is no longer present."*

### Why It Is Inconsistent with SUR / Parks Theory
- **Computed from tables:**
  - With $N = 13$, the unconstrained cross-sectional error covariance matrix $\Sigma$ has $N(N+1)/2 = 13 \times 14 / 2 = \mathbf{91}$ free parameters, estimated from only $T = 21$ time periods ($T/N = 1.62$, or just $21 \times 13 / 91 = 3.0$ observations per covariance parameter, even before accounting for 13 country fixed effects and 4 slopes).
  - Moving from FE OLS (Table 6) to Panel EGLS Cross-section SUR (Table 8) shrinks standard errors by **2.0× to 5.82×** and inflates $|t|$-statistics from `3.4–12.1` to `14.6–18.9`—a textbook manifestation of **Beck & Katz (1995)** finite-sample FGLS overconfidence when $T$ is not much larger than $N$.
- **Inferred:** The authors explicitly invoke the large-$T$, small-$N$ justification ("a large number of time periods but few cross-sectional units") and claim GLS "reduces the risk of drawing inadequate inferences," yet apply Parks/cross-section SUR at $T/N = 1.62$—precisely the regime where Beck & Katz (1995) demonstrated that estimated GLS standard errors understate true sampling variability by 200%–500%. Moreover, testing cross-sectional dependence on the *GLS-whitened* residuals (Table 9) is tautological: pre-multiplying residuals by $\hat{\Sigma}^{-1/2}$ mechanically drives their sample cross-correlation toward zero (`p = 1.0000`).

---

## Case 5: Wu, Nguyen, & Nguyen (2022) — Impossible `xtgls, panels(correlated)` ($N > T$) and Silent Collapse to Pooled OLS

- **Citation:** Wu, S.-W., Nguyen, M.-T., & Nguyen, P.-H. (2022). Does loan growth impact on bank risk? *Heliyon*, 8(8), e10319.
- **DOI / URL:** `https://doi.org/10.1016/j.heliyon.2022.e10319` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC9421396/`
- **Classification:** Parks FGLS impossibility ($N > T$) + undisclosed estimator mismatch (GLS columns in Tables 4–5 are actually pooled OLS).
- **Confidence:** High.
- **Source verified:** Europe PMC full-text JATS XML (`PMC9421396`; Elsevier/PMC PDF blocked automated download).

### Exact Quotes and Tables (Read)
- **Sample (Section 3):**
  > "After the data is cleaned, 29 banks of complete data from 2010 to 2020." ($N = 29$, $T = 11$, $NT = 319$.)
- **Methodology (Section 3, Eqs. 10–11):**
  > "xtgls uses feasible generalized least squares to fit panel-data linear models. This command enables estimation in the presence of AR (1) autocorrelation within panels as well as cross-sectional correlation and heteroskedasticity between panels. ... Panels must have the same number of observations to construct a model with cross-sectional correlation (panels (correlated)) (be balanced). In addition to having various scale variances, we may wish to suppose that the error terms of panels are interrelated [40, 41]. Include the panels (correlated) option to specify the variance structure, which is given by Eq. (10)... GLS result is given in Eq. (11): $\hat{\beta}_{GLS} = (X'\hat{\Psi}^{-1}X)^{-1}X'\hat{\Psi}^{-1}y$, $\widehat{Var}(\hat{\beta}_{GLS}) = (X'\hat{\Psi}^{-1}X)^{-1}$."
- **Table 4 ("Regression result for ETA", `Observations = 319`) and Table 5 ("Regression result for ROA", `Observations = 319`):**

| Table / Variable | OLS Coef. (SE) | GLS Coef. (SE) | Ratio: GLS SE / OLS SE |
|---|---|---|---|
| **Table 4 (ETA): `LG`** | `-0.0266**` (`0.0105`) | `-0.0266**` (`0.0104`) | `0.9905` |
| **Table 4 (ETA): `LIQ`** | `0.0623***` (`0.0154`) | `0.0623***` (`0.0153`) | `0.9935` |
| **Table 4 (ETA): `CI`** | `0.000704**` (`0.000345`) | `0.000704**` (`0.000342`) | `0.9913` |
| **Table 4 (ETA): `SIZE`** | `-0.0255***` (`0.00151`) | `-0.0255***` (`0.00150`) | `0.9934` |
| **Table 4 (ETA): `Constant`** | `0.889***` (`0.0466`) | `0.889***` (`0.0463`) | `0.9936` |
| **Table 5 (ROA): `LG`** | `0.00928***` (`0.00210`) | `0.00928***` (`0.00208`) | `0.9905` |
| **Table 5 (ROA): `LIQ`** | `0.00586*` (`0.00308`) | `0.00586*` (`0.00306`) | `0.9935` |
| **Table 5 (ROA): `CI`** | `6.99e-05` (`6.89e-05`) | `6.99e-05` (`6.83e-05`) | `0.9913` |
| **Table 5 (ROA): `SIZE`** | `0.000172` (`0.000301`) | `0.000172` (`0.000298`) | `0.9900` |
| **Table 5 (ROA): `Constant`** | `-0.00259` (`0.00930`) | `-0.00259` (`0.00923`) | `0.9925` |

### Why It Is Inconsistent with SUR / Parks Theory
- **Computed from tables:**
  1. For $N = 29$ banks and $T = 11$ years, the $29 \times 29$ contemporaneous error covariance matrix $\hat{\Sigma}$ has rank at most $T = 11 < 29$ and is **strictly singular**; $\hat{\Psi}^{-1}$ in Eq. (11) does not exist, and Stata's `xtgls ..., panels(correlated)` refuses to execute when $T < N$.
  2. In both Table 4 (`ETA`) and Table 5 (`ROA`), every single GLS point estimate is **identical to OLS to all 3 reported significant digits**, and every single GLS SE equals the OLS SE multiplied by $\mathbf{0.9921} = \sqrt{(319 - 5)/319}$ (within 3-digit rounding).
- **Inferred:** In Stata, running `xtgls y x1 x2 x3 x4` **without** `panels(correlated)`, `panels(heteroskedastic)`, or `corr(ar1)` defaults to `panels(iid) corr(independent)`—which is literally **pooled OLS** using the asymptotic $1/N$ variance divisor instead of OLS's $1/(N-K)$ divisor (scaling SEs by $\sqrt{(N-K)/N} = \sqrt{314/319} = 0.99213$). Thus, the paper's methodology specifies an impossible Parks FGLS estimator ($N=29 > T=11$), while Tables 4 and 5 silently report default `xtgls` = pooled OLS. (In Table 3, `NPL`, the GLS column differs from OLS, indicating some non-default option such as `panels(heteroskedastic)` or `corr(ar1)` was used there—still not `panels(correlated)`.)

---

## Case 6: Rahman, Rana, & Khanam (2022) — Parks FGLS with $N > T$ ($N=31, T=18$) and Self-Contradictory Text

- **Citation:** Rahman, M. M., Rana, R., & Khanam, R. (2022). Determinants of life expectancy in most polluted countries: Exploring the effect of environmental degradation. *PLOS ONE*, 17(1), e0262802.
- **DOI / URL:** `https://doi.org/10.1371/journal.pone.0262802` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC8782287/`
- **Classification:** Parks FGLS with $N > T$ / overconfident SEs + internal text contradiction.
- **Confidence:** High.
- **Evidence PNGs:** `cases/evidence/rahman_2022_p6_parks_fgls_claim.png`, `cases/evidence/rahman_2022_p8_tables4_5_pcse_fgls.png` (from `cases/_work/PMC8782287.pdf`).

### Exact Quotes and Tables (Read)
- **Sample (p. 7–8):** 31 most polluted countries ($N = 31$) over 18 years, 2000–2017 ($T = 18$, balanced panel $N \times T = 558$).
- **Methods (p. 6):**
  > "Parks [69] proposes Feasible Generalized Least Squares (FGLS), which is efficient in overcoming group-wise heteroscedasticity, time-invariant cross-sectional dependence and serial correlations. ... The PCSE correction facilitates in avoiding statistical overconfidence, which is often connected with the feasible generalized least-square estimator where the total periods are smaller than total sample countries [70, 76]."
- **Discussion of limitations (p. 11):**
  > "Fourth, cross-sectional dependence, heteroscedasticity and autocorrelation were found in the panel data. To address this last limitation, this study used appropriate estimation methods, PCSE and FGLS regressions."
- **Table 4 (PCSE, p. 8) vs. Table 5 (FGLS, p. 8), both `N = 558` (parentheses report $z$-statistics):**

| Variable | Table 4: PCSE Coef. ($z$-stat) | Table 5: FGLS Coef. ($z$-stat) | Implied SE Ratio (PCSE / FGLS) |
|---|---|---|---|
| `lnGDP` | `0.013` (`4.39***`) | `0.022` (`10.49***`) | **1.41×** ($z$ jumps 2.39×) |
| `lnCO2` | `-0.011` (`-7.83***`) | `-0.011` (`-7.97***`) | **1.02×** |
| `lnHEX` | `0.024` (`6.07***`) | `0.012` (`6.57***`) | **2.16×** |
| `lnWAT` | `0.206` (`37.61***`) | `0.162` (`15.29***`) | `0.52×` |
| `lnSAN` | `0.020` (`4.62***`) | `0.042` (`9.78***`) | **1.01×** ($z$ jumps 2.12×) |

### Why It Is Inconsistent with SUR / Parks Theory
- **Read:** The authors explicitly recognize on p. 6 that FGLS suffers from "statistical overconfidence... where the total periods are smaller than total sample countries" ($T < N$). Yet with $N = 31 > T = 18$, they still present FGLS in Table 5 as an "appropriate estimation method" to address cross-sectional dependence, heteroscedasticity, and autocorrelation.
- **Inferred:** Parks (1967) FGLS with cross-sectional correlation is **mathematically singular** when $N = 31 > T = 18$ ($\text{rank}(\hat{\Sigma}) \le 18 < 31$). Consequently, Table 5 could not have been estimated with full cross-sectional correlation (it must have dropped `panels(correlated)` for `panels(heteroskedastic)` without disclosing this, contradicting the claim on p. 6 and p. 11 that FGLS addresses cross-sectional dependence), while still exhibiting sharply inflated $z$-statistics on `lnGDP` (`10.49` vs. `4.39`) and `lnSAN` (`9.78` vs. `4.62`).

---

## Case 7: Hasan, Politsidis, & Sharma (2021) — Misuse of SUR for Simultaneous Equations + Undisclosed Fixed-Effects Omission

- **Citation:** Hasan, I., Politsidis, P. N., & Sharma, Z. (2021). Global syndicated lending during the COVID-19 pandemic. *Journal of Banking & Finance*, 133, 106121. (Also circulated as MPRA Paper No. 106942.)
- **DOI / URL:** `https://doi.org/10.1016/j.jbankfin.2021.106121` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC8843416/` | `https://mpra.ub.uni-muenchen.de/106942/1/MPRA_paper_106942.pdf`
- **Classification:** Other (misuse of SUR as a simultaneous-equations estimator) + undisclosed specification change (dropped fixed effects).
- **Confidence:** High.
- **Evidence PNGs:** `cases/evidence/hasan_2021_mpra_p24_sur_claim.png`, `cases/evidence/hasan_2021_mpra_p52_table3_ols.png`, `cases/evidence/hasan_2021_mpra_p72_tableA4_sur.png` (from `cases/_work/PMC8843416_mpra106942.pdf`; verified identical to the published JBF XML `PMC8843416`).

### Exact Quotes and Tables (Read)
- **Main text (Section 4.2 / MPRA p. 24):**
  > "We further run a seemingly unrelated regression (SUR) model that accounts for the simultaneous setting of the price and non-price loan terms by the lending banks at the time of the loan origination (Gropp, Gruendl and Guettler, 2014). In this setting, we estimate a system of regressions, where in addition to AISD, several different loan terms, namely Loan amount, Maturity, and Collateral, and our COVID-19 exposure measures (Bank COVID-19 exposure and Firm COVID-19 exposure) are regressed on the same set of regressors in our baseline equation (including the AISD). Results in Appendix Table A4 confirm the robustness of our baseline OLS estimates."
- **Table A4 caption (MPRA p. 72 / JBF Appendix):**
  > "The estimation method is FGLS. Different specifications include a system of regression equations to control for the simultaneous determination of loan terms in each loan facility (only the estimates from the regressions where the dependent variable is AISD are reported). In each regression, the set of regressors is the same as in the regression for AISD (including AISD and excluding the variable that acts as regressand in the respective equation)."
- **Table 3 (OLS, col. 3, `Observations = 4,117`, `Fixed effects = Y`) vs. Table A4 (SUR/FGLS, `Observations = 4,117`, no `Fixed effects` row):**

| Variable | Table 3 (OLS, col. 3) | Table A4 (SUR, col. 1: AISD + Bank exp.) | Table A4 (SUR, col. 3: + Firm exp. + Loan amt) | Table A4 (SUR, col. 5: 6-eq. system) |
|---|---|---|---|---|
| `Bank COVID-19 exposure` | `30.836***` `[3.291]` | `31.664***` `[7.990]` | `19.855***` `[5.019]` | `21.516***` `[5.439]` |
| `Firm COVID-19 exposure` | `8.924**` `[2.305]` | `6.824***` `[2.723]` | `17.699***` `[7.089]` | `18.210***` `[7.294]` |
| `Loan amount` | `-9.891***` `[-7.396]` | `-10.048***` `[-8.121]` | `-19.975***` `[-16.275]` | `-19.033***` `[-15.510]` |
| `Maturity` | `7.714***` `[3.096]` | `8.903***` `[3.985]` | `12.983***` `[5.814]` | `12.307***` `[5.530]` |
| `Collateral` | `54.832***` `[10.205]` | `56.327***` `[22.178]` | `54.938***` `[21.632]` | `97.491***` `[40.399]` |
| `Bank size` | `-397.289***` | `-2.954*` | `-2.799*` | `-1.924` |
| `Constant` | `6,031.291***` `[3.270]` | `467.159***` `[15.387]` | `607.382***` `[20.061]` | `537.619***` `[17.765]` |

### Why It Is Inconsistent with SUR Theory
- **Computed from tables:**
  1. Adding each loan term as a dependent variable in the SUR system while keeping it on the RHS of the `AISD` equation causes its own coefficient in the `AISD` equation to **nearly double** and its $t$-statistic to explode: `Loan amount` jumps from `-10.157` (col. 2) to `-19.975` (`t = -16.28`) the moment `Loan amount` becomes an equation (col. 3); `Maturity` jumps from `12.983` (col. 3) to `20.294` (`t = 9.10`) when `Maturity` enters as an equation (col. 4); `Collateral` jumps from `53.278` (col. 4) to `97.491` (`t = 40.40`) when `Collateral` enters as an equation (col. 5).
  2. Between Table 3 (OLS) and Table A4 (SUR col. 1), `Bank size` changes by two orders of magnitude (`-397.289***` → `-2.954*`), `Constant` drops from `6,031.291` to `467.159`, and the `Fixed effects` row disappears despite the caption claiming "the set of regressors is the same as in the regression for AISD."
- **Inferred:** SUR (FGLS) is **not** a simultaneous-equations estimator—it requires strictly exogenous regressors in every equation. Placing $y_2$ on the RHS of $y_1$'s equation and $y_1$ on the RHS of $y_2$'s equation without exclusion restrictions or instruments (3SLS/IV) violates exogeneity and induces severe simultaneity bias (mechanically visible as the ~2× jump in each variable's coefficient the exact column it becomes an endogenous equation). In addition, Table A4 silently omits the baseline bank/year/country fixed effects and switches from bank-clustered SEs to unclustered FGLS SEs.

---

## Candidates Checked That Turned Out FINE

Recording legitimate SUR / Parks FGLS uses verified during screening:

1. **Xu, C., Pang, J., & Li, Z. (2026).** Perceived Communication and Cooperation with Physicians and Nurses and Occupational Outcomes Among Medical Social Workers in China: A Cross-Sectional Study. *Healthcare*, 14(13), 1839. DOI: `10.3390/healthcare14131839` (`PMC13360703`).
   - **Why it is fine:** Uses SUR with the same covariate set across four outcomes **specifically to conduct cross-equation Wald tests** (Table A5, Panel B)—the canonical legitimate use of SUR with identical regressors. Explicitly discloses that SUR requires a common complete-case sample (`N = 236` vs. `237–238` in main OLS), and makes no false efficiency claim. *(Minor note: Table A5 SUR robust SEs are 11%–14% smaller than Table 2 OLS SEs, e.g., `0.0598` vs. `0.068` for self-rated service quality, consistent with an asymptotic $1/N$ vs. small-sample $1/(N-K)$ degrees-of-freedom convention given $N=236$ and city fixed effects.)*

2. **Chirikov, I., Semenova, T., Maloshonok, N., Bettinger, E., & Kizilcec, R. F. (2020).** Online education platforms scale college STEM instruction with equivalent learning outcomes at lower cost. *Science Advances*, 6(15), eaay5324. DOI: `10.1126/sciadv.aay5324` (`PMC7141827`).
   - **Why it is fine:** Estimates treatment effects on all three outcomes using standard OLS (Table 3) and uses Zellner's SUR **only** for a joint cross-equation covariate balance chi-square test across baseline variables. Completely consistent with SUR theory.

3. **Ter Meulen, D. P., et al. (2026).** Cost-effectiveness of cast treatment vs. surgery in elderly patients with substantially displaced intra-articular distal radius fractures: A trial-based economic evaluation. *PLOS ONE*, 21(1), e0339489. DOI: `10.1371/journal.pone.0339489` (`PMC12857965`).
   - **Why it is fine (with caveat):** Claims SUR provides more efficient estimates of $\Delta C$ and $\Delta E$ than OLS, and states *"These differences were corrected for baseline scores of the outcome as well as age."* In trial-based cost-effectiveness analyses, adjusting the cost equation for baseline cost and the effect equation for baseline PRWE/utility yields **different regressors across equations**, where SUR genuinely gains efficiency over OLS. *(Caveat: exact equation-by-equation regressor lists are not printed in the paper, so this classification relies on the methods sentence.)*

4. **Rani, T., Amjad, M. A., Asghar, N., & Rehman, H. U. (2022).** Revisiting the environmental impact of financial development on economic growth and carbon emissions: evidence from South Asian economies. *Clean Technologies and Environmental Policy*, 24(9), 2957–2965. DOI: `10.1007/s10098-022-02360-8` (`PMC9294785`).
   - **Why it is fine:** Uses Parks (1967) FGLS on $N = 6$ South Asian countries over $T = 31$ years (1990–2020), giving $T/N = 5.17$ (21 covariance parameters estimated from 186 panel observations). This is well within the $T \gg N$ regime where Parks FGLS is nonsingular and Beck–Katz finite-sample SE deflation is small.
