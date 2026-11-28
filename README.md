# cleanthatdataup

An object-oriented Python toolkit for cleaning, profiling and plotting tabular data.

**Status:** Phase 2 (core OOP development). Installation instructions will be added when the package is published.

## Planned features
1. Fill or drop missing values (`MissingValueCleaner`)
2. Remove outliers with the IQR rule (`OutlierCleaner`)
3. Remove duplicate rows (`DuplicateCleaner`)
4. Standardize text columns (`TextCleaner`)
5. Profile a dataset and plot it (`DataProfile`, `Plotter`)

## OOP design
| Concept | Where |
|---|---|
| Classes | 8 classes (see diagram) |
| Encapsulation | Protected `_data` attributes with properties and validating setters |
| Inheritance | Four cleaners inherit from `BaseCleaner` |
| Polymorphism | Each cleaner overrides `clean()`; `CleaningPipeline` treats them all alike |
| Dunder methods | `__repr__`, `__len__`, `__eq__`, `__lt__`, `__add__` |
| Composition | `CleaningPipeline` contains cleaners; `Plotter` uses a `DataProfile` |

## UML class diagram
```mermaid
classDiagram
    class BaseCleaner {
        -DataFrame _data
        -int _changes
        +data DataFrame
        +changes int
        +clean() DataFrame
        +report() str
        +__repr__()
        +__len__()
    }
    class MissingValueCleaner {
        -str _strategy
        +strategy str
        +clean() DataFrame
    }
    class OutlierCleaner {
        -float _factor
        +factor float
        +clean() DataFrame
    }
    class DuplicateCleaner {
        -list _subset
        +clean() DataFrame
    }
    class TextCleaner {
        -bool _lowercase
        +clean() DataFrame
    }
    class CleaningPipeline {
        -list _steps
        +add_step(cleaner_class, **options)
        +run(data) DataFrame
        +__len__()
        +__add__(other)
        +__repr__()
    }
    class DataProfile {
        -DataFrame _data
        +name str
        +describe()
        +missing_report()
        +correlation()
        +column_stats(column)
        +top_values(column, n)
        +__eq__(other)
        +__lt__(other)
        +__len__()
        +__repr__()
    }
    class Plotter {
        -DataProfile _profile
        +histogram(column, path)
        +bar_counts(column, path)
        +correlation_heatmap(path)
    }

    BaseCleaner <|-- MissingValueCleaner : inherits
    BaseCleaner <|-- OutlierCleaner : inherits
    BaseCleaner <|-- DuplicateCleaner : inherits
    BaseCleaner <|-- TextCleaner : inherits
    CleaningPipeline o-- BaseCleaner : contains
    Plotter o-- DataProfile : uses
```

## Contributors
DS2C-Group 2
- Brenda Mae Malacat
- John Christian Regodon
- Rapha Joshua Moreno Jabonilla
- Glevy John Avila

## License
MIT
