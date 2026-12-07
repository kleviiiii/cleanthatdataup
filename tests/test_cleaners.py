"""Unit tests for the cleaner classes in cleaning.py."""

import unittest

import numpy as np
import pandas as pd

from cleanthatdataup import (BaseCleaner, DuplicateCleaner,
                             MissingValueCleaner, OutlierCleaner, TextCleaner)


class TestBaseCleaner(unittest.TestCase):
    """BaseCleaner: storage, encapsulation and dunder methods."""

    def setUp(self):
        self.df = pd.DataFrame({"a": [1, 2, 3]})

    def test_clean_must_be_overridden(self):
        with self.assertRaises(NotImplementedError):
            BaseCleaner(self.df).clean()

    def test_data_property_returns_a_copy(self):
        cleaner = BaseCleaner(self.df)
        copy = cleaner.data
        copy.loc[0, "a"] = 99
        self.assertEqual(cleaner.data.loc[0, "a"], 1)

    def test_original_dataframe_is_not_modified(self):
        df = pd.DataFrame({"a": [1.0, np.nan, 3.0]})
        MissingValueCleaner(df).clean()
        self.assertEqual(df["a"].isnull().sum(), 1)

    def test_len_counts_rows(self):
        self.assertEqual(len(BaseCleaner(self.df)), 3)

    def test_repr_shows_class_name_rows_and_columns(self):
        text = repr(OutlierCleaner(self.df, name="test"))
        self.assertIn("OutlierCleaner", text)
        self.assertIn("rows=3", text)
        self.assertIn("columns=1", text)

    def test_equal_when_same_data(self):
        self.assertEqual(BaseCleaner(self.df), BaseCleaner(self.df))

    def test_not_equal_when_data_differs(self):
        other = pd.DataFrame({"a": [1, 2, 4]})
        self.assertNotEqual(BaseCleaner(self.df), BaseCleaner(other))

    def test_not_equal_to_other_types(self):
        self.assertNotEqual(BaseCleaner(self.df), 5)

    def test_less_than_compares_row_counts(self):
        small = BaseCleaner(self.df.head(2))
        self.assertTrue(small < BaseCleaner(self.df))
        self.assertFalse(BaseCleaner(self.df) < small)

    def test_less_than_other_type_raises(self):
        with self.assertRaises(TypeError):
            BaseCleaner(self.df) < 5


class TestMissingValueCleaner(unittest.TestCase):
    """MissingValueCleaner: median for numbers, mode for text."""

    def test_numeric_gaps_filled_with_median(self):
        df = pd.DataFrame({"age": [10.0, 20.0, np.nan]})
        result = MissingValueCleaner(df).clean()
        self.assertEqual(result["age"].tolist(), [10.0, 20.0, 15.0])

    def test_text_gaps_filled_with_mode(self):
        df = pd.DataFrame({"city": ["cebu", "cebu", "manila", None]})
        result = MissingValueCleaner(df).clean()
        self.assertEqual(result["city"].tolist(),
                         ["cebu", "cebu", "manila", "cebu"])

    def test_no_missing_values_remain(self):
        df = pd.DataFrame({"a": [1.0, np.nan], "b": ["x", None]})
        self.assertEqual(MissingValueCleaner(df).clean().isnull().sum().sum(), 0)

    def test_all_missing_column_is_left_alone(self):
        df = pd.DataFrame({"x": [np.nan, np.nan], "y": [1, 2]})
        result = MissingValueCleaner(df).clean()
        self.assertTrue(result["x"].isnull().all())


class TestOutlierCleaner(unittest.TestCase):
    """OutlierCleaner: IQR rule on numeric columns."""

    def test_extreme_value_row_is_removed(self):
        df = pd.DataFrame({"v": [10, 11, 12, 11, 10, 12, 1000]})
        result = OutlierCleaner(df).clean()
        self.assertEqual(len(result), 6)
        self.assertNotIn(1000, result["v"].values)

    def test_missing_values_are_kept(self):
        df = pd.DataFrame({"v": [10, 11, 12, 11, 10, 12, np.nan, 1000]})
        result = OutlierCleaner(df).clean()
        self.assertEqual(result["v"].isnull().sum(), 1)

    def test_text_only_data_is_unchanged(self):
        df = pd.DataFrame({"city": ["a", "b", "c"]})
        self.assertEqual(len(OutlierCleaner(df).clean()), 3)


class TestDuplicateCleaner(unittest.TestCase):
    """DuplicateCleaner: drop repeated rows."""

    def test_removes_fully_duplicated_rows(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
        self.assertEqual(len(DuplicateCleaner(df).clean()), 2)

    def test_subset_compares_only_chosen_columns(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "z", "y"]})
        result = DuplicateCleaner(df, subset=["a"]).clean()
        self.assertEqual(len(result), 2)
        self.assertEqual(result["b"].tolist(), ["x", "y"])

    def test_no_duplicates_means_no_change(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        self.assertEqual(len(DuplicateCleaner(df).clean()), 3)


class TestTextCleaner(unittest.TestCase):
    """TextCleaner: strip whitespace and lowercase."""

    def test_strips_and_lowercases(self):
        df = pd.DataFrame({"city": [" Manila", "MANILA ", "cebu"]})
        result = TextCleaner(df).clean()
        self.assertEqual(result["city"].tolist(), ["manila", "manila", "cebu"])

    def test_lowercase_can_be_turned_off(self):
        df = pd.DataFrame({"city": [" Manila", "MANILA ", "cebu"]})
        result = TextCleaner(df, lowercase=False).clean()
        self.assertEqual(result["city"].tolist(), ["Manila", "MANILA", "cebu"])

    def test_numbers_are_untouched(self):
        df = pd.DataFrame({"n": [1, 2, 3], "t": [" a", "b ", "c"]})
        self.assertEqual(TextCleaner(df).clean()["n"].tolist(), [1, 2, 3])


class TestPolymorphism(unittest.TestCase):
    """Every cleaner is a BaseCleaner and answers clean() the same way."""

    def test_all_cleaners_share_the_interface(self):
        df = pd.DataFrame({"age": [20.0, 22.0, np.nan], "city": ["a", "b", "b"]})
        for cls in (MissingValueCleaner, OutlierCleaner,
                    DuplicateCleaner, TextCleaner):
            cleaner = cls(df)
            self.assertIsInstance(cleaner, BaseCleaner)
            self.assertIsInstance(cleaner.clean(), pd.DataFrame)


if __name__ == "__main__":
    unittest.main()
