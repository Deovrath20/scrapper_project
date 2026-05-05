"""
Browser management — driver creation, health checks, and safe navigation.
"""

import time
import logging

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import CHROMEDRIVER_PATH, PAGE_LOAD_TIMEOUT

log = logging.getLogger("venue_scraper")


def create_driver():
    """Create a Chrome WebDriver with anti-detection options."""
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    service = Service(CHROMEDRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)

    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    driver.set_script_timeout(PAGE_LOAD_TIMEOUT)

    # Remove the webdriver flag from navigator to reduce detection
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"},
    )

    return driver


def is_browser_alive(driver):
    """Check if the browser session is still responsive."""
    try:
        _ = driver.title
        return True
    except Exception:
        return False


def restart_browser(driver):
    """Safely quit the old driver and create a fresh one."""
    log.warning("Restarting browser to recover from failures...")
    try:
        driver.quit()
    except Exception:
        pass
    time.sleep(3)
    new_driver = create_driver()
    log.info("Browser restarted successfully.")
    return new_driver


def safe_get(driver, url, retries=2):
    """
    Navigate to a URL with retry logic and timeout handling.
    Returns True if navigation succeeded, False otherwise.
    """
    for attempt in range(retries):
        try:
            driver.get(url)
            return True
        except Exception as e:
            log.warning(f"Navigation attempt {attempt+1}/{retries} failed: {type(e).__name__}")
            if attempt < retries - 1:
                time.sleep(2)
    return False
