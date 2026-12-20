import pandas as pd
from pathlib import Path

print("\nSTEP 20 - UNMATCHED PATTERN ANALYSIS")

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

card_only = pd.read_csv(
    OUTPUT_DIR / "card_status_only_monthly_keys.csv",
    dtype={"distCode": str, "shopNo": str}
)

trans_only = pd.read_csv(
    OUTPUT_DIR / "transactions_only_monthly_keys.csv",
    dtype={"distCode": str, "shopNo": str}
)

missing_locations = pd.read_csv(
    OUTPUT_DIR / "shops_missing_location_details.csv",
    dtype={"distCode": str, "shopNo": str}
)

# Separate expected June 2025 coverage gap
expected_june = card_only[
    (card_only["year"] == 2025) &
    (card_only["month"] == 6)
].copy()

remaining_card_only = card_only.drop(
    expected_june.index
).copy()

print("\nCARD STATUS-ONLY ANALYSIS")
print("Total unmatched keys:", len(card_only))
print("June 2025 unmatched keys:", len(expected_june))
print("Other-month unmatched keys:", len(remaining_card_only))

# Monthly breakdown after excluding June 2025
card_monthly = (
    remaining_card_only.groupby(["year", "month"])
    .size()
    .reset_index(name="Unmatched_Key_Count")
    .sort_values(["year", "month"])
)

# District breakdown
card_district = (
    remaining_card_only.groupby("distCode")
    .agg(
        Unmatched_Monthly_Keys=("shopNo", "count"),
        Unique_Shops=("shopNo", "nunique")
    )
    .reset_index()
    .sort_values("Unmatched_Monthly_Keys", ascending=False)
)

trans_district = (
    trans_only.groupby("distCode")
    .agg(
        Unmatched_Monthly_Keys=("shopNo", "count"),
        Unique_Shops=("shopNo", "nunique")
    )
    .reset_index()
    .sort_values("Unmatched_Monthly_Keys", ascending=False)
)

location_district = (
    missing_locations.groupby("distCode")
    .agg(
        Shops_Missing_Location=("shopNo", "nunique")
    )
    .reset_index()
    .sort_values("Shops_Missing_Location", ascending=False)
)

# Save reports
expected_june.to_csv(
    OUTPUT_DIR / "expected_june_2025_card_only.csv",
    index=False
)

remaining_card_only.to_csv(
    OUTPUT_DIR / "remaining_card_only_keys.csv",
    index=False
)

card_monthly.to_csv(
    OUTPUT_DIR / "remaining_card_only_monthly.csv",
    index=False
)

card_district.to_csv(
    OUTPUT_DIR / "card_only_district_summary.csv",
    index=False
)

trans_district.to_csv(
    OUTPUT_DIR / "transaction_only_district_summary.csv",
    index=False
)

location_district.to_csv(
    OUTPUT_DIR / "missing_location_district_summary.csv",
    index=False
)

print("\nCARD STATUS-ONLY BY MONTH (EXCLUDING JUNE 2025)")
print(card_monthly.to_string(index=False))

print("\nTOP 10 DISTRICTS - CARD STATUS ONLY")
print(card_district.head(10).to_string(index=False))

print("\nTOP 10 DISTRICTS - TRANSACTIONS ONLY")
print(trans_district.head(10).to_string(index=False))

print("\nTOP 10 DISTRICTS - MISSING LOCATIONS")
print(location_district.head(10).to_string(index=False))

print("\nReports saved in outputs folder.")
print("\nSTEP 20 COMPLETED SUCCESSFULLY")