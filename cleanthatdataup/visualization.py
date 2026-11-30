"""Plotting: the Plotter class."""

from .stats import DataProfile
import matplotlib.pyplot as plt


class Plotter:
    """Create visualizations from a DataProfile."""

    def __init__(self, profile):
        """Store a DataProfile object."""
        if not isinstance(profile, DataProfile):
            raise TypeError("profile must be a DataProfile object")
        self.profile = profile

    def histogram(self, column, path=None):
        """Create a histogram for a column."""
        data = self.profile.data

        if column not in data.columns:
            raise KeyError(f"Column '{column}' not found.")

        ax = data[column].hist()
        fig = ax.get_figure()

        if path:
            fig.savefig(path)

        return fig

    def bar_counts(self, column, path=None):
        """Create a bar chart of value counts."""
        data = self.profile.data

        if column not in data.columns:
            raise KeyError(f"Column '{column}' not found.")

        ax = data[column].value_counts().plot(kind="bar")
        fig = ax.get_figure()

        if path:
            fig.savefig(path)

        return fig

    def correlation_heatmap(self, path=None):
        """Create a correlation heatmap."""
        corr = self.profile.correlation()

        fig, ax = plt.subplots()
        image = ax.imshow(corr, cmap="coolwarm")

        ax.set_xticks(range(len(corr.columns)))
        ax.set_xticklabels(corr.columns, rotation=45)

        ax.set_yticks(range(len(corr.columns)))
        ax.set_yticklabels(corr.columns)

        fig.colorbar(image)

        if path:
            fig.savefig(path)

        return fig

    def __repr__(self):
        """Return the object representation."""
        return f"Plotter(profile={self.profile!r})"
