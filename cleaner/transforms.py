"""
Data transformation functions — each function cleans one column/field.
"""

import re
import pandas as pd

# ─────────────────────────────────────────────
# All recognised Ghaziabad areas / localities
# ─────────────────────────────────────────────

GHAZIABAD_AREAS = [
    # Major localities
    "Indirapuram", "Indrapuram",  # common misspelling
    "Vaishali",
    "Vasundhara",
    "Kaushambi",
    "Sahibabad",
    "Mohan Nagar",
    "Raj Nagar Extension",       # must come before "Raj Nagar"
    "Raj Nagar",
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
    # Broader (fallback)
    "Ghaziabad",
]

# Build regex patterns from the area list (longest first to avoid partial matches)
_AREAS_BY_LENGTH = sorted(GHAZIABAD_AREAS, key=len, reverse=True)
_AREA_PATTERN = "|".join(re.escape(a) for a in _AREAS_BY_LENGTH)

# Pattern used in clean_name to strip trailing " in <area>..." text
_NAME_AREA_RE = re.compile(
    rf'\s+in\s+({_AREA_PATTERN}).*$',
    re.IGNORECASE,
)

# Pattern used in extract_area to find the first matching area in an address
_ADDR_AREA_RE = re.compile(
    rf'({_AREA_PATTERN})',
    re.IGNORECASE,
)


def clean_name(name):
    """Remove promotional text and standardize venue names."""
    if pd.isna(name):
        return name
    name = re.split(r'\s*\|\|?\s*', name)[0].strip()
    name = _NAME_AREA_RE.sub('', name)
    name = re.sub(
        r'^Best\s+(Banquet|Wedding|Party)\s+(Hall|Venue)\s+(in\s+)?',
        '', name, flags=re.IGNORECASE,
    )
    name = re.sub(r'\s+', ' ', name).strip().rstrip(',').strip()
    return name


def clean_phone(phone):
    """Standardize phone numbers to +91-XXXXXXXXXX format."""
    if pd.isna(phone) or str(phone).strip() == "":
        return ""
    phone = str(phone).strip()
    digits = re.sub(r'\D', '', phone)
    if not digits:
        return ""
    if len(digits) == 10:
        return f"+91-{digits}"
    elif len(digits) == 11 and digits.startswith('0'):
        return f"+91-{digits[1:]}"
    elif len(digits) == 12 and digits.startswith('91'):
        return f"+91-{digits[2:]}"
    return phone.strip()


def clean_address(addr):
    """Remove Google Plus codes and normalize addresses."""
    if pd.isna(addr):
        return addr
    addr = str(addr).strip()
    addr = re.sub(r'^[A-Z0-9]{4}\+[A-Z0-9]{2,4},?\s*', '', addr)
    addr = re.sub(r'^main,?\s*', '', addr, flags=re.IGNORECASE)
    return re.sub(r'\s+', ' ', addr).strip()


def clean_type(t):
    """Title-case venue types."""
    if pd.isna(t):
        return t
    return str(t).strip().title()


def clean_reviews(rev):
    """Extract numeric review count from strings like '3,024 reviews'."""
    if pd.isna(rev):
        return 0
    rev = re.sub(r'[^\d,]', '', str(rev).strip()).replace(',', '')
    return int(rev) if rev else 0


def extract_area(addr):
    """Extract the most specific Ghaziabad area/locality from an address."""
    if pd.isna(addr):
        return ""
    match = _ADDR_AREA_RE.search(str(addr))
    if match:
        # Normalise "Indrapuram" -> "Indirapuram"
        area = match.group(1).title()
        if area == "Indrapuram":
            area = "Indirapuram"
        return area
    return ""


# Keep backward-compatible alias
extract_city = extract_area


def extract_pincode(addr):
    """Extract 6-digit pincode from address string."""
    if pd.isna(addr):
        return ""
    match = re.search(r'\b(\d{6})\b', str(addr))
    return match.group(1) if match else ""
