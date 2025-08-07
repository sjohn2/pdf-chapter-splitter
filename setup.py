#!/usr/bin/env python3
"""
PDF Chapter Splitter - Splits PDFs into chapters based on table of contents
"""

import os
import re
import sys
from setuptools import setup, find_packages

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

setup(
    name="pdf-chapter-splitter",
    version="1.0.0",
    author="[YOUR_NAME]",
    author_email="[YOUR_EMAIL]",
    description="A powerful Python tool that automatically splits PDF textbooks into individual chapter files",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/[YOUR_USERNAME]/pdf-splitter",
    project_urls={
        "Bug Reports": "https://github.com/[YOUR_USERNAME]/pdf-splitter/issues",
        "Source": "https://github.com/[YOUR_USERNAME]/pdf-splitter",
        "Documentation": "https://github.com/[YOUR_USERNAME]/pdf-splitter#readme",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Markup",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyMuPDF>=1.23.8",
        "pytesseract>=0.3.10",
        "Pillow>=10.0.1",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
            "pre-commit>=2.0",
        ],
        "test": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "pdf-splitter=main:main",
        ],
    },
    keywords="pdf, chapter, split, ocr, text, extraction, education, research",
    license="MIT",
    platforms=["any"],
) 