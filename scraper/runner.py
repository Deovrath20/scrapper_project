"""
Scraper orchestration — main scraping loop, deduplication, and CSV export.
"""

import csv
import time
import random
import logging
import urllib.parse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config.settings import (
    CITY, VENUE_TYPES, SEARCH_AREAS, RAW_CSV, MIN_DELAY, MAX_DELAY,
    MAX_CONSECUTIVE_FAILURES,
)
from scraper.browser import create_driver, is_browser_alive, restart_browser, safe_get
from scraper.extractor import scroll_results_panel, extract_venue_details

log = logging.getLogger("venue_scraper")


def random_delay(low=MIN_DELAY, high=MAX_DELAY):
    """Sleep for a random duration to appear human-like."""
    time.sleep(random.uniform(low, high))


def save_to_csv(venues):
    """Save the list of venue dicts to a CSV file."""
    fieldnames = ["Name", "Phone", "Address", "Type", "Rating", "Reviews"]

    with open(RAW_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for v in venues:
            writer.writerow({
                "Name": v.get("name", ""),
                "Phone": v.get("phone", ""),
                "Address": v.get("address", ""),
                "Type": v.get("type", ""),
                "Rating": v.get("rating", ""),
                "Reviews": v.get("reviews", ""),
            })

    log.info(f"Saved {len(venues)} venues to {RAW_CSV}")


def _build_search_queries():
    """Build all (query_string, venue_type) pairs: area x venue_type."""
    queries = []
    for area in SEARCH_AREAS:
        for venue_type in VENUE_TYPES:
            query = f"{venue_type} in {area}, {CITY}"
            queries.append((query, venue_type))
    return queries


def run_scraper():
    """Main entry point — orchestrates the full scraping workflow."""
    queries = _build_search_queries()
    total_searches = len(queries)

    log.info("=" * 60)
    log.info("  GOOGLE MAPS VENUE SCRAPER -- Starting")
    log.info(f"  City       : {CITY}")
    log.info(f"  Areas      : {len(SEARCH_AREAS)}")
    log.info(f"  Venue types: {len(VENUE_TYPES)}")
    log.info(f"  Searches   : {total_searches} (area x type)")
    log.info("=" * 60)

    driver = create_driver()
    wait = WebDriverWait(driver, 15)

    all_venues = []
    seen_names = set()
    total_scraped = 0
    total_skipped = 0
    total_failed = 0
    consecutive_failures = 0

    try:
        for search_idx, (query, venue_type) in enumerate(queries, start=1):
            log.info("-" * 50)
            log.info(f'[{search_idx}/{total_searches}] Searching: "{query}"')
            log.info("-" * 50)

            encoded_query = urllib.parse.quote_plus(query)
            search_url = f"https://www.google.com/maps/search/{encoded_query}/"
            if not safe_get(driver, search_url):
                log.error("Failed to load search URL. Restarting browser...")
                driver = restart_browser(driver)
                wait = WebDriverWait(driver, 15)
                if not safe_get(driver, search_url):
                    log.error(f"Still can't load search. Skipping '{venue_type}'.")
                    continue
            random_delay(4, 6)

            # Handle possible consent / cookie banner
            try:
                consent_btn = driver.find_element(
                    By.CSS_SELECTOR, 'button[aria-label="Accept all"]'
                )
                consent_btn.click()
                log.info("Dismissed cookie consent banner.")
                random_delay(2, 3)
            except Exception:
                pass

            # Check if we got a results list or a single place
            try:
                wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
                )
            except Exception:
                log.info("No feed found -- possibly a single result or no results.")
                try:
                    details = extract_venue_details(driver, wait)
                    if details["name"] and details["name"] not in seen_names:
                        details["type"] = venue_type
                        all_venues.append(details)
                        seen_names.add(details["name"])
                        total_scraped += 1
                        log.info(f"  + {details['name']}")
                except Exception:
                    pass
                continue

            # Scroll to load all results
            num_results = scroll_results_panel(driver, wait)
            log.info(f"Total results loaded: {num_results}")

            if num_results == 0:
                log.warning("No results found for this search.")
                continue

            # Collect all result links
            result_cards = driver.find_elements(
                By.CSS_SELECTOR, 'div[role="feed"] a[href*="/maps/place/"]'
            )
            venue_links = []
            seen_links = set()
            for card in result_cards:
                href = card.get_attribute("href")
                if href and href not in seen_links:
                    seen_links.add(href)
                    venue_links.append(href)

            log.info(f"Found {len(venue_links)} unique venue links.")

            # Visit each venue and extract details
            for i, link in enumerate(venue_links):
                try:
                    log.info(f"  [{i+1}/{len(venue_links)}] Opening venue...")

                    if not is_browser_alive(driver):
                        log.warning("Browser is unresponsive. Restarting...")
                        driver = restart_browser(driver)
                        wait = WebDriverWait(driver, 15)
                        consecutive_failures = 0

                    if not safe_get(driver, link):
                        consecutive_failures += 1
                        total_failed += 1
                        log.error(f"  x Failed to navigate to venue {i+1}")

                        if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                            driver = restart_browser(driver)
                            wait = WebDriverWait(driver, 15)
                            consecutive_failures = 0
                        continue

                    random_delay(2, 4)

                    try:
                        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1")))
                    except Exception:
                        log.warning(f"  x Detail panel didn't load for venue {i+1}. Skipping.")
                        consecutive_failures += 1
                        total_failed += 1
                        if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                            driver = restart_browser(driver)
                            wait = WebDriverWait(driver, 15)
                            consecutive_failures = 0
                        continue

                    details = extract_venue_details(driver, wait)

                    if not details["name"]:
                        log.warning(f"  x Could not get name for venue {i+1}. Skipping.")
                        total_failed += 1
                        continue

                    if details["name"] in seen_names:
                        log.info(f"  ~ Duplicate: {details['name']}. Skipping.")
                        total_skipped += 1
                        continue

                    details["type"] = venue_type
                    all_venues.append(details)
                    seen_names.add(details["name"])
                    total_scraped += 1
                    consecutive_failures = 0

                    log.info(
                        f"  + {details['name']} | "
                        f"Ph: {details['phone'] or 'N/A'} | "
                        f"Rating: {details['rating'] or 'N/A'}"
                    )

                except Exception as e:
                    log.error(f"  x Error scraping venue {i+1}: {e}")
                    consecutive_failures += 1
                    total_failed += 1

                    if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                        driver = restart_browser(driver)
                        wait = WebDriverWait(driver, 15)
                        consecutive_failures = 0
                    continue

            # Save progress after each venue type
            if all_venues:
                save_to_csv(all_venues)
                log.info(f"Progress saved. {total_scraped} venues in CSV so far.")

            log.info(f'Finished "{venue_type}" -- scraped {total_scraped} total so far.')

    except KeyboardInterrupt:
        log.warning("Interrupted by user. Saving collected data...")

    finally:
        if all_venues:
            save_to_csv(all_venues)
        else:
            log.warning("No venues were scraped. CSV not created.")

        log.info("=" * 60)
        log.info("  SCRAPING COMPLETE -- SUMMARY")
        log.info(f"  Total venues scraped : {total_scraped}")
        log.info(f"  Duplicates skipped   : {total_skipped}")
        log.info(f"  Failed extractions   : {total_failed}")
        log.info(f"  CSV saved to         : {RAW_CSV}")
        log.info("=" * 60)

        try:
            driver.quit()
        except Exception:
            pass
