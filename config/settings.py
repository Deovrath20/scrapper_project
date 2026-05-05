"""
Central configuration for the Google Maps Venue Scraper.
All tunable settings are defined here.
"""

import os

# ─────────────────────────────────────────────
# SEARCH CONFIGURATION
# ─────────────────────────────────────────────

CITY = "Ghaziabad"

# Areas / localities to search within the city.
# Each area is combined with each venue type to form a search query,
# e.g. "banquet hall in Indirapuram, Ghaziabad"
SEARCH_AREAS = [
"Indirapuram",
"Vaishali",
"Vasundhara",
"Kaushambi",
"Sahibabad",
"Mohan Nagar",
"Raj Nagar",
"Raj Nagar Extension",
"Kavi Nagar",
"Nehru Nagar",
"Crossing Republik",
"Wave City",
"Siddharth Vihar",
"Govindpuram",
"Pratap Vihar",
"Shastri Nagar",
"Lohia Nagar",
"Patel Nagar",
"Gandhi Nagar",
"Sanjay Nagar",
"Surya Nagar",
"Chander Nagar",
"Loni",
"Muradnagar",
"Modinagar",
"Nandgram",
"Pasonda",
"Karhera",
"Bhopura",
"Dasna",
"Pilkhua",
"Hapur Road",
"GT Road",
"Railway Road",
"Ghantaghar",
"Turab Nagar",
"Maliwara",
"Rajendra Nagar",
"Shalimar Garden",
"Lal Kuan",
"Duhai",
"Chhapraula",
"DLF Ankur Vihar",
"Chipiyana Buzurg",
"Tronica City",
"Indraprastha Yojna",
"Vijay Nagar",
"Mahurali",
"Ved Vihar",
"Ghukna",
"Raj Bagh",
"Lajpat Nagar",
"Pandav Nagar",
"Anand Vihar (Kaushambi)",
"Gagan Vihar",
"Shahibabad Industrial Area",
"Meerut Road Industrial Area",
"Bulandshahr Road Industrial Area",
"Loni Industrial Area",
"Hindan Residential Area",
"Panchsheel Enclave",
"Daulatpura",
"Masuri",
"Rasulpur Sikroda",
"Talabpur",
"Akash Nagar",
"Behta Hazipur",
"Defence Colony",
"Shiv Vihar",
"Elaichipur",
"Modern Railway City",
"Kaveri Enclave",
"Loni Dehat",
"Kushaliya",
"Dundahera",
"Ram Park",
"Panchvati Colony",
"Satyam Khand",
"Sundaram Khand",
"Nyay Khand",
"Ahinsa Khand",
"Vaibhav Khand",
"Niti Khand",
"Abhay Khand",
"Judges Enclave",
"Shanti Vihar",
"Aditya Mega City",
"Orange County",
"Shipra Suncity",
"Mahagunpuram",
"Asha Pushp Vihar",
"Neelpadam Kunj",
"Ramprastha Colony",
"Krishna Kunj",
"Chikamberpur",
"Naya Ganj",
"Delhi Gate",
"Madhopura",
"Sehani Khurd",
"Sehani Kala",
"Bamheta",
"Morti",
"Jalalabad",
"Makraida",
"Masauta",
"Mathurapur",
"Inayatpur",
"Kanauja",
"Nagla Firoj Mohanpur",
"Champat Nagar",
"Nigrawati",
"Mahiuddinpur",
"Dinanathpur Puthi",
"Didwari",
"Dausa Banjarpur",
"Bhowapur",
"Bhikkanpur",
"Bahadurpur",
"Ataur",
"Abidpur Manki",
"Ganga Rampur",
"Arifpur",
"Bhawanipur",
"Miswapur",
"Kajampur",
"Sadarpur",
"Raispur",
"Parson",
"Mandola",
"Afzalpur",
"Mainpur",
"Kotgaon",
"Bishnuli",
"Achheja",
"Athsaini",
"Alamgirpur",
"Allipur",
"Bagadpur",
"Bhadsyana",
"Bhagwanpur",
"Bharna",
"Buxer",
"Chandener",
"Dattyana",
"Deoli",
"Dautai",
]

VENUE_TYPES = [
"Banquet Hall",
"Farmhouse",
"Resort",
"Marriage Garden",
"Wedding Lawn",
"Palace Venue",
"Party Hall",
"Restaurant Venue",
"Cafe Venue",
"Rooftop Venue",
"Lounge",
"Club",
"Conference Hall",
"Meeting Room",
"Business Center",
"Auditorium",
"Community Hall",
"Stadium",
"Open Ground",
"Dharamshala",
"Society Hall",
"Poolside Venue",
"Garden Venue",
"Temple Hall",
"Gurudwara Hall",
"Hotel Banquet",
"Wedding Hall",
"Marriage Hall",
"Function Hall",
"Event Venue",
"Party Lawn",
"Wedding Venue",
]

# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
LOGS_DIR = os.path.join(PROJECT_ROOT, "logs")

CHROMEDRIVER_PATH = r"C:\selenium\chromedriver-win64\chromedriver.exe"

RAW_CSV = os.path.join(DATA_DIR, "venues_raw.csv")
CLEANED_XLSX = os.path.join(DATA_DIR, "venues_cleaned.xlsx")

# ─────────────────────────────────────────────
# SCRAPER BEHAVIOR
# ─────────────────────────────────────────────

MAX_SCROLL_ATTEMPTS = 50          # max scroll iterations per search
SCROLL_PAUSE_SECONDS = 2          # wait after each scroll

MIN_DELAY = 2                     # min random delay (seconds)
MAX_DELAY = 4                     # max random delay (seconds)

PAGE_LOAD_TIMEOUT = 30            # seconds to wait for a page to load
MAX_CONSECUTIVE_FAILURES = 3      # restart browser after this many failures
VENUE_RETRY_ATTEMPTS = 2          # retry a venue before giving up

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(message)s"
LOG_DATE_FORMAT = "%H:%M:%S"
