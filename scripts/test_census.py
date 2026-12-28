"""Offline checks for the scope of the Dataverse screen."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import census_screen as screen
import pandas as pd


class Coverage(unittest.TestCase):
    def test_negative_screens(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "input.csv"
            dest = Path(tmp) / "output.csv"
            pd.DataFrame(
                {
                    "journal": "AJPS",
                    "year": 2020,
                    "title": ["Empty", "Capped", "Failed", "Read"],
                    "article_doi": "",
                    "dataverse_doi": ["a", "b", "c", "d"],
                    "sources": "test",
                }
            ).to_csv(src, index=False)
            entry = {"dataFile": {"filename": "x.do", "filesize": 12, "id": 1}}
            datasets = [
                {"data": {"latestVersion": {"files": [entry] * n}}}
                for n in [0, 26, 1, 1]
            ]
            with (
                patch.object(screen, "IN_CSV", src),
                patch.object(screen, "OUT_CSV", dest),
                patch.object(screen, "fetch_json", side_effect=datasets),
                patch.object(
                    screen, "fetch_bytes", side_effect=[b""] * 25 + [OSError(), b""]
                ),
                patch.object(screen.time, "sleep"),
            ):
                screen.main()
            rows = pd.read_csv(dest)
            self.assertEqual(rows.n_files_read.tolist(), [0, 25, 0, 1])
            self.assertEqual(
                rows.status.tolist(),
                [
                    "no_eligible_code",
                    "incomplete_scan",
                    "incomplete_scan",
                    "no_sur_match",
                ],
            )
