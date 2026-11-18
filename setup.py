"""Compatibility setup shim.

The project is primarily managed with uv/pyproject.toml. This file lets tools
that expect a classic setuptools entry point build/install the `core` package.
"""

from setuptools import find_packages, setup

setup(
    name="nutririsk-bridge",
    version="0.1.0",
    description="Explainable risk-to-pathway engine for precision prevention and screening.",
    packages=find_packages(include=["core", "core.*"]),
    python_requires=">=3.13",
    install_requires=["streamlit>=1.36", "pandas>=2.2"],
)
