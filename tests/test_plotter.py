"""Unit tests for Plotter in visualization.py."""

import os
import tempfile
import unittest

os.environ.setdefault("MPLBACKEND", "Agg")  # draw without opening windows

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from cleanthatdataup import DataProfile, Plotter


class TestPlotter(unittest.TestCase):
    """Plotter: figures, saving files and error handling."""

    def setUp(self):
        df = pd.DataFrame({
            "age": [20, 22, 24, 22, 30],
            "income": [1000, 1200, 1500, 1100, 2000],
            "city": ["cebu", "cebu", "manila", "davao", "cebu"],
        })
        self.plotter = Plotter(DataProfile(df, "sample"))
        self.folder = tempfile.TemporaryDirectory()

    def tearDown(self):
        plt.close("all")
        self.folder.cleanup()

    def _path(self, name):
        return os.path.join(self.folder.name, name)

    def test_requires_a_data_profile(self):
        with self.assertRaises(TypeError):
            Plotter(pd.DataFrame({"a": [1]}))

    def test_histogram_returns_figure(self):
        self.assertIsInstance(self.plotter.histogram("age"), Figure)

    def test_histogram_saves_file(self):
        path = self._path("hist.png")
        self.plotter.histogram("age", path)
        self.assertTrue(os.path.exists(path))

    def test_bar_counts_returns_figure_and_saves(self):
        path = self._path("bar.png")
        self.assertIsInstance(self.plotter.bar_counts("city", path), Figure)
        self.assertTrue(os.path.exists(path))

    def test_heatmap_returns_figure_and_saves(self):
        path = self._path("heat.png")
        self.assertIsInstance(self.plotter.correlation_heatmap(path), Figure)
        self.assertTrue(os.path.exists(path))

    def test_unknown_column_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.plotter.histogram("nope")
        with self.assertRaises(KeyError):
            self.plotter.bar_counts("nope")

    def test_repr_mentions_the_profile(self):
        text = repr(self.plotter)
        self.assertIn("Plotter", text)
        self.assertIn("sample", text)


if __name__ == "__main__":
    unittest.main()
