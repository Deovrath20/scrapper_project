"""
Entry point — clean raw CSV data and export to formatted Excel.

Usage:
    python run_cleaner.py
"""

from cleaner.pipeline import run_cleaner

if __name__ == "__main__":
    run_cleaner()
