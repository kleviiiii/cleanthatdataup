"""cleanthatdataup: an object-oriented toolkit for cleaning, profiling and plotting data."""

__version__ = "0.1.0"

from .cleaning import (BaseCleaner, MissingValueCleaner, OutlierCleaner,
                       DuplicateCleaner, TextCleaner)
from .stats import DataProfile
from .utils import CleaningPipeline, quick_clean, compare_before_after
from .visualization import Plotter

__all__ = ["BaseCleaner", "MissingValueCleaner", "OutlierCleaner",
           "DuplicateCleaner", "TextCleaner", "DataProfile",
           "CleaningPipeline", "Plotter", "quick_clean",
           "compare_before_after"]
