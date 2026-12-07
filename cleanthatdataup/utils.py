"""Utilities: the CleaningPipeline class and helper functions."""

import pandas as pd

from .cleaning import (BaseCleaner, DuplicateCleaner, MissingValueCleaner,
                       OutlierCleaner, TextCleaner)


class CleaningPipeline:
    """Runs several cleaner classes one after another.

    The pipeline contains cleaner classes (composition) and treats them
    uniformly through the BaseCleaner interface (polymorphism).
    """

    def __init__(self):
        """Create an empty cleaning pipeline."""
        self._steps = []

    def add_step(self, cleaner_class, **options):
        """Add a cleaner to the end of the pipeline.

        Args:
            cleaner_class (type): A BaseCleaner subclass.
            **options: Keyword arguments passed to that cleaner.

        Returns:
            CleaningPipeline: self, allowing method chaining.

        Raises:
            TypeError: If cleaner_class is not a BaseCleaner subclass.
        """
        if not (
            isinstance(cleaner_class, type)
            and issubclass(cleaner_class, BaseCleaner)
        ):
            raise TypeError(
                "cleaner_class must be a BaseCleaner subclass"
            )

        self._steps.append((cleaner_class, options))
        return self

    def run(self, data):
        """Apply all cleaning steps in sequence.

        Args:
            data (pd.DataFrame): The dataset to clean.

        Returns:
            pd.DataFrame: The cleaned dataset.
        """
        for cleaner_class, options in self._steps:
            data = cleaner_class(data, **options).clean()

        return data

    def __len__(self):
        """Return the number of pipeline steps."""
        return len(self._steps)

    def __add__(self, other):
        """Combine two pipelines into a new pipeline."""
        if not isinstance(other, CleaningPipeline):
            return NotImplemented

        combined = CleaningPipeline()
        combined._steps = self._steps + other._steps
        return combined

    def __repr__(self):
        """Return a string representation of the pipeline."""
        names = [cls.__name__ for cls, _ in self._steps]
        return f"CleaningPipeline({names})"


def quick_clean(data):
    """Clean a DataFrame with the standard sequence of cleaners.

    The steps run in this order: tidy text, drop duplicates, fill missing
    values, then remove outliers.

    Args:
        data (pd.DataFrame): The dataset to clean.

    Returns:
        pd.DataFrame: The cleaned dataset.
    """
    pipeline = (
        CleaningPipeline()
        .add_step(TextCleaner)
        .add_step(DuplicateCleaner)
        .add_step(MissingValueCleaner)
        .add_step(OutlierCleaner)
    )
    return pipeline.run(data)


def compare_before_after(before, after):
    """Summarize how cleaning changed a dataset.

    Args:
        before (pd.DataFrame): The dataset before cleaning.
        after (pd.DataFrame): The dataset after cleaning.

    Returns:
        pd.DataFrame: A table with the row count, missing value count and
        duplicate row count, before and after.
    """
    def counts(df):
        return [len(df), int(df.isnull().sum().sum()),
                int(df.duplicated().sum())]

    return pd.DataFrame(
        {"before": counts(before), "after": counts(after)},
        index=["rows", "missing_values", "duplicate_rows"],
    )
