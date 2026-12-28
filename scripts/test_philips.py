"""Regression tests for the raw coefficients and the effects in the supplement."""

import subprocess
import unittest
from hashlib import sha256

import numpy as np
import pandas as pd
from case_philips_ajps2016 import (
    UK_OUTCOMES,
    UK_PATH,
    UK_PREDICTORS,
    US_OUTCOMES,
    US_PATH,
    US_PREDICTORS,
    WORK,
    compare,
    effects,
    fit,
    long_run,
    uk_model,
    us_model,
)
from scipy import stats

SUPPLEMENT = WORK / "dynamicpie_SI.pdf"
TESTS = ["p_sur_N_z", "p_sur_dfk_z", "p_sur_dfk_t", "p_ols_t"]


class Inference(unittest.TestCase):
    def test_ratio_uncertainty(self):
        # Gradient (2, 4) gives 4*9 + 16*1 + 16*(-2), including covariance.
        cov = np.array([[9, -2], [-2, 1]])
        effect, se = long_run(1, -0.5, cov)
        self.assertEqual(effect, 2)
        self.assertAlmostEqual(se**2, 20)
        with self.assertRaises(ValueError):
            long_run(1, 0, cov)

    def test_divisor_and_reference_are_distinct(self):
        data = pd.DataFrame(
            np.random.default_rng(16).normal(size=(25, 3)), columns=["a", "b", "x"]
        )
        fits = fit(data, ["a", "b"], ["x"], [])
        raw = compare(fits)
        transformed = effects(fits, ["a", "b"], ["x"])
        self.assertEqual(len(raw), 6)
        self.assertEqual(fits[-1], 20)
        for table in (raw, transformed):
            np.testing.assert_allclose(table.b_sur_N, table.b_sur_dfk)
            np.testing.assert_allclose(
                table.se_sur_N / table.se_sur_dfk, np.sqrt(20 / 24)
            )
            stat = abs(table.b_sur_dfk / table.se_sur_dfk)
            np.testing.assert_allclose(table.p_sur_dfk_z, 2 * stats.norm.sf(stat))
            np.testing.assert_allclose(table.p_sur_dfk_t, 2 * stats.t.sf(stat, 20))
        pd.testing.assert_series_equal(raw.loc["a_D_x"], transformed.loc["a_D_x"])
        self.assertNotIn("a_L_x", transformed.index)
        self.assertAlmostEqual(
            transformed.loc["a_long_x", "b_sur_N"],
            -raw.loc["a_L_x", "b_sur_N"] / raw.loc["a_L_y_a", "b_sur_N"],
        )


@unittest.skipUnless(US_PATH.exists(), "run case_philips_ajps2016.py for US data")
class Budget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fits = us_model()
        cls.years = fits[2].resids.index
        cls.raw = compare(fits)
        cls.table = effects(fits, US_OUTCOMES, US_PREDICTORS)

    def test_defense_baseline(self):
        self.assertEqual(list(self.years), list(range(1961, 2009)))
        self.assertEqual(len(self.raw), 60)
        self.assertEqual(len(self.table), 60)
        self.assertEqual((self.raw[TESTS] < 0.05).sum().tolist(), [20, 16, 13, 13])
        self.assertEqual((self.table[TESTS] < 0.05).sum().tolist(), [19, 16, 13, 14])
        hits = self.raw[TESTS] < 0.05
        self.assertEqual((hits.p_sur_dfk_t & hits.p_ols_t).sum(), 12)
        self.assertEqual(
            set(hits.index[hits.p_sur_dfk_t != hits.p_ols_t]),
            {"incstypie_L_aged_dr", "interestpie_L_aged_dr"},
        )
        raw = self.raw.loc["incstypie_L_pctgdpchange"]
        effect = self.table.loc["incstypie_long_pctgdpchange"]
        self.assertAlmostEqual(raw.b_sur_N, 5.29631, places=5)
        self.assertAlmostEqual(raw.p_sur_N_z, 0.01736, places=5)
        self.assertAlmostEqual(effect.b_sur_N, 32.354, places=3)
        self.assertAlmostEqual(effect.se_sur_N, 19.340, places=3)
        self.assertAlmostEqual(effect.p_sur_N_z, 0.09434, places=5)
        self.assertAlmostEqual(
            self.table.loc["incstypie_long_aged_dr", "b_sur_N"], 43.862, places=3
        )

    @unittest.skipUnless(SUPPLEMENT.exists(), "provide the supplement for Table S4")
    def test_s4_defense_columns(self):
        self.assertEqual(
            sha256(SUPPLEMENT.read_bytes()).hexdigest(),
            "c83e34b484777288203cf67b60e64d38b5aadede25bf3dc4fcfb71a8f5ce461f",
        )
        text = subprocess.check_output(
            ["pdftotext", "-layout", "-f", "19", "-l", "19", SUPPLEMENT, "-"],
            text=True,
        )
        self.assertIn("One-tailed t-tests", text)
        body = text[text.index("Population") : text.index("Constant")]
        # S4 has 10 comparisons per line. Only the first four share our baseline.
        # Some Poppler versions put the page number on its own line.
        rows = [line.split()[-10:][:4] for line in body.splitlines() if "." in line]
        terms = [
            f"{p}_{x}"
            for x in (
                "popgrowth",
                "hostlev",
                "natunempct",
                "aged_dr",
                "mood",
                "pctgdpchange",
            )
            for p in ("D", "long")
        ] + ["demcongress", "presdem", "L_y"]
        self.assertEqual(len(rows), 2 * len(terms))
        stars = np.array([["∗" in cell for cell in row] for row in rows[::2]])
        self.assertEqual(stars.sum(axis=0).tolist(), [3, 4, 4, 8])
        differences = []
        for i, x in enumerate(terms):
            for j, y in enumerate(US_OUTCOMES):
                name = f"{y}_{x}_{y}" if x == "L_y" else f"{y}_{x}"
                row = self.table.loc[name]
                self.assertEqual(stars[i, j], row.p_sur_N_z < 0.05, name)
                for offset, field in enumerate(["b_sur_N", "se_sur_N"]):
                    printed = rows[2 * i + offset][j].strip("()∗")
                    tolerance = 0.5 * 10 ** -len(printed.split(".")[1])
                    self.assertTrue(np.isfinite(row[field]), (name, field))
                    if abs(float(printed) - row[field]) > tolerance:
                        differences.append((name, field, round(row[field], 6)))
        # Pin the fitted values too, so larger errors in these cells fail.
        self.assertEqual(
            differences,
            [
                ("scsctypie_D_natunempct", "b_sur_N", 0.003808),
                ("scsctypie_D_natunempct", "se_sur_N", 0.021705),
                ("scsctypie_D_aged_dr", "b_sur_N", -15.727732),
                ("interestpie_D_aged_dr", "se_sur_N", 23.005348),
                ("incstypie_long_aged_dr", "se_sur_N", 14.729373),
                ("interestpie_long_mood", "b_sur_N", -0.110581),
                ("scsctypie_D_pctgdpchange", "b_sur_N", 0.872879),
                ("scsctypie_presdem", "b_sur_N", -0.055262),
            ],
        )


@unittest.skipUnless(UK_PATH.exists(), "run case_philips_ajps2016.py for UK data")
class PartySupport(unittest.TestCase):
    def test_labour_baseline(self):
        fits = uk_model()
        self.assertEqual(len(fits[2].resids), 68)
        table = effects(fits, UK_OUTCOMES, UK_PREDICTORS)
        rates = [table.loc[f"{y}_L_y_{y}", "b_sur_N"] for y in UK_OUTCOMES]
        np.testing.assert_allclose(rates, [-0.43, -0.75], atol=0.005)
        self.assertAlmostEqual(
            table.loc["Con_Lab_long_all_pidW", "b_sur_N"], -3.41, places=2
        )
