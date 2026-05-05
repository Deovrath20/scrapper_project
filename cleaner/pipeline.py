"""
Pipeline — reads raw CSV, applies all cleaning transforms, exports to Excel.
"""

import os
import pandas as pd

from config.settings import RAW_CSV, CLEANED_XLSX, DATA_DIR
from cleaner.transforms import (
    clean_name, clean_phone, clean_address, clean_type,
    clean_reviews, extract_area, extract_pincode,
)
from cleaner.exporter import export_to_excel


def run_cleaner():
    """Full cleaning pipeline: CSV -> clean DataFrame -> formatted Excel."""
    os.makedirs(DATA_DIR, exist_ok=True)

    print(f"Reading raw data from: {RAW_CSV}")
    df = pd.read_csv(RAW_CSV)

    # Drop empty rows
    df.dropna(how="all", inplace=True)
    df = df[df["Name"].notna() & (df["Name"].str.strip() != "")]

    # Apply transforms
    df["Name"] = df["Name"].apply(clean_name)
    df["Phone"] = df["Phone"].apply(clean_phone)
    df["Address"] = df["Address"].apply(clean_address)
    df["Type"] = df["Type"].apply(clean_type)
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Reviews"] = df["Reviews"].apply(clean_reviews)

    # Sort by rating then reviews
    df.sort_values(by=["Rating", "Reviews"], ascending=[False, False], inplace=True)

    # Add serial number
    df.insert(0, "S.No", range(1, len(df) + 1))

    # Extract city and pincode from address
    df["Area"] = df["Address"].apply(extract_area)
    df["Pincode"] = df["Address"].apply(extract_pincode)

    # Final column order
    df = df[["S.No", "Name", "Type", "Rating", "Reviews", "Phone", "Address", "Area", "Pincode"]]

    # Export
    export_to_excel(df, CLEANED_XLSX)

    # Summary
    print(f"\n[OK] Exported to: {os.path.abspath(CLEANED_XLSX)}")
    print(f"   Total venues: {len(df)}")
    print(f"\nBy Type:")
    print(df["Type"].value_counts().to_string())
    print(f"\nRating Distribution:")
    print(f"   4.5+ (Excellent): {len(df[df['Rating'] >= 4.5])}")
    print(f"   4.0-4.4 (Good):   {len(df[(df['Rating'] >= 4.0) & (df['Rating'] < 4.5)])}")
    print(f"   Below 4.0:        {len(df[df['Rating'] < 4.0])}")
    print(f"   No rating:        {len(df[df['Rating'].isna()])}")
