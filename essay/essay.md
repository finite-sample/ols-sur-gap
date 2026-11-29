# When OLS and SUR Disagree

*Revised version of the [May 2024 Gojiberries post](https://www.gojiberries.io/when-ols-and-sur-disagree/),
grounded in Zellner's (1962) Grunfeld data ([`scripts/grunfeld_cases.py`](../scripts/grunfeld_cases.py))
and published replications ([`cases/README.md`](../cases/README.md),
[`cases/text_claims.md`](../cases/text_claims.md)).*

Seemingly unrelated regressions (SUR) estimates several linear equations
together rather than one at a time by ordinary least squares (OLS). The idea is
simple. Suppose you model investment at General Electric and Westinghouse over
the same 20 years. Each firm has its own equation, but common economic shocks
hit both firms in the same year, so their regression errors move together. The
residual from Westinghouse's equation is a noisy measurement of the shock
hitting General Electric, and vice versa. SUR estimates the covariance of those
errors across equations and uses it to reweight the stacked system by
generalized least squares (GLS). In effect, each equation borrows the other
equations' residuals as proxies to soak up part of its own unexplained noise
(Telser 1964).

That mechanism tells you immediately when OLS and SUR have to agree. If the
errors across equations are uncorrelated, the other equations' residuals carry
no information about your shock, so SUR reduces to equation-by-equation OLS.
The same thing happens when every equation contains the exact same regressors
on the exact same observations. In that case, the OLS residuals from equation 2
are orthogonal by construction to every regressor in equation 1, so adding them
cannot move a single slope or shrink a single standard error.

People routinely misstate this second result as "same coefficients, smaller
standard errors." It is not true: both the coefficients and the standard errors
are identical. In the Grunfeld data, putting both firms' market value and
capital stock into both equations produces OLS and SUR estimates and standard
errors that match to four decimal places. When software reports slightly
smaller SUR standard errors in this setting, the cause is almost always a
degrees-of-freedom convention. Stata's `sureg` divides residual sums of squares
by $N$ rather than $N - k$ unless you pass `dfk`, and it uses normal $z$
critical values unless you pass `small`. That bookkeeping matters in real
papers. In Philips, Rutherford, and Whitten's (2016) US federal budget system
($N = 48$, $k = 16$ per equation), omitting `dfk` and `small` shrinks every
standard error by $\sqrt{32/48} = 0.817$, or 18.4 percent. Out of 60 published
slopes, 20 are significant at the 5 percent level under Stata's defaults, but
only 13 remain significant under `sureg, dfk small`, the exact same count as
OLS. Five of the seven slopes that flip are common covariates where SUR itself
adds at most 0.2 percent in true precision.

A less familiar equivalence holds when one equation's regressors are a subset
of another's. Suppose the demand equation includes an extra variable $x_3$ that
the supply equation omits. The residuals from demand are orthogonal to all of
demand's regressors, which means they are also orthogonal to supply's smaller
set. As a result, SUR leaves the smaller equation at its exact OLS estimates
and standard errors, and only the larger equation moves (Revankar 1974). In the
Grunfeld data, giving Westinghouse all four regressors while leaving General
Electric with its own two keeps General Electric's coefficients and standard
errors unchanged, while Westinghouse's coefficients shift and its standard
errors drop by roughly 40 percent.

## When OLS and SUR rightly disagree

When equations have different regressors on a common sample and their errors
are correlated, SUR uses cross-equation information that OLS ignores. In
Zellner's (1962) original specification, each firm's investment depends only on
its own market value and capital stock, and the residual correlation between
General Electric and Westinghouse is 0.77. SUR moves General Electric's
intercept from $-10.0$ to $-27.7$ and lowers Westinghouse's capital slope from
0.092 to 0.064.

Even in this textbook case, two limits apply. First, GLS is the best linear
unbiased estimator only when the true error covariance matrix is known. Real
SUR estimates that covariance matrix from first-stage OLS residuals, making the
estimator nonlinear in the data. Feasible SUR is consistent and asymptotically
efficient, and it is unbiased in finite samples only under added conditions
such as symmetric errors (Kakwani 1967). Second, the precision gains are often
modest in small samples. With 20 years of data and an error correlation of
0.77, the Grunfeld standard errors fall by only 5 to 8 percent, while the point
estimates move much more than that.

Cross-equation parameter restrictions are the other legitimate reason for a
gap. In a demand system such as the Almost Ideal Demand System (Deaton and
Muellbauer 1980), every budget-share equation has the same price and
expenditure regressors, so unrestricted SUR collapses to OLS. Imposing Slutsky
symmetry or homogeneity across equations is what makes the system estimator
differ. (In asset pricing tests such as Gibbons, Ross, and Shanken 1989, the
regressors are also identical and the point estimates stay equal to OLS; the
system covariance enters only in the joint test across assets.)

## When a gap signals a problem

In practice, OLS and SUR often diverge for reasons that have nothing to do with
efficiency.

The most common is sample mismatch. Separate OLS regressions use every
available row for each outcome, whereas Stata's `sureg` silently drops any row
missing in any equation. When the two estimators run on different rows, their
coefficients can drift even when the algebra says they should match. Alexseev
and Dembitskyi (2024) estimate a seven-equation recursive mediation system with
`sureg`. On the common sample, SUR is algebraically identical to OLS to machine
precision (within $3 \times 10^{-14}$), because every mediator's residual lies
in the column space of the outcome equation's regressors. Yet listwise deletion
on a missing income variable drops 6.5 to 7.9 percent of respondents, shifting
the age coefficient on civic pride by 47 percent ($-0.063$ to $-0.033$). Magni
and Reynolds (2018) show a similar pattern in a four-party British election
model: the Green Party did not field candidates in 31 of 532 English
constituencies, so `sureg` drops those 31 seats from all four equations. Half
of the 55 percent shift in the headline Labour coefficient between own-sample
OLS ($-0.052$) and SUR ($-0.024$) comes from dropping those 31 constituencies
rather than from GLS reweighting.

Aligning the samples by dropping incomplete rows is not always the right fix,
either. If missingness in one outcome depends on the observed value of another
outcome (missing at random), complete-case OLS on the shorter equation is
biased because it selects on a correlated outcome. A full-information
maximum-likelihood SUR that keeps all available observations can remain
consistent in that case (Schmidt 1977; Conniffe 1985), whereas listwise
deletion throws that information away.

A second source of trouble is misspecification. Equation-by-equation OLS is
consistent for equation 1 as long as equation 1's regressors are uncorrelated
with its own error. SUR requires every equation's regressors to be uncorrelated
with every other equation's error (Wooldridge 2010). If one equation omits a
relevant variable or uses the wrong functional form, OLS keeps the bias inside
that equation, while SUR transmits it across the system through the estimated
error covariance. Dropping capital from General Electric's equation in the
Grunfeld data leaves Westinghouse's OLS estimates untouched, but Westinghouse's
SUR capital coefficient falls from 0.064 to 0.025 even though nothing in
Westinghouse's equation changed. System estimation trades robustness for
efficiency, just as three-stage least squares does relative to two-stage least
squares.

A third failure appears when the number of equations $N$ is large relative to
the number of time periods $T$. An unrestricted $N \times N$ error covariance
matrix has $N(N+1)/2$ distinct entries. When $T$ is not much larger than $N$,
those entries are estimated noisily, and inverting the noisy covariance matrix
produces standard errors that are far too small. Beck and Katz (1995) showed
that Parks-style feasible GLS on comparative political economy panels often
understated variability by 50 percent or more, which is why OLS with
panel-corrected standard errors replaced it. The mistake still shows up in
applied work. In Ţarcă, Țarcă, and Moscalu (2024), a panel cross-section SUR on
13 countries over 21 years ($T/N = 1.6$, estimating 91 covariance parameters
from 21 periods) shrinks standard errors by factors of 2 to 5.8 relative to
fixed-effects OLS, pushing the $t$-statistic on doctors per 1,000 people from
3.4 to 17.6. And when $N > T$, the sample covariance matrix is singular and
Parks FGLS cannot even be computed; Wu, Nguyen, and Nguyen (2022) specify
correlated panel FGLS for 29 banks over 11 years, yet their printed GLS
coefficients match OLS to all three digits and their standard errors equal OLS
times $\sqrt{314/319}$, showing that the estimation silently fell back to
pooled OLS.

All of this points to a simple diagnostic whenever OLS and SUR disagree. First
check whether they were allowed to disagree at all: if every equation shares
the same regressors and there are no cross-equation restrictions, any shift in
coefficients comes from a different sample or different controls, and any
difference in standard errors comes from degrees-of-freedom or robust-variance
conventions. If the regressors genuinely differ, both OLS and SUR are
consistent when the system is correctly specified, so a gap that is large
relative to sampling error is evidence of misspecification somewhere in the
system (Hausman 1978) rather than a gain in precision. And before trusting
smaller SUR standard errors, check how many time periods are supporting the
estimated covariance matrix.
