from pathlib import Path

from setuptools import find_packages, setup

long_description = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")

setup(
    name="cleanthatdataup",
    version="0.1.0",
    author="DS2C-Group 2",
    description="An object-oriented toolkit for cleaning, profiling and plotting data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/kleviiiii/cleanthatdataup",
    packages=find_packages(exclude=["tests", "tests.*"]),
    install_requires=["pandas>=1.5", "numpy", "matplotlib"],
    python_requires=">=3.8",
    license="MIT",
    keywords="data cleaning, object-oriented programming, pandas, "
             "missing values, outlier detection, data pipeline, "
             "data visualization",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Intended Audience :: Education",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
)
