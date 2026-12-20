import pandas as pd
from pathlib import Path

print("\nSTEP 23 - UNIFIED DATASET QUALITY VALIDATION")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

file_path = PROCESSED_DIR / "unified_pds_master.csv"

df = pd.read_csv(
    file_path,
    low_memory=False
)

SHOP_KEYS = ["distCode", "shopNo"]
MONTHLY_KEYS = SHOP_KEYS + ["month", "year"]

print("\n1. DATASET DIMENSIONS")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# 2. Missing values
missing_report = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": df.isna().sum().values,
    "Missing_Percentage": (
        df.isna().mean().values * 100
    ).round(2),
    "Data_Type": df.dtypes.astype(str).values
})

missing_report = missing_report.sort_values(
    "Missing_Percentage",
    ascending=False
)

missing_report.to_csv(
    OUTPUT_DIR / "unified_missing_value_report.csv",
    index=False
)

print("\n2. TOP 20 COLUMNS WITH MISSING VALUES")
print(missing_report.head(20).to_string(index=False))

# 3. Duplicate validation
duplicate_count = int(
    df.duplicated(subset=MONTHLY_KEYS).sum()
)

print("\n3. DUPLICATE MONTHLY KEYS")
print("Duplicate rows:", duplicate_count)

# 4. Join status validation
print("\n4. MONTHLY MATCH STATUS")
print(
    df["monthly_match_status"].value_counts(dropna=False)
)

print("\n5. LOCATION MATCH STATUS")
print(
    df["location_match_status"].value_counts(dropna=False)
)

# 5. Month and year validation
month_values = pd.to_numeric(df["month"], errors="coerce")
year_values = pd.to_numeric(df["year"], errors="coerce")

invalid_months = int(
    (~month_values.between(1, 12)).sum()
)

missing_month_year = int(
    (month_values.isna() | year_values.isna()).sum()
)

print("\n6. DATE FIELD VALIDATION")
print("Invalid month values:", invalid_months)
print("Missing month/year values:", missing_month_year)
print("Available years:", sorted(year_values.dropna().unique()))

# 6. Join key missing values
missing_join_keys = int(
    df[SHOP_KEYS].isna().any(axis=1).sum()
)

print("\n7. JOIN KEY VALIDATION")
print("Rows with missing shop keys:", missing_join_keys)

# 7. Save validation summary
summary = pd.DataFrame([
    {"Metric": "Total Rows", "Value": len(df)},
    {"Metric": "Total Columns", "Value": len(df.columns)},
    {"Metric": "Duplicate Monthly Keys", "Value": duplicate_count},
    {"Metric": "Missing Shop Key Rows", "Value": missing_join_keys},
    {"Metric": "Invalid Month Values", "Value": invalid_months},
    {"Metric": "Missing Month/Year Rows", "Value": missing_month_year},
    {
        "Metric": "Records Without Location",
        "Value": int((df["location_match_status"] == "left_only").sum())
    }
])

summary.to_csv(
    OUTPUT_DIR / "unified_dataset_validation_summary.csv",
    index=False
)

print("\nReports saved:")
print("outputs/unified_missing_value_report.csv")
print("outputs/unified_dataset_validation_summary.csv")

print("\nSTEP 23 COMPLETED SUCCESSFULLY")