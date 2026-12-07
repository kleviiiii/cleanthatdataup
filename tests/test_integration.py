"""Integration tests: do the classes work together end to end?"""

import os
import tempfile
import unittest

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cleanthatdataup import (CleaningPipeline, DataProfile, DuplicateCleaner,
                             MissingValueCleaner, OutlierCleaner, Plotter,
                             TextCleaner)


class TestFullWorkflow(unittest.TestCase):
    """Clean a messy dataset, profile it, then plot it."""

    def setUp(self):
        rng = np.random.default_rng(0)
        df = pd.DataFrame({
            "age": rng.normal(30, 3, 40).round(1),
            "income": rng.normal(50000, 4000, 40).round(0),
            "city": rng.choice(["Manila", "Cebu", "Davao"], 40),
        })
        df.loc[3, "age"] = np.nan
        df.loc[7, "income"] = 900000
        df.loc[10, "city"] = "  manila "
        self.raw = pd.concat([df, df.iloc[[0, 1]]], ignore_index=True)
        self.pipeline = (CleaningPipeline()
                         .add_step(TextCleaner)
                         .add_step(DuplicateCleaner)
                         .add_step(MissingValueCleaner)
                         .add_step(OutlierCleaner))

    def tearDown(self):
        plt.close("all")

    def test_pipeline_output_feeds_into_profile(self):
        clean = self.pipeline.run(self.raw)
        before = DataProfile(self.raw, "raw")
        after = DataProfile(clean, "clean")
        self.assertTrue(after < before)
        self.assertNotEqual(before, after)
        self.assertEqual(after.missing_report()["missing"].sum(), 0)

    def test_cleaned_text_is_consistent(self):
        clean = self.pipeline.run(self.raw)
        self.assertEqual(set(clean["city"]), {"manila", "cebu", "davao"})

    def test_outlier_and_duplicates_are_gone(self):
        clean = self.pipeline.run(self.raw)
        self.assertLess(clean["income"].max(), 900000)
        self.assertEqual(int(clean.duplicated().sum()), 0)

    def test_cleaned_data_can_be_plotted(self):
        clean = self.pipeline.run(self.raw)
        plotter = Plotter(DataProfile(clean, "clean"))
        with tempfile.TemporaryDirectory() as folder:
            plotter.histogram("income", os.path.join(folder, "a.png"))
            plotter.bar_counts("city", os.path.join(folder, "b.png"))
            plotter.correlation_heatmap(os.path.join(folder, "c.png"))
            self.assertEqual(len(os.listdir(folder)), 3)

    def test_combined_pipelines_match_one_big_pipeline(self):
        part1 = CleaningPipeline().add_step(TextCleaner).add_step(DuplicateCleaner)
        part2 = (CleaningPipeline().add_step(MissingValueCleaner)
                 .add_step(OutlierCleaner))
        combined = (part1 + part2).run(self.raw)
        self.assertEqual(DataProfile(combined), DataProfile(self.pipeline.run(self.raw)))


if __name__ == "__main__":
    unittest.main()
