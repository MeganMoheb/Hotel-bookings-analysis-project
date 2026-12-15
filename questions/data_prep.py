"""
Shared data loading and cleaning for the Hotel Bookings project.
Dataset: hotel_bookings.csv (119390 rows, 32 columns)
After cleaning: ~87228 rows (duplicates/invalid ADR/zero-guest rows removed)
"""
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
CSV_PATH = DATA_DIR / "hotel_bookings.csv"

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_NUM = {m: i + 1 for i, m in enumerate(MONTHS)}


def load_raw():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")
    return pd.read_csv(CSV_PATH)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    clean = df.copy()
    clean.columns = clean.columns.str.strip().str.lower().str.replace(" ", "_")

    # Remove duplicates
    clean = clean.drop_duplicates()

    # Handle missing values
    clean["children"] = clean["children"].fillna(0)
    clean["country"] = clean["country"].fillna("Unknown")
    clean["agent"] = clean["agent"].fillna(0)
    clean["company"] = clean["company"].fillna(0)

    # Types
    clean["children"] = clean["children"].astype(int)
    clean["agent"] = clean["agent"].astype(int)
    clean["company"] = clean["company"].astype(int)
    clean["reservation_status_date"] = pd.to_datetime(
        clean["reservation_status_date"], errors="coerce"
    )

    # Remove invalid ADR and zero-guest bookings
    clean = clean[(clean["adr"] >= 0) & (clean["adr"] < 1000)]
    clean = clean[(clean["adults"] + clean["children"] + clean["babies"]) > 0]

    return clean.copy()


def add_common_features(clean: pd.DataFrame) -> pd.DataFrame:
    clean = clean.copy()
    clean["total_nights"] = clean["stays_in_weekend_nights"] + clean["stays_in_week_nights"]
    clean["booking_revenue"] = clean["adr"] * clean["total_nights"]
    clean["realized_revenue"] = np.where(clean["is_canceled"] == 0, clean["booking_revenue"], 0)
    clean["lost_revenue"] = np.where(clean["is_canceled"] == 1, clean["booking_revenue"], 0)
    clean["arrival_month_num"] = clean["arrival_date_month"].map(MONTH_NUM)
    clean["arrival_date"] = pd.to_datetime(
        dict(
            year=clean["arrival_date_year"],
            month=clean["arrival_month_num"],
            day=clean["arrival_date_day_of_month"],
        ),
        errors="coerce",
    )
    clean["room_changed"] = clean["reserved_room_type"] != clean["assigned_room_type"]

    # Family & guest-type flags (used by Q19–Q20)
    clean["is_family"] = (clean["children"] > 0) | (clean["babies"] > 0)
    clean["guest_type"] = clean["is_repeated_guest"].map({0: "New", 1: "Repeated"}).fillna("New")
    return clean


def load_clean():
    df = load_raw()
    clean = clean_data(df)
    return add_common_features(clean)


if __name__ == "__main__":
    raw = load_raw()
    print("Raw shape:", raw.shape)
    clean = load_clean()
    print("Cleaned shape:", clean.shape)
    out = DATA_DIR / "hotel_bookings_clean.csv"
    clean.to_csv(out, index=False)
    print("Saved:", out)
