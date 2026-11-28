"""Plotting: the Plotter class."""

import matplotlib.pyplot as plt


class Plotter:
    """Draws plots from a ``DataProfile`` (composition: it uses a profile).

    Args:
        profile (DataProfile): The profile to plot from.
    """

    def __init__(self, profile):
        self._profile = profile

    def histogram(self, column, path=None):
        """Plot the distribution of a numeric column.

        Args:
            column (str): The column to plot.
            path (str, optional): Where to save the image.

        Returns:
            matplotlib.figure.Figure: The figure.
        """
        fig, ax = plt.subplots()
        ax.hist(self._profile.data[column].dropna(), bins=10)
        ax.set_title(f"{column} ({self._profile.name})")
        return self._finish(fig, path)

    def bar_counts(self, column, path=None):
        """Plot how often each value appears in a column.

        Args:
            column (str): The column to count.
            path (str, optional): Where to save the image.
        """
        counts = self._profile.data[column].value_counts()
        fig, ax = plt.subplots()
        ax.bar(counts.index.astype(str), counts.values)
        ax.set_title(f"{column} counts ({self._profile.name})")
        return self._finish(fig, path)

    def correlation_heatmap(self, path=None):
        """Plot the correlation matrix as a heatmap.

        Args:
            path (str, optional): Where to save the image.
        """
        corr = self._profile.correlation()
        fig, ax = plt.subplots()
        image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr)), corr.columns, rotation=45)
        ax.set_yticks(range(len(corr)), corr.columns)
        fig.colorbar(image)
        return self._finish(fig, path)

    @staticmethod
    def _finish(fig, path):
        """Tidy the layout, save if asked, and close the figure."""
        fig.tight_layout()
        if path:
            fig.savefig(path)
        plt.close(fig)
        return fig

    def __repr__(self):
        return f"Plotter({self._profile!r})"
