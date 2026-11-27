# When OLS and SUR Disagree

*Revised draft of the [May 2024 Gojiberries post](https://www.gojiberries.io/when-ols-and-sur-disagree/).
Numbers come from [`scripts/grunfeld_cases.py`](../scripts/grunfeld_cases.py),
which re-estimates Zellner's (1962) original example.*

Seemingly unrelated regressions (SUR) estimates several regression equations
at once. Each equation could be fit on its own by ordinary least squares (OLS).
SUR adds one piece of information: the errors of different equations, measured
on the same unit at the same time, may be correlated. When a shock raises
General Electric's investment above what its fundamentals predict, it may also
raise Westinghouse's. SUR estimates that correlation and uses it to reweight
the data, which is generalized least squares (GLS) on the stacked system.

A useful way to see what SUR does: the residual from one equation is a noisy
measurement of the shock hitting the other. SUR in effect uses each equation's
residuals to soak up part of the other equations' noise (Telser 1964). That
picture explains when the two estimators agree, when they rightly disagree, and
when a disagreement is a warning.

## When they must agree

OLS and SUR give the *same coefficients and the same standard errors* when
either:

1. every equation has the same regressors and is fit on the same rows, or
2. the errors are uncorrelated across equations.

The first case is often misdescribed as "same estimates, but SUR is more
precise." It is not more precise. If every equation contains the same
regressors, the other equations' residuals are, by construction, uncorrelated
with every regressor in yours. There is nothing for them to contribute. In the
Grunfeld data, putting all four regressors in both equations gives identical
coefficients and identical standard errors to four decimals (case B). If your
software shows slightly smaller SUR standard errors here, check the
degrees-of-freedom convention: Stata's `sureg` divides by *N* rather than
*N − k* unless you ask for `dfk`. That is bookkeeping, not efficiency.

A third case is less well known. If one equation's regressors are a subset of
another's, the *smaller* equation is unchanged by SUR; only the equation with
the extra regressors moves (Revankar 1974). In case C, General Electric's
coefficients and standard errors are exactly their OLS values, while
Westinghouse's, which now include General Electric's regressors, shift and
their standard errors fall by about 40 percent. So in a demand–supply pair
where only demand includes some variable *x₃*, SUR changes the demand
estimates and leaves supply alone.

The practical consequence: **if these conditions hold and your OLS and SUR
estimates differ, you have a bug, not a finding.** The usual culprits are
different samples, different weights, or controls that differ in ways you did
not intend.

## Differences that are supposed to happen

When equations have different regressors and their errors are correlated, SUR
uses information OLS ignores, and the estimates move. In Zellner's original
specification each firm's investment depends on its own market value and
capital stock, and the residual correlation is 0.77 (case A). SUR nearly
triples General Electric's intercept (−10.0 to −27.7) and cuts Westinghouse's
capital coefficient by a third (0.092 to 0.064).

Two qualifications. First, the textbook claim that SUR is the best linear
unbiased estimator applies when the error covariance is *known*. In practice it
is estimated, which makes the estimator nonlinear in the data. Feasible SUR is
consistent and, in large samples, efficient; it is unbiased in finite samples
only under conditions such as symmetric errors (Kakwani 1967). Second, the
gains can be modest. With 20 years of data and a correlation of 0.77, the
standard errors in case A shrink by only 5 to 8 percent, while the point
estimates move far more than that. A large movement with a small gain in
precision is worth a second look (see the last section).

Cross-equation restrictions are another legitimate source of difference. In a
demand system every equation may have the same regressors, so unrestricted SUR
equals OLS; imposing symmetry or homogeneity across equations is what makes
the joint estimator differ.

## Differences that signal a problem

**Different samples.** If one equation keeps rows another drops, separate OLS
regressions and SUR are fit to different data. Stata's `sureg` silently drops
any row missing in *any* equation, so the SUR table and the OLS table in the
same paper can describe different people. Aligning the samples restores
equality only when the regressors are also identical.

Aligning is not automatically the right fix, though. If the outcome in one
equation is missing more often when the outcome in another equation is high
(missing at random, given the observed outcome), complete-case OLS on that
equation is biased. A joint maximum-likelihood SUR that uses every available
row can be consistent in exactly that case (Schmidt 1977 treats unequal numbers
of observations). Dropping rows to match throws that information away.

**Misspecification.** Omitting a variable, mis-transforming a regressor, or
mishandling missing data biases the affected equation. OLS confines the damage
to that equation. SUR spreads it, because the biased equation's residuals now
help estimate the others. In case D, dropping capital from General Electric's
equation leaves Westinghouse's OLS estimates untouched, but its SUR capital
coefficient falls from 0.064 to 0.025, though nothing about Westinghouse
changed. This is the same trade-off as three-stage versus two-stage least
squares: system estimators buy efficiency with fragility.

**Too few periods for the covariance.** Feasible SUR has to estimate one
variance or covariance for every pair of equations. When the number of time
periods is not much larger than the number of equations, that estimate is
noisy, and treating it as known makes standard errors too small. Beck and Katz
(1995) showed this for Parks-style feasible GLS on political-economy panels,
which is why panel-corrected standard errors with OLS became the default in
that literature.

## How to read a gap

1. Check the equivalence conditions. If they hold, OLS and SUR must match;
   any gap is a sample, weight, or specification error.
2. If they do not hold, compare the two formally. Under correct specification
   both estimators are consistent, so a gap much larger than sampling error is
   evidence against the model (Hausman 1978), not a free efficiency gain.
3. Before trusting SUR standard errors, ask how many periods support each
   estimated covariance.

Efficiency gains never make up for misspecification. Fix the model, not the
estimator.
