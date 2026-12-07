"""Unit tests for CleaningPipeline and the helper functions in utils.py."""

import unittest

import numpy as np
import pandas as pd

from cleanthatdataup import (CleaningPipeline, DuplicateCleaner,
                             MissingValueCleaner, OutlierCleaner, TextCleaner,
                             compare_before_after, quick_clean)


class TestCleaningPipeline(unittest.TestCase):
    """CleaningPipeline: composition and operator overloading."""

    def setUp(self):
        self.df = pd.DataFrame({
            "age": [20.0, 22.0, np.nan, 22.0, 24.0],
            "city": ["cebu", "manila", "cebu", "manila", "cebu"],
        })

    def test_add_step_returns_self_for_chaining(self):
        pipeline = CleaningPipeline()
        self.assertIs(pipeline.add_step(DuplicateCleaner), pipeline)

    def test_len_counts_steps(self):
        pipeline = CleaningPipeline().add_step(TextCleaner).add_step(OutlierCleaner)
        self.assertEqual(len(pipeline), 2)

    def test_rejects_things_that_are_not_cleaners(self):
        pipeline = CleaningPipeline()
        for bad in (int, "TextCleaner", TextCleaner(self.df), object):
            with self.assertRaises(TypeError):
                pipeline.add_step(bad)

    def test_run_applies_steps_in_order(self):
        pipeline = (CleaningPipeline()
                    .add_step(DuplicateCleaner)
                    .add_step(MissingValueCleaner))
        result = pipeline.run(self.df)
        self.assertEqual(len(result), 4)  # one duplicate row removed
        self.assertEqual(result.isnull().sum().sum(), 0)

    def test_run_does_not_modify_the_input(self):
        CleaningPipeline().add_step(MissingValueCleaner).run(self.df)
        self.assertEqual(self.df["age"].isnull().sum(), 1)

    def test_empty_pipeline_returns_data_unchanged(self):
        result = CleaningPipeline().run(self.df)
        self.assertTrue(result.equals(self.df))

    def test_options_are_passed_to_the_cleaner(self):
        df = pd.DataFrame({"city": [" Manila"]})
        result = CleaningPipeline().add_step(TextCleaner, lowercase=False).run(df)
        self.assertEqual(result["city"].iloc[0], "Manila")

    def test_plus_combines_pipelines(self):
        first = CleaningPipeline().add_step(TextCleaner)
        second = CleaningPipeline().add_step(OutlierCleaner)
        combined = first + second
        self.assertEqual(len(combined), 2)
        self.assertEqual(len(first), 1)  # originals unchanged
        self.assertEqual(len(second), 1)

    def test_plus_with_other_type_raises(self):
        with self.assertRaises(TypeError):
            CleaningPipeline() + 5

    def test_repr_lists_step_names(self):
        pipeline = CleaningPipeline().add_step(TextCleaner).add_step(OutlierCleaner)
        self.assertEqual(repr(pipeline),
                         "CleaningPipeline(['TextCleaner', 'OutlierCleaner'])")


class TestHelperFunctions(unittest.TestCase):
    """quick_clean and compare_before_after."""

    def setUp(self):
        self.df = pd.DataFrame({
            "age": [20.0, 22.0, np.nan, 24.0, 22.0, 23.0, 21.0, 500.0, 22.0],
            "city": [" Manila", "cebu", "cebu ", None, "cebu", "Manila",
                     "cebu", "manila", "cebu"],
        })

    def test_quick_clean_removes_all_problems(self):
        result = quick_clean(self.df)
        self.assertEqual(result.isnull().sum().sum(), 0)
        self.assertEqual(int(result.duplicated().sum()), 0)
        self.assertNotIn(500.0, result["age"].values)
        self.assertLess(len(result), len(self.df))

    def test_quick_clean_standardizes_text(self):
        result = quick_clean(self.df)
        self.assertEqual(set(result["city"]), {"manila", "cebu"})

    def test_compare_before_after_layout(self):
        table = compare_before_after(self.df, quick_clean(self.df))
        self.assertEqual(list(table.index),
                         ["rows", "missing_values", "duplicate_rows"])
        self.assertEqual(list(table.columns), ["before", "after"])

    def test_compare_before_after_values(self):
        table = compare_before_after(self.df, quick_clean(self.df))
        self.assertEqual(table.loc["rows", "before"], 9)
        self.assertEqual(table.loc["missing_values", "before"], 2)
        self.assertEqual(table.loc["missing_values", "after"], 0)
        self.assertEqual(table.loc["duplicate_rows", "after"], 0)


if __name__ == "__main__":
    unittest.main()
