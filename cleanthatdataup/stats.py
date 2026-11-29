
"""Statistics: the DataProfile class.

OWNER:
    John Christian Regodon -> DataProfile
"""

import pandas as pd


class DataProfile:
    """Analyze and summarize a dataset."""

    def __init__(self, data, name="dataset"):
        """Store a copy of the DataFrame."""
        self._data = data.copy()
        self.name = name

    @property
    def data(self):
        """Return a copy of the dataset."""
        return self._data.copy()

    def describe(self):
        """Return descriptive statistics."""
        return self._data.describe(include="all")

    def missing_report(self):
        """Return missing values and their percentages."""
        return pd.DataFrame({
            "missing": self._data.isnull().sum(),
            "percentage": self._data.isnull().mean() * 100
        })

    def correlation(self):
        """Return the correlation of numerical columns."""
        return self._data.corr(numeric_only=True)

    def column_stats(self, column):
        """Return statistics for a selected column."""
        if column not in self._data.columns:
            raise KeyError(f"Column '{column}' not found.")
        return self._data[column].describe()

    def top_values(self, column, n):
        """Return the most frequent values."""
        if column not in self._data.columns:
            raise KeyError(f"Column '{column}' not found.")
        return self._data[column].value_counts().head(n)

    def __repr__(self):
        """Return the object representation."""
        return (
            f"DataProfile(name='{self.name}', "
            f"rows={len(self._data)}, "
            f"columns={len(self._data.columns)})"
        )

    def __len__(self):
        """Return the number of rows."""
        return len(self._data)

    def __eq__(self, other):
        """Check if two objects contain the same data."""
        if not isinstance(other, DataProfile):
            return NotImplemented
        return self._data.equals(other._data)

    def __lt__(self, other):
        """Compare the number of rows."""
        if not isinstance(other, DataProfile):
            return NotImplemented
        return len(self) < len(other)
