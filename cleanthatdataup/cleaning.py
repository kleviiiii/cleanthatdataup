"""Cleaning classes.

OWNERS
    Brenda Mae Malacat    -> BaseCleaner, MissingValueCleaner, OutlierCleaner
    John Christian Regodon -> DuplicateCleaner, TextCleaner

Both of you edit this file, so work on separate branches and pull often to
avoid merge conflicts. See UML_Diagram/class_diagram.md for the full design.

TODO (Brenda): BaseCleaner
    - __init__(data): check it is a DataFrame, store a copy in self._data,
      set self._changes = 0
    - properties: data (returns a copy), changes
    - clean(): raise NotImplementedError (child classes override it)
    - report(), __repr__(), __len__()

TODO (Brenda): MissingValueCleaner(BaseCleaner)
    - strategy property with a validating setter: 'mean', 'median', 'mode', 'drop'
    - clean(): fill or drop missing values and set self._changes

TODO (Brenda): OutlierCleaner(BaseCleaner)
    - factor property with a validating setter (must be positive)
    - clean(): drop rows with outliers using the IQR rule

TODO (John): DuplicateCleaner(BaseCleaner)
    - optional subset of columns to compare
    - clean(): drop duplicate rows

TODO (John): TextCleaner(BaseCleaner)
    - optional lowercase flag
    - clean(): strip whitespace (and lowercase) in text columns

Every class and method needs a docstring.
"""
