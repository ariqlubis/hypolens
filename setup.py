from pathlib import Path

from setuptools import find_packages, setup

setup(
    name="hypolens",
    version="0.2.0",
    description="Pick and run the right two-sample test for every column of a pandas DataFrame.",
    long_description=Path(__file__).with_name("README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="ariqlubis",
    author_email="ariqf.lubis@gmail.com",
    url="https://github.com/ariqlubis/hypolens",
    license="MIT",
    packages=find_packages(include=["hypolens", "hypolens.*"]),
    python_requires=">=3.10",
    install_requires=["pandas>=2.0", "scipy>=1.10"],
    extras_require={"dev": ["pytest>=7.4"]},
)
