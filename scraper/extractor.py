"""
Data extraction — scrolling results and extracting venue details from Google Maps.
"""

import time
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from config.settings import MAX_SCROLL_ATTEMPTS, SCROLL_PAUSE_SECONDS

log = logging.getLogger("venue_scraper")


def safe_text(element):
    """Return stripped text or empty string."""
    try:
        return element.text.strip()
    except Exception:
        return ""


def scroll_results_panel(driver, wait):
    """
    Scroll the results feed until no new results load or max attempts reached.
    Returns the number of result elements found.
    """
    try:
        feed = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
        )
    except Exception:
        log.warning("Could not find results feed container.")
        return 0

    previous_count = 0
    no_change_streak = 0

    for attempt in range(MAX_SCROLL_ATTEMPTS):
        driver.execute_script(
            "arguments[0].scrollTop = arguments[0].scrollHeight", feed
        )
        time.sleep(SCROLL_PAUSE_SECONDS)

        # Check for "end of list" indicator
        try:
            end_marker = driver.find_elements(By.CSS_SELECTOR, 'span.HlvSq')
            if end_marker:
                log.info("Reached end of results list.")
                break
        except Exception:
            pass

        try:
            page_source = feed.get_attribute("innerHTML")
            if "You've reached the end of the list" in page_source:
                log.info("Reached end of results list (text detected).")
                break
        except Exception:
            pass

        results = driver.find_elements(By.CSS_SELECTOR, 'div[role="feed"] > div > div[jsaction]')
        current_count = len(results)

        if current_count == previous_count:
            no_change_streak += 1
            if no_change_streak >= 5:
                log.info(f"No new results after {no_change_streak} scrolls. Stopping.")
                break
        else:
            no_change_streak = 0
            log.info(f"Scroll {attempt+1}: {current_count} results loaded so far...")

        previous_count = current_count

    final_results = driver.find_elements(By.CSS_SELECTOR, 'div[role="feed"] > div > div[jsaction]')
    return len(final_results)


def extract_venue_details(driver, wait):
    """
    Extract venue details from the currently open detail panel.
    Returns a dict with name, phone, address, rating, reviews.
    """
    details = {
        "name": "",
        "phone": "",
        "address": "",
        "rating": "",
        "reviews": "",
    }

    # ── Name ──
    try:
        name_el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1")))
        details["name"] = safe_text(name_el)
    except Exception:
        log.debug("Could not extract venue name.")

    # ── Rating ──
    try:
        rating_el = driver.find_element(By.CSS_SELECTOR, 'div.F7nice span[aria-hidden="true"]')
        details["rating"] = safe_text(rating_el)
    except Exception:
        log.debug("Could not extract rating.")

    # ── Review count ──
    try:
        review_els = driver.find_elements(By.CSS_SELECTOR, 'div.F7nice span[aria-label]')
        for el in review_els:
            aria = el.get_attribute("aria-label") or ""
            if "review" in aria.lower():
                details["reviews"] = aria.strip()
                break
    except Exception:
        log.debug("Could not extract review count.")

    # ── Address ──
    try:
        address_btn = driver.find_element(
            By.CSS_SELECTOR, 'button[data-item-id="address"]'
        )
        aria = address_btn.get_attribute("aria-label") or ""
        details["address"] = aria.replace("Address: ", "").strip()
    except Exception:
        try:
            address_btn = driver.find_element(
                By.CSS_SELECTOR, '[data-item-id*="address"]'
            )
            aria = address_btn.get_attribute("aria-label") or ""
            details["address"] = aria.replace("Address: ", "").strip()
        except Exception:
            log.debug("Could not extract address.")

    # ── Phone ──
    try:
        phone_btn = driver.find_element(
            By.CSS_SELECTOR, 'button[data-item-id^="phone:"]'
        )
        aria = phone_btn.get_attribute("aria-label") or ""
        details["phone"] = aria.replace("Phone: ", "").strip()
    except Exception:
        log.debug("Could not extract phone number.")

    return details
