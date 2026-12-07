"""Demo: clean a messy dataset with cleanthatdataup, then profile and plot it.

Run from the project folder:
    python demo.py
Plots are saved in the demo_output/ folder.
"""

import os

import numpy as np
import pandas as pd

from cleanthatdataup import (CleaningPipeline, DataProfile, DuplicateCleaner,
                             MissingValueCleaner, OutlierCleaner, Plotter,
                             TextCleaner, compare_before_after, quick_clean)


def make_messy_survey():
    """Build a small survey dataset with the usual problems in it."""
    rng = np.random.default_rng(42)
    df = pd.DataFrame({
        "age": rng.normal(21, 2, 30).round(0),
        "monthly_allowance": rng.normal(5000, 800, 30).round(0),
        "city": rng.choice(["Manila", "Cebu", "Davao"], 30),
    })
    df.loc[2, "age"] = np.nan                   # missing number
    df.loc[5, "city"] = None                    # missing text
    df.loc[8, "monthly_allowance"] = 250000     # outlier
    df.loc[11, "city"] = "  manila "            # messy text
    return pd.concat([df, df.iloc[[0, 1]]], ignore_index=True)  # 2 duplicates


def main():
    os.makedirs("demo_output", exist_ok=True)
    raw = make_messy_survey()

    print("=== 1. The messy data ===")
    before = DataProfile(raw, "raw survey")
    print(before)
    print(before.missing_report(), "\n")

    print("=== 2. Using a single cleaner ===")
    tidy_text = TextCleaner(raw).clean()
    print("Cities after TextCleaner:", sorted(tidy_text["city"].dropna().unique()), "\n")

    print("=== 3. Building a pipeline (composition + polymorphism) ===")
    pipeline = (CleaningPipeline()
                .add_step(TextCleaner)
                .add_step(DuplicateCleaner)
                .add_step(MissingValueCleaner)
                .add_step(OutlierCleaner))
    print(pipeline, f"with {len(pipeline)} steps")
    clean = pipeline.run(raw)
    after = DataProfile(clean, "clean survey")
    print(after, "\n")

    print("=== 4. Combining pipelines with + (operator overloading) ===")
    combined = (CleaningPipeline().add_step(TextCleaner)
                + CleaningPipeline().add_step(DuplicateCleaner))
    print(combined, "\n")

    print("=== 5. Comparing profiles with < and == (dunder methods) ===")
    print("clean has fewer rows than raw:", after < before)
    print("clean equals raw:", after == before, "\n")

    print("=== 6. Helper functions ===")
    same_result = quick_clean(raw)
    print("quick_clean matches the pipeline:", DataProfile(same_result) == after)
    print(compare_before_after(raw, clean), "\n")

    print("=== 7. Statistics ===")
    print(after.column_stats("monthly_allowance"))
    print(after.top_values("city", 3), "\n")

    print("=== 8. Plots ===")
    plotter = Plotter(after)
    plotter.histogram("monthly_allowance", "demo_output/allowance_hist.png")
    plotter.bar_counts("city", "demo_output/city_counts.png")
    plotter.correlation_heatmap("demo_output/correlation.png")
    print("Saved 3 plots in demo_output/")


if __name__ == "__main__":
    main()
