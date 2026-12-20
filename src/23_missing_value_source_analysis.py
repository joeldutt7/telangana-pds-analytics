import pandas as pd
from pathlib import Path

print("\nSTEP 24 - MISSING VALUE SOURCE ANALYSIS")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

df = pd.read_csv(
    PROCESSED_DIR / "unified_pds_master.csv",
    low_memory=False
)

# Columns to investigate
columns_to_check = [
    "mroAsoApprDate",
    "cardPoolType",
    "cardTypeId",
    "wheat",
    "noOfRcs",
    "noOfTrans",
    "otherShopTransCnt",
    "totalAmount",
    "sugar",
    "rgdal",
    "kerosene",
    "riceAfsc",
    "riceFsc",
    "riceAap",
    "latitude",
    "longitude",
    "address",
    "officeCode_location"
]

status_columns = [
    "monthly_match_status",
    "location_match_status"
]

results = []

for column in columns_to_check:

    if column not in df.columns:
        print("Column not found:", column)
        continue

    # Overall missing values
    total_missing = int(df[column].isna().sum())

    results.append({
        "Column": column,
        "Grouping": "Overall",
        "Category": "All records",
        "Total_Rows": len(df),
        "Missing_Count": total_missing,
        "Missing_Percentage": round(
            total_missing / len(df) * 100, 2
        )
    })

    # Missing values by join status
    for status_col in status_columns:

        grouped = df.groupby(
            status_col,
            dropna=False
        )[column].agg(
            Total_Rows="size",
            Missing_Count=lambda x: x.isna().sum()
        ).reset_index()

        for _, row in grouped.iterrows():

            percentage = (
                row["Missing_Count"] / row["Total_Rows"] * 100
                if row["Total_Rows"] else 0
            )

            results.append({
                "Column": column,
                "Grouping": status_col,
                "Category": str(row[status_col]),
                "Total_Rows": int(row["Total_Rows"]),
                "Missing_Count": int(row["Missing_Count"]),
                "Missing_Percentage": round(percentage, 2)
            })

report = pd.DataFrame(results)

output_file = OUTPUT_DIR / "missing_value_source_analysis.csv"

report.to_csv(output_file, index=False)

# Print selected summaries
print("\nMONTHLY MATCH STATUS COUNTS")
print(df["monthly_match_status"].value_counts(dropna=False))

print("\nLOCATION MATCH STATUS COUNTS")
print(df["location_match_status"].value_counts(dropna=False))

print("\nMISSING VALUE ANALYSIS BY SOURCE")

for column in columns_to_check:
    if column not in df.columns:
        continue

    print(f"\nColumn: {column}")

    subset = report[
        (report["Column"] == column) &
        (report["Grouping"] != "Overall")
    ]

    print(subset[
        ["Grouping", "Category", "Total_Rows",
         "Missing_Count", "Missing_Percentage"]
    ].to_string(index=False))

print("\nReport saved:")
print("outputs/missing_value_source_analysis.csv")

print("\nSTEP 24 COMPLETED SUCCESSFULLY")