"""Unit tests for DataProfile in stats.py."""

import unittest

import numpy as np
import pandas as pd

from cleanthatdataup import DataProfile


class TestDataProfile(unittest.TestCase):
    """DataProfile: summaries, error handling and dunder methods."""

    def setUp(self):
        self.df = pd.DataFrame({
            "a": [1.0, np.nan, 3.0, 4.0],
            "b": [2.0, 4.0, 6.0, 8.0],
            "city": ["cebu", "cebu", "manila", "davao"],
        })
        self.profile = DataProfile(self.df, "sample")

    def test_data_property_returns_a_copy(self):
        copy = self.profile.data
        copy.loc[0, "b"] = 99
        self.assertEqual(self.profile.data.loc[0, "b"], 2.0)

    def test_describe_returns_dataframe(self):
        self.assertIsInstance(self.profile.describe(), pd.DataFrame)

    def test_missing_report_counts_and_percentages(self):
        report = self.profile.missing_report()
        self.assertEqual(report.loc["a", "missing"], 1)
        self.assertEqual(report.loc["a", "percentage"], 25.0)
        self.assertEqual(report.loc["b", "missing"], 0)

    def test_correlation_uses_numeric_columns_only(self):
        corr = self.profile.correlation()
        self.assertEqual(list(corr.columns), ["a", "b"])
        self.assertAlmostEqual(corr.loc["a", "b"], 1.0)

    def test_column_stats_returns_summary(self):
        stats = self.profile.column_stats("b")
        self.assertEqual(stats["mean"], 5.0)
        self.assertEqual(stats["count"], 4)

    def test_column_stats_unknown_column(self):
        with self.assertRaises(KeyError):
            self.profile.column_stats("nope")

    def test_top_values_most_common_first(self):
        top = self.profile.top_values("city", 1)
        self.assertEqual(top.index[0], "cebu")
        self.assertEqual(top.iloc[0], 2)

    def test_top_values_unknown_column(self):
        with self.assertRaises(KeyError):
            self.profile.top_values("nope", 2)

    def test_len_counts_rows(self):
        self.assertEqual(len(self.profile), 4)

    def test_repr(self):
        text = repr(self.profile)
        self.assertIn("sample", text)
        self.assertIn("rows=4", text)
        self.assertIn("columns=3", text)

    def test_equal_when_same_data(self):
        self.assertEqual(self.profile, DataProfile(self.df, "other name"))

    def test_not_equal_when_data_differs(self):
        self.assertNotEqual(self.profile, DataProfile(self.df.head(2)))

    def test_not_equal_to_other_types(self):
        self.assertNotEqual(self.profile, "text")

    def test_less_than_compares_row_counts(self):
        small = DataProfile(self.df.head(2))
        self.assertTrue(small < self.profile)
        self.assertFalse(self.profile < small)

    def test_less_than_other_type_raises(self):
        with self.assertRaises(TypeError):
            self.profile < 3


if __name__ == "__main__":
    unittest.main()
