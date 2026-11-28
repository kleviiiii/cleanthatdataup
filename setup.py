from setuptools import setup, find_packages

setup(
    name="cleanthatdataup",  # check this name is free on pypi.org
    version="0.1.0",
    author="DS2C-Group 2",
    description="An object-oriented toolkit for cleaning, profiling and plotting data",
    packages=find_packages(),
    install_requires=["pandas>=1.5", "numpy", "matplotlib"],
    python_requires=">=3.8",
    license="MIT",
)
