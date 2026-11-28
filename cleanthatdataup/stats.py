"""Statistics: the DataProfile class."""

import pandas as pd


class DataProfile:
    """Summarizes a DataFrame.

    Profiles can be compared with ``==`` (same data) and ``<`` (fewer rows).

    Args:
        data (pd.DataFrame): The data to profile.
        name (str): A label shown in the representation and on plots.
    """

    def __init__(self, data, name="dataset"):
        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        self._data = data.copy()
        self.name = name

    @property
    def data(self):
        """pd.DataFrame: A copy of the profiled data."""
        return self._data.copy()

    def describe(self):
        """Return descriptive statistics for the numeric columns."""
        return self._data.describe()

    def missing_report(self):
        """Return the number of missing values in each column."""
        return self._data.isna().sum()

    def correlation(self):
        """Return the correlation matrix of the numeric columns."""
        return self._data.select_dtypes("number").corr()

    def column_stats(self, column):
        """Return the mean, median and standard deviation of one column.

        Args:
            column (str): The name of a numeric column.

        Returns:
            dict: Keys 'mean', 'median' and 'std'.
        """
        values = self._data[column]
        return {"mean": values.mean(), "median": values.median(),
                "std": values.std()}

    def top_values(self, column, n=3):
        """Return the ``n`` most common values in a column.

        Args:
            column (str): The column to count.
            n (int): How many values to return.
        """
        return self._data[column].value_counts().head(n)

    def __repr__(self):
        return f"DataProfile(name={self.name!r}, shape={self._data.shape})"

    def __len__(self):
        return len(self._data)

    def __eq__(self, other):
        if not isinstance(other, DataProfile):
            return NotImplemented
        return self._data.equals(other._data)

    def __lt__(self, other):
        if not isinstance(other, DataProfile):
            return NotImplemented
        return len(self) < len(other)

    __hash__ = None
