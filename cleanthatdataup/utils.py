"""Utilities: the CleaningPipeline class.

OWNER
    Rapha Joshua Moreno Jabonilla -> CleaningPipeline

TODO: CleaningPipeline
    - holds a list of cleaner classes (composition)
    - add_step(cleaner_class, **options): only accept BaseCleaner subclasses,
      return self so calls can be chained
    - run(data): apply every step in order and return the cleaned data
    - __len__, __repr__, and __add__ (join two pipelines with +)

Every class and method needs a docstring.
"""
