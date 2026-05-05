# Google Maps Venue Scraper

A modular Python tool that scrapes venue data (banquet halls, wedding halls, etc.) from Google Maps and exports clean, formatted Excel reports.

## Project Structure

```
scrap/
|
|-- run_scraper.py          # Entry point: run the scraper
|-- run_cleaner.py          # Entry point: clean data & export Excel
|-- requirements.txt        # Python dependencies
|-- README.md
|
|-- config/                 # Configuration
|   |-- __init__.py
|   |-- settings.py         # All tunable settings (city, paths, delays, etc.)
|
|-- scraper/                # Scraping logic
|   |-- __init__.py
|   |-- browser.py          # Chrome driver setup, health checks, navigation
|   |-- extractor.py        # Scroll results, extract venue details
|   |-- runner.py           # Main scraping loop & orchestration
|
|-- cleaner/                # Data cleaning & export
|   |-- __init__.py
|   |-- transforms.py       # Individual cleaning functions (name, phone, etc.)
|   |-- exporter.py         # Excel formatting & export
|   |-- pipeline.py         # Full cleaning pipeline (CSV -> Excel)
|
|-- data/                   # Input & output data (git-ignored)
|   |-- venues_raw.csv      # Raw scraped data
|   |-- venues_cleaned.xlsx # Cleaned & formatted Excel report
```

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the scraper
```bash
python run_scraper.py
```
This will open Chrome, search Google Maps for venues in Ghaziabad, and save raw data to `data/venues_raw.csv`.

### 3. Clean & export
```bash
python run_cleaner.py
```
This reads the raw CSV, cleans all fields, and exports a formatted Excel file to `data/venues_cleaned.xlsx`.

## Configuration

All settings are in `config/settings.py`:

| Setting | Description | Default |
|---------|-------------|---------|
| `CITY` | Target city for searching | `Ghaziabad` |
| `VENUE_TYPES` | List of venue categories to search | 7 types |
| `CHROMEDRIVER_PATH` | Path to ChromeDriver executable | `C:\selenium\...` |
| `MAX_SCROLL_ATTEMPTS` | Max scrolls per search to load results | `50` |
| `MIN_DELAY` / `MAX_DELAY` | Random delay range between actions | `2-4s` |

## Data Cleaning

The cleaner applies these transformations:
- **Names**: Removes promotional text (`"Best Banquet Hall in..."`)
- **Phone**: Standardizes to `+91-XXXXXXXXXX` format
- **Address**: Removes Google Plus codes, normalizes whitespace
- **Type**: Title-cases (`banquet hall` -> `Banquet Hall`)
- **Rating**: Color-coded in Excel (green/yellow/red)
- **Reviews**: Extracts numeric count (`"3,024 reviews"` -> `3024`)
- **Adds**: City and Pincode columns extracted from addresses
