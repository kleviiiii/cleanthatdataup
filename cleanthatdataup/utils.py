"""Utilities: the CleaningPipeline class."""

from .cleaning import BaseCleaner


class CleaningPipeline:
    """Runs several cleaner classes one after another.

    The pipeline *contains* cleaner classes (composition) and treats them all
    the same way, whichever child class they are (polymorphism).
    """

    def __init__(self):
        self._steps = []

    def add_step(self, cleaner_class, **options):
        """Add a cleaner to the end of the pipeline.

        Args:
            cleaner_class (type): A ``BaseCleaner`` subclass.
            **options: Keyword arguments passed to that cleaner.

        Returns:
            CleaningPipeline: ``self``, so calls can be chained.

        Raises:
            TypeError: If the class is not a ``BaseCleaner`` subclass.
        """
        if not (isinstance(cleaner_class, type)
                and issubclass(cleaner_class, BaseCleaner)):
            raise TypeError("cleaner_class must be a BaseCleaner subclass")
        self._steps.append((cleaner_class, options))
        return self

    def run(self, data):
        """Apply every step in order.

        Args:
            data (pd.DataFrame): The data to clean.

        Returns:
            pd.DataFrame: The fully cleaned data.
        """
        for cleaner_class, options in self._steps:
            data = cleaner_class(data, **options).clean()
        return data

    def __len__(self):
        return len(self._steps)

    def __add__(self, other):
        """Join two pipelines into a new one with ``pipeline_a + pipeline_b``."""
        if not isinstance(other, CleaningPipeline):
            return NotImplemented
        combined = CleaningPipeline()
        combined._steps = self._steps + other._steps
        return combined

    def __repr__(self):
        names = [cls.__name__ for cls, _ in self._steps]
        return f"CleaningPipeline({names})"
