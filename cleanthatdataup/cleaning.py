"""Cleaning classes.

``BaseCleaner`` is the parent class. Every other cleaner inherits from it and
overrides ``clean()`` with its own behaviour (polymorphism).
"""

import pandas as pd


class BaseCleaner:
    """Parent class for all cleaners.

    The data is kept in a protected attribute and is only reachable through
    read-only properties (encapsulation).

    Args:
        data (pd.DataFrame): The data to clean. A copy is stored, so the
            original is never modified.

    Raises:
        TypeError: If ``data`` is not a DataFrame.
    """

    def __init__(self, data):
        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        self._data = data.copy()
        self._changes = 0

    @property
    def data(self):
        """pd.DataFrame: A copy of the current data."""
        return self._data.copy()

    @property
    def changes(self):
        """int: How many values or rows the last ``clean()`` call changed."""
        return self._changes

    def clean(self):
        """Clean the data. Child classes must override this method.

        Returns:
            pd.DataFrame: The cleaned data.
        """
        raise NotImplementedError("Child classes must implement clean()")

    def report(self):
        """Describe what the last ``clean()`` call did.

        Returns:
            str: A one-line summary.
        """
        return f"{type(self).__name__}: {self._changes} change(s)"

    def __repr__(self):
        rows, cols = self._data.shape
        return f"{type(self).__name__}(rows={rows}, cols={cols})"

    def __len__(self):
        return len(self._data)


class MissingValueCleaner(BaseCleaner):
    """Fills or drops missing values.

    Args:
        data (pd.DataFrame): The data to clean.
        strategy (str): One of 'mean', 'median', 'mode' or 'drop'.
    """

    STRATEGIES = ("mean", "median", "mode", "drop")

    def __init__(self, data, strategy="mean"):
        super().__init__(data)
        self.strategy = strategy  # goes through the validating setter

    @property
    def strategy(self):
        """str: The current strategy."""
        return self._strategy

    @strategy.setter
    def strategy(self, value):
        if value not in self.STRATEGIES:
            raise ValueError(f"strategy must be one of {self.STRATEGIES}")
        self._strategy = value

    def clean(self):
        """Handle missing values with the chosen strategy.

        Text columns can't use mean or median, so they fall back to the mode.

        Returns:
            pd.DataFrame: Data with no missing values.
        """
        self._changes = int(self._data.isna().sum().sum())
        if self._strategy == "drop":
            self._data = self._data.dropna().reset_index(drop=True)
            return self.data
        for col in self._data.columns:
            if not self._data[col].isna().any():
                continue
            numeric = pd.api.types.is_numeric_dtype(self._data[col])
            if self._strategy == "mean" and numeric:
                fill = self._data[col].mean()
            elif self._strategy == "median" and numeric:
                fill = self._data[col].median()
            else:
                fill = self._data[col].mode().iloc[0]
            self._data[col] = self._data[col].fillna(fill)
        return self.data


class OutlierCleaner(BaseCleaner):
    """Removes rows with outliers in numeric columns using the IQR rule.

    A value is an outlier if it lies more than ``factor`` times the IQR
    below the first quartile or above the third quartile.

    Args:
        data (pd.DataFrame): The data to clean.
        factor (float): The IQR multiplier. Must be positive.
    """

    def __init__(self, data, factor=1.5):
        super().__init__(data)
        self.factor = factor

    @property
    def factor(self):
        """float: The IQR multiplier."""
        return self._factor

    @factor.setter
    def factor(self, value):
        if value <= 0:
            raise ValueError("factor must be positive")
        self._factor = value

    def clean(self):
        """Drop rows that contain an outlier in any numeric column.

        Returns:
            pd.DataFrame: Data without outlier rows.
        """
        before = len(self._data)
        keep = pd.Series(True, index=self._data.index)
        for col in self._data.select_dtypes("number").columns:
            q1, q3 = self._data[col].quantile([0.25, 0.75])
            spread = (q3 - q1) * self._factor
            within = self._data[col].between(q1 - spread, q3 + spread)
            keep &= within | self._data[col].isna()
        self._data = self._data[keep].reset_index(drop=True)
        self._changes = before - len(self._data)
        return self.data


class DuplicateCleaner(BaseCleaner):
    """Removes duplicate rows.

    Args:
        data (pd.DataFrame): The data to clean.
        subset (list, optional): Columns to compare. Defaults to all columns.
    """

    def __init__(self, data, subset=None):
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
