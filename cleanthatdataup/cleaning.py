"""Cleaning: the BaseCleaner, MissingValueCleaner and OutlierCleaner classes.

OWNER:
    Brenda Mae Malacat -> BaseCleaner, MissingValueCleaner, OutlierCleaner
    John Christian Regodon -> DuplicateCleaner, TextCleaner
"""

import pandas as pd


class BaseCleaner:
    """Parent class for all data cleaners."""

    def __init__(self, data, name="dataset"):
        """Store a copy of the DataFrame."""
        self._data = data.copy()
        self.name = name

    @property
    def data(self):
        """Return a copy of the dataset."""
        return self._data.copy()

    def clean(self):
        """Clean the data. Child classes must override this."""
        raise NotImplementedError("Child classes must define clean().")

    def __repr__(self):
        """Return the object representation."""
        return (
            f"{type(self).__name__}(name='{self.name}', "
            f"rows={len(self._data)}, "
            f"columns={len(self._data.columns)})"
        )

    def __len__(self):
        """Return the number of rows."""
        return len(self._data)

    def __eq__(self, other):
        """Check if two objects contain the same data."""
        if not isinstance(other, BaseCleaner):
            return NotImplemented
        return self._data.equals(other._data)

    def __lt__(self, other):
        """Compare the number of rows."""
        if not isinstance(other, BaseCleaner):
            return NotImplemented
        return len(self) < len(other)


class MissingValueCleaner(BaseCleaner):
    """Fill missing values in a dataset."""

    def clean(self):
        """Fill numbers with the median and other values with the mode."""
        for column in self._data.columns:
            if self._data[column].isnull().all():
                continue

            if pd.api.types.is_numeric_dtype(self._data[column]):
                value = self._data[column].median()
            else:
                value = self._data[column].mode()[0]

            self._data[column] = self._data[column].fillna(value)
        return self.data


class OutlierCleaner(BaseCleaner):
    """Remove outliers from a dataset using the IQR method."""

    def clean(self):
        """Remove rows with outliers in numerical columns."""
        keep = pd.Series(True, index=self._data.index)

        for column in self._data.select_dtypes(include="number").columns:
            values = self._data[column]
            q1 = values.quantile(0.25)
            q3 = values.quantile(0.75)
            iqr = q3 - q1
            in_range = values.between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)
            keep &= in_range | values.isnull()

        self._data = self._data[keep]
        return self.data

class DuplicateCleaner(BaseCleaner):
    """Spots duplicate rows and removes.

    Args:
        data (pd.DataFrame): The data to clean.
        subset (list, optional): Columns to compare. Defaults to all columns.
    """

    def __init__(self, data, subset=None):
        """store data and columns used for duplicates to detect"""
        super().__init__(data)
        self._subset = subset

    def clean(self):
        """Drop duplicate rows, keeping the first occurrence.

        Returns:
            pd.DataFrame: Data without duplicate rows.
        """
        before = len(self._data)
        self._data = (self._data.drop_duplicates(subset=self._subset)
                      .reset_index(drop=True))
        self._changes = before - len(self._data)
        return self.data


class TextCleaner(BaseCleaner):
    """Strips whitespace and lowercases text columns.

    Args:
        data (pd.DataFrame): The data to clean.
        lowercase (bool): Whether to lowercase the text too.
    """

    def __init__(self, data, lowercase=True):
        """store data, lowercased or not"""
        super().__init__(data)
        self._lowercase = lowercase

    def clean(self):
        """Standardize text so 'Manila ' and 'manila' match.

        Returns:
            pd.DataFrame: Data with tidy text columns.
        """
        changed = 0
        for col in self._data.select_dtypes(include=["object", "string"]).columns:
            original = self._data[col]
            tidy = original.str.strip()
            if self._lowercase:
                tidy = tidy.str.lower()
            changed += int((original.fillna("") != tidy.fillna("")).sum())
            self._data[col] = tidy
        self._changes = changed
        return self.data
