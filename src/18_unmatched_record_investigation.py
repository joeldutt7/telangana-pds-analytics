import pandas as pd
from pathlib import Path

print("\nSTEP 19 - UNMATCHED RECORD INVESTIGATION")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

# Load master datasets
transactions = pd.read_csv(
    PROCESSED_DIR / "transactions_master.csv",
    dtype={"distCode": str, "shopNo": str}
)

card_status = pd.read_csv(
    PROCESSED_DIR / "card_status_master.csv",
    dtype={"distCode": str, "shopNo": str}
)

locations = pd.read_csv(
    PROCESSED_DIR / "shop_locations_master.csv",
    dtype={"distCode": str, "shopNo": str}
)

SHOP_KEYS = ["distCode", "shopNo"]
MONTHLY_KEYS = SHOP_KEYS + ["year", "month"]

# Clean join keys
for df in [transactions, card_status, locations]:
    for col in SHOP_KEYS:
        df[col] = df[col].str.strip()

for df in [transactions, card_status]:
    for col in ["year", "month"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Create unique valid monthly keys
trans_keys = (
    transactions.dropna(subset=MONTHLY_KEYS)[MONTHLY_KEYS]
    .drop_duplicates()
)

card_keys = (
    card_status.dropna(subset=MONTHLY_KEYS)[MONTHLY_KEYS]
    .drop_duplicates()
)

# Compare monthly keys
monthly_comparison = trans_keys.merge(
    card_keys,
    on=MONTHLY_KEYS,
    how="outer",
    indicator=True
)

# Extract unmatched records
card_only = monthly_comparison[
    monthly_comparison["_merge"] == "right_only"
].drop(columns="_merge")

trans_only = monthly_comparison[
    monthly_comparison["_merge"] == "left_only"
].drop(columns="_merge")

# Monthly breakdown of unmatched records
card_only_by_month = (
    card_only.groupby(["year", "month"])
    .size()
    .reset_index(name="Card_Only_Key_Count")
    .sort_values(["year", "month"])
)

trans_only_by_month = (
    trans_only.groupby(["year", "month"])
    .size()
    .reset_index(name="Transaction_Only_Key_Count")
    .sort_values(["year", "month"])
)

# Shop locations missing from location master
activity_shops = pd.concat(
    [
        transactions[SHOP_KEYS],
        card_status[SHOP_KEYS]
    ],
    ignore_index=True
).dropna().drop_duplicates()

location_shops = locations[SHOP_KEYS].dropna().drop_duplicates()

location_comparison = activity_shops.merge(
    location_shops,
    on=SHOP_KEYS,
    how="left",
    indicator=True
)

missing_location_shops = location_comparison[
    location_comparison["_merge"] == "left_only"
].drop(columns="_merge")

# Save detailed reports
card_only.to_csv(
    OUTPUT_DIR / "card_status_only_monthly_keys.csv",
    index=False
)

trans_only.to_csv(
    OUTPUT_DIR / "transactions_only_monthly_keys.csv",
    index=False
)

card_only_by_month.to_csv(
    OUTPUT_DIR / "card_only_monthly_breakdown.csv",
    index=False
)

trans_only_by_month.to_csv(
    OUTPUT_DIR / "transactions_only_monthly_breakdown.csv",
    index=False
)

missing_location_shops.to_csv(
    OUTPUT_DIR / "shops_missing_location_details.csv",
    index=False
)

print("\nUNMATCHED MONTHLY KEY SUMMARY")
print("Card Status only:", len(card_only))
print("Transactions only:", len(trans_only))

print("\nCARD STATUS ONLY - YEAR/MONTH BREAKDOWN")
print(card_only_by_month.to_string(index=False))

print("\nTRANSACTIONS ONLY - YEAR/MONTH BREAKDOWN")
print(trans_only_by_month.to_string(index=False))

print("\nSHOPS WITHOUT LOCATION RECORDS")
print("Missing location shops:", len(missing_location_shops))

print("\nReports saved successfully.")
print("\nSTEP 19 COMPLETED")