import pandas as pd
from pathlib import Path

print("\nSTEP 18 - TRIPLE-JOIN READINESS AUDIT")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

# Load consolidated datasets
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

KEYS = ["distCode", "shopNo"]
MONTHLY_KEYS = KEYS + ["month", "year"]

# Normalize join keys
for df in [transactions, card_status, locations]:
    for col in KEYS:
        df[col] = df[col].str.strip()

# Normalize month/year for monthly datasets
for df in [transactions, card_status]:
    for col in ["month", "year"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid join keys only for audit comparisons
def valid_keys(df, keys):
    return df.dropna(subset=keys).copy()

transactions_valid = valid_keys(transactions, MONTHLY_KEYS)
card_valid = valid_keys(card_status, MONTHLY_KEYS)
locations_valid = valid_keys(locations, KEYS)

# 1. Basic dataset information
datasets = {
    "Transactions": transactions,
    "Card Status": card_status,
    "Shop Locations": locations
}

summary = []

for name, df in datasets.items():
    summary.append({
        "Dataset": name,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Unique_Shops": df[KEYS].drop_duplicates().shape[0],
        "Missing_Join_Key_Rows": int(
            df[KEYS].isna().any(axis=1).sum()
        )
    })

summary_df = pd.DataFrame(summary)

# 2. Check monthly key uniqueness
monthly_results = []

for name, df in [
    ("Transactions", transactions_valid),
    ("Card Status", card_valid)
]:
    duplicate_count = int(
        df.duplicated(subset=MONTHLY_KEYS, keep=False).sum()
    )

    monthly_results.append({
        "Dataset": name,
        "Rows": len(df),
        "Unique_Monthly_Keys": df[MONTHLY_KEYS].drop_duplicates().shape[0],
        "Duplicate_Monthly_Key_Rows": duplicate_count
    })

monthly_df = pd.DataFrame(monthly_results)

# 3. Compare monthly coverage
transaction_months = set(
    map(tuple, transactions_valid[["year", "month"]]
        .drop_duplicates().values)
)

card_months = set(
    map(tuple, card_valid[["year", "month"]]
        .drop_duplicates().values)
)

common_months = transaction_months & card_months
transaction_only = transaction_months - card_months
card_only = card_months - transaction_months

coverage_df = pd.DataFrame([
    {
        "Category": "Common Months",
        "Count": len(common_months),
        "Details": str(sorted(common_months))
    },
    {
        "Category": "Transactions Only",
        "Count": len(transaction_only),
        "Details": str(sorted(transaction_only))
    },
    {
        "Category": "Card Status Only",
        "Count": len(card_only),
        "Details": str(sorted(card_only))
    }
])

# 4. Compare monthly shop keys
transaction_keys = transactions_valid[MONTHLY_KEYS].drop_duplicates()
card_keys = card_valid[MONTHLY_KEYS].drop_duplicates()

monthly_match = transaction_keys.merge(
    card_keys,
    on=MONTHLY_KEYS,
    how="outer",
    indicator=True
)

monthly_match_summary = (
    monthly_match["_merge"].value_counts()
    .rename_axis("Match_Status")
    .reset_index(name="Key_Count")
)

# 5. Check shop-location matching
transaction_shops = transactions_valid[KEYS].drop_duplicates()
card_shops = card_valid[KEYS].drop_duplicates()
location_shops = locations_valid[KEYS].drop_duplicates()

activity_shops = pd.concat(
    [transaction_shops, card_shops],
    ignore_index=True
).drop_duplicates()

shop_match = activity_shops.merge(
    location_shops,
    on=KEYS,
    how="left",
    indicator=True
)

location_match_summary = (
    shop_match["_merge"].value_counts()
    .rename_axis("Location_Match_Status")
    .reset_index(name="Shop_Count")
)

# 6. Identify common non-key columns
transaction_nonkeys = set(transactions.columns) - set(MONTHLY_KEYS)
card_nonkeys = set(card_status.columns) - set(MONTHLY_KEYS)
location_nonkeys = set(locations.columns) - set(KEYS)

common_transaction_card = sorted(
    transaction_nonkeys & card_nonkeys
)

common_all_three = sorted(
    (set(transactions.columns) &
     set(card_status.columns) &
     set(locations.columns)) - set(KEYS)
)

print("\nDATASET SUMMARY")
print(summary_df.to_string(index=False))

print("\nMONTHLY KEY VALIDATION")
print(monthly_df.to_string(index=False))

print("\nMONTH COVERAGE")
print(coverage_df[["Category", "Count"]].to_string(index=False))

print("\nTRANSACTION VS CARD STATUS MONTHLY MATCH")
print(monthly_match_summary.to_string(index=False))

print("\nSHOP LOCATION MATCH")
print(location_match_summary.to_string(index=False))

print("\nCOMMON NON-KEY COLUMNS: TRANSACTIONS AND CARD STATUS")
print(common_transaction_card)

print("\nCOMMON NON-KEY COLUMNS ACROSS ALL THREE")
print(common_all_three)

# Save reports
summary_df.to_csv(
    OUTPUT_DIR / "triple_join_dataset_summary.csv",
    index=False
)

monthly_df.to_csv(
    OUTPUT_DIR / "triple_join_monthly_key_validation.csv",
    index=False
)

coverage_df.to_csv(
    OUTPUT_DIR / "triple_join_month_coverage.csv",
    index=False
)

monthly_match_summary.to_csv(
    OUTPUT_DIR / "triple_join_monthly_match_report.csv",
    index=False
)

location_match_summary.to_csv(
    OUTPUT_DIR / "triple_join_location_match_report.csv",
    index=False
)

print("\nAll audit reports saved in outputs folder.")
print("\nSTEP 18 COMPLETED SUCCESSFULLY")