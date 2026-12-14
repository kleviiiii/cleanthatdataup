# cleanthatdataup

Messy data slows down every analysis, with its blank cells, repeated rows, extreme values and inconsistent text. **cleanthatdataup** is a Python library from DS2C-Group 2 that handles these problems through small, reusable classes. Each one tackles a single cleanup job, and they can be chained into a pipeline that runs in one call. Once the data is clean, the library can also summarize it and plot it, and its `quick_clean` helper does the whole process in a single line.

## Features

| Class or function | What it does |
|---|---|
| `MissingValueCleaner` | Fills missing numbers with the column median and missing text with the most common value |
| `OutlierCleaner` | Removes rows with extreme numeric values using the IQR rule (1.5 x IQR) |
| `DuplicateCleaner` | Removes duplicate rows, optionally comparing only selected columns |
| `TextCleaner` | Trims whitespace and lowercases text columns, so `" Manila"` and `"manila"` match |
| `CleaningPipeline` | Chains cleaners and runs them in order; pipelines can be joined with `+` |
| `DataProfile` | Summarizes a dataset: statistics, missing values, correlations, most common values |
| `Plotter` | Draws a histogram, a bar chart of counts, and a correlation heatmap |
| `quick_clean` | Runs the standard cleaning steps in one call |
| `compare_before_after` | Shows rows, missing values and duplicates before and after cleaning |

## Installation

```bash
pip install cleanthatdataup
```

Requires Python 3.8 or newer. It installs `pandas`, `numpy` and `matplotlib` automatically.

## Quick start

Clean a dataset in one line:

```python
import numpy as np
import pandas as pd
from cleanthatdataup import quick_clean, compare_before_after

df = pd.DataFrame({
    "age": [21, 22, np.nan, 20, 21, 95, 22, 21],
    "city": [" Manila", "cebu", "Cebu ", None, "manila", "cebu", "cebu", " Manila"],
})

clean = quick_clean(df)
print(compare_before_after(df, clean))
```

Build your own pipeline:

```python
from cleanthatdataup import (CleaningPipeline, TextCleaner, DuplicateCleaner,
                             MissingValueCleaner, OutlierCleaner)

pipeline = (CleaningPipeline()
            .add_step(TextCleaner)
            .add_step(DuplicateCleaner)
            .add_step(MissingValueCleaner)
            .add_step(OutlierCleaner))

clean = pipeline.run(df)
```

Use a single cleaner:

```python
tidy = TextCleaner(df).clean()
```

Profile and plot the result:

```python
from cleanthatdataup import DataProfile, Plotter

profile = DataProfile(clean, "survey")
print(profile.describe())
print(profile.missing_report())

plotter = Plotter(profile)
plotter.histogram("age", "age_hist.png")
plotter.bar_counts("city", "city_counts.png")
```

## How it is built

| OOP concept | Where |
|---|---|
| Classes | Eight classes, shown in the UML diagram |
| Encapsulation | Data is kept in a protected `_data` attribute and read through a `data` property that returns a copy |
| Inheritance | `MissingValueCleaner`, `OutlierCleaner`, `DuplicateCleaner` and `TextCleaner` inherit from `BaseCleaner` |
| Polymorphism | Each cleaner overrides `clean()`, and `CleaningPipeline` runs any cleaner the same way |
| Dunder methods | `__repr__`, `__len__`, `__eq__`, `__lt__` and `__add__` |
| Composition | `CleaningPipeline` holds cleaners, and `Plotter` uses a `DataProfile` |

The full UML class diagram is in [`UML_Diagram/class_diagram.md`](https://github.com/kleviiiii/cleanthatdataup/blob/main/UML_Diagram/class_diagram.md).

## Project structure

```
cleanthatdataup/
├── cleanthatdataup/
│   ├── __init__.py
│   ├── cleaning.py
│   ├── stats.py
│   ├── visualization.py
│   └── utils.py
├── tests/
├── UML_Diagram/
├── demo.py
├── README.md
├── setup.py
├── LICENSE
└── requirements.txt
```

## Running the tests and the demo

Download the repository from GitHub, then run these from the project folder:

```bash
python -m unittest discover tests -v
python demo.py
```

The tests check each class and the full workflow. The demo cleans a messy survey dataset and saves three plots in a `demo_output/` folder.

## Contributors

DS2C-Group 2

| Member | Role | Main work |
|---|---|---|
| Glevy John Avila | Group leader | Repository, `DuplicateCleaner`, `TextCleaner`, helper functions, tests, demo |
| Brenda Mae Malacat | Developer | `BaseCleaner`, `MissingValueCleaner`, `OutlierCleaner` |
| John Christian Regodon | Developer | `DataProfile` |
| Rapha Joshua Moreno Jabonilla | Developer | `CleaningPipeline`, `Plotter` |

## License

MIT. See the `LICENSE` file.
