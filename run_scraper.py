"""
Entry point — run the Google Maps venue scraper.

Usage:
    python run_scraper.py
"""

import logging
import os

from config.settings import LOG_LEVEL, LOG_FORMAT, LOG_DATE_FORMAT, DATA_DIR
from scraper.runner import run_scraper

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
    )

    run_scraper()
