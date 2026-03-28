"""
Setup pour le package comptabilite_sahel
Moteur comptable SYSCOHADA pour applications Mali
"""

from setuptools import setup, find_packages
from pathlib import Path

# Lire le contenu du README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="comptabilite-sahel",
    version="1.0.0",
    author="Sahel Solutions",
    author_email="contact@sahel-solutions.com",
    description="Moteur comptable SYSCOHADA pour applications Mali et zone UEMOA",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Bluesof2022/comptabilite_sahel",
    packages=find_packages(exclude=["tests", "tests.*", "ui", "ui.*"]),
    include_package_data=True,
    package_data={
        "comptabilite_sahel": [
            "syscohada/*.json",
            "ui/styles/*.qss",
            "ui/resources/icons/*",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Developers",
        "Topic :: Office/Business :: Financial :: Accounting",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "python-dateutil>=2.8.0",
    ],
    extras_require={
        "sql": ["sqlalchemy>=1.4.0"],
        "excel": ["openpyxl>=3.0.0"],
        "pdf": ["reportlab>=3.6.0"],
        "full": [
            "sqlalchemy>=1.4.0",
            "openpyxl>=3.0.0",
            "reportlab>=3.6.0"
        ],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/Bluesof2022/comptabilite_sahel/issues",
        "Source": "https://github.com/Bluesof2022/comptabilite_sahel",
    },
    keywords=[
        "comptabilité",
        "syscohada",
        "ohada",
        "accounting",
        "mali",
        "xof",
        "bilan",
        "compte-resultat",
        "fiscalite",
        "uemoa"
    ],
    entry_points={
        "console_scripts": [
            "compta-sahel=comptabilite_sahel.main:main",
        ],
    },
)

