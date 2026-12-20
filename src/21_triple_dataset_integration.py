import pandas as pd
from pathlib import Path

print("\nSTEP 22 - TRIPLE DATASET INTEGRATION")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load master datasets
transactions = pd.read_csv(
    PROCESSED_DIR / "transactions_master.csv",
    dtype={"distCode": str, "shopNo": str},
    low_memory=False
)

card_status = pd.read_csv(
    PROCESSED_DIR / "card_status_master.csv",
    dtype={"distCode": str, "shopNo": str},
    low_memory=False
)

locations = pd.read_csv(
    PROCESSED_DIR / "shop_locations_master.csv",
    dtype={"distCode": str, "shopNo": str},
    low_memory=False
)

SHOP_KEYS = ["distCode", "shopNo"]
MONTHLY_KEYS = SHOP_KEYS + ["month", "year"]

# Clean join keys
for df in [transactions, card_status, locations]:
    for col in SHOP_KEYS:
        df[col] = df[col].str.strip()

for df in [transactions, card_status]:
    for col in ["month", "year"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

print("\nSOURCE DATASET ROW COUNTS")
print("Transactions:", len(transactions))
print("Card Status:", len(card_status))
print("Shop Locations:", len(locations))

# Validate uniqueness before joining
if transactions.duplicated(MONTHLY_KEYS).any():
    raise ValueError("Duplicate transaction monthly keys found.")

if card_status.duplicated(MONTHLY_KEYS).any():
    raise ValueError("Duplicate card status monthly keys found.")

if locations.duplicated(SHOP_KEYS).any():
    raise ValueError("Duplicate shop location keys found.")

# STEP 1: Full outer join of monthly datasets
print("\nSTEP 1 - MERGING TRANSACTIONS AND CARD STATUS")

monthly_master = transactions.merge(
    card_status,
    on=MONTHLY_KEYS,
    how="outer",
    suffixes=("_trans", "_card"),
    indicator="monthly_match_status",
    validate="one_to_one"
)

print("Rows after monthly merge:", len(monthly_master))

# Reconcile shared columns after the Step 21 audit
shared_columns = ["distName", "officeCode", "officeName"]

for column in shared_columns:
    trans_col = column + "_trans"
    card_col = column + "_card"

    if trans_col in monthly_master.columns and card_col in monthly_master.columns:
        monthly_master[column] = (
            monthly_master[trans_col]
            .combine_first(monthly_master[card_col])
        )

        monthly_master.drop(
            columns=[trans_col, card_col],
            inplace=True
        )

# Preserve source file information
monthly_master.rename(
    columns={
        "source_file_trans": "transaction_source_file",
        "source_file_card": "card_status_source_file"
    },
    inplace=True
)

# STEP 2: Attach shop location details
print("\nSTEP 2 - MERGING SHOP LOCATIONS")

unified = monthly_master.merge(
    locations,
    on=SHOP_KEYS,
    how="left",
    suffixes=("", "_location"),
    indicator="location_match_status",
    validate="many_to_one"
)

print("Rows after location merge:", len(unified))

# Preserve location source file
if "source_file" in unified.columns:
    unified.rename(
        columns={"source_file": "location_source_file"},
        inplace=True
    )

# STEP 3: Validate final dataset
print("\nFINAL DATASET VALIDATION")

print("Total rows:", len(unified))
print("Total columns:", len(unified.columns))

print("\nMonthly match status:")
print(
    unified["monthly_match_status"]
    .value_counts(dropna=False)
)

print("\nLocation match status:")
print(
    unified["location_match_status"]
    .value_counts(dropna=False)
)

print(
    "\nDuplicate monthly keys:",
    unified.duplicated(MONTHLY_KEYS).sum()
)

print(
    "Missing shop location records:",
    (unified["location_match_status"] == "left_only").sum()
)

# Save unified dataset
output_file = PROCESSED_DIR / "unified_pds_master.csv"

unified.to_csv(output_file, index=False)

# Save integration summary
summary = pd.DataFrame([
    {
        "Metric": "Transactions source rows",
        "Value": len(transactions)
    },
    {
        "Metric": "Card Status source rows",
        "Value": len(card_status)
    },
    {
        "Metric": "Shop Locations source rows",
        "Value": len(locations)
    },
    {
        "Metric": "Unified dataset rows",
        "Value": len(unified)
    },
    {
        "Metric": "Unified dataset columns",
        "Value": len(unified.columns)
    },
    {
        "Metric": "Duplicate monthly keys",
        "Value": int(unified.duplicated(MONTHLY_KEYS).sum())
    },
    {
        "Metric": "Missing location records",
        "Value": int(
            (unified["location_match_status"] == "left_only").sum()
        )
    }
])

summary.to_csv(
    OUTPUT_DIR / "triple_dataset_integration_summary.csv",
    index=False
)

print("\nUnified dataset saved:")
print(output_file)

print("\nIntegration summary saved:")
print("outputs/triple_dataset_integration_summary.csv")

print("\nSTEP 22 COMPLETED SUCCESSFULLY")