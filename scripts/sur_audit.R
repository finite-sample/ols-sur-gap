# Reusable R helpers for auditing OLS vs. SUR replications.
# Implements the four standardized diagnostics:
#   1. Own-sample OLS vs. common-sample OLS vs. SUR (dfk and default divisor N)
#   2. MCAR balance check (Welch t-tests on dropped vs. retained rows)
#   3. Small-sample degrees-of-freedom significance flips (dfk+t vs. N+z)
#   4. Pairs-bootstrap robust Hausman test of H0: beta_OLS_cc == beta_SUR

suppressPackageStartupMessages({
  library(systemfit)
  library(haven)
})

fit_ols_sur_pair <- function(eq_list, data) {
  ols_fit <- systemfit(eq_list, method = "OLS", data = data)
  sur_dfk <- systemfit(
    eq_list,
    method = "SUR",
    data = data,
    methodResidCov = "geomean",
    maxit = 1
  )
  sur_n <- systemfit(
    eq_list,
    method = "SUR",
    data = data,
    methodResidCov = "noDfCor",
    maxit = 1
  )
  list(ols = ols_fit, sur_dfk = sur_dfk, sur_n = sur_n)
}

bootstrap_hausman <- function(eq_list, data, param_names, n_boot = 300, seed = 42) {
  set.seed(seed)
  base <- fit_ols_sur_pair(eq_list, data)
  d_hat <- coef(base$ols)[param_names] - coef(base$sur_dfk)[param_names]
  n <- nrow(data)
  diffs <- matrix(NA_real_, nrow = n_boot, ncol = length(param_names))
  for (b in seq_len(n_boot)) {
    idx <- sample.int(n, size = n, replace = TRUE)
    fb <- fit_ols_sur_pair(eq_list, data[idx, , drop = FALSE])
    diffs[b, ] <- coef(fb$ols)[param_names] - coef(fb$sur_dfk)[param_names]
  }
  cov_b <- stats::cov(diffs)
  stat <- as.numeric(t(d_hat) %*% solve(cov_b, d_hat))
  pval <- 1 - stats::pchisq(stat, df = length(param_names))
  se_b <- sqrt(diag(cov_b))
  list(
    stat = stat,
    df = length(param_names),
    pval = pval,
    table = data.frame(
      param = param_names,
      b_ols = coef(base$ols)[param_names],
      b_sur = coef(base$sur_dfk)[param_names],
      diff = d_hat,
      boot_se = se_b,
      z_boot = d_hat / se_b,
      row.names = NULL
    )
  )
}

mcar_balance <- function(df, dropped_flag, vars) {
  rows <- lapply(vars, function(v) {
    a <- df[[v]][dropped_flag]
    b <- df[[v]][!dropped_flag]
    a <- a[!is.na(a)]
    b <- b[!is.na(b)]
    if (length(a) < 3 || length(b) < 3) {
      return(NULL)
    }
    tt <- stats::t.test(a, b)
    data.frame(
      var = v,
      mean_dropped = mean(a),
      mean_kept = mean(b),
      diff = mean(a) - mean(b),
      t_stat = as.numeric(tt$statistic),
      p_val = tt$p.value
    )
  })
  do.call(rbind, rows)
}
