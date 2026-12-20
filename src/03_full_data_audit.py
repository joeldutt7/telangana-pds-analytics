import os
import glob
import pandas as pd

BASE_PATH = "data/raw"

datasets = {
    "Transactions": {
        "folder": "transactions data",
        "keys": ["distCode", "shopNo", "month", "year"]
    },
    "Card Status": {
        "folder": "card status data",
        "keys": ["distCode", "shopNo", "month", "year"]
    },
    "Shop Locations": {
        "folder": "shop status details",
        "keys": ["distCode", "shopNo"]
    }
}

audit_results = []

for name, details in datasets.items():

    folder_path = os.path.join(BASE_PATH, details["folder"])
    files = sorted(glob.glob(os.path.join(folder_path, "*.csv")))

    print("\n" + "=" * 65)
    print(name.upper(), "- FULL DATA AUDIT")
    print("=" * 65)

    reference_columns = None

    for file in files:

        df = pd.read_csv(file)

        columns = list(df.columns)

        if reference_columns is None:
            reference_columns = columns

        schema_match = columns == reference_columns

        keys = details["keys"]

        duplicate_keys = (
            int(df.duplicated(subset=keys).sum())
            if all(k in df.columns for k in keys)
            else None
        )

        result = {
            "Dataset": name,
            "File": os.path.basename(file),
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing_Cells": int(df.isnull().sum().sum()),
            "Duplicate_Rows": int(df.duplicated().sum()),
            "Duplicate_Keys": duplicate_keys,
            "Schema_Match": schema_match
        }

        audit_results.append(result)

        print(
            os.path.basename(file),
            "| Rows:", len(df),
            "| Missing:", result["Missing_Cells"],
            "| Duplicate keys:", duplicate_keys,
            "| Schema:", schema_match
        )

summary = pd.DataFrame(audit_results)

os.makedirs("outputs", exist_ok=True)

summary.to_csv(
    "outputs/data_audit_summary.csv",
    index=False
)

print("\n" + "=" * 65)
print("FINAL AUDIT SUMMARY")
print("=" * 65)

print(
    summary.groupby("Dataset")[
        ["Rows", "Missing_Cells", "Duplicate_Rows", "Duplicate_Keys"]
    ].sum()
)

print("\nSchema consistency:")
print(summary.groupby("Dataset")["Schema_Match"].all())

print("\nAudit report saved to outputs/data_audit_summary.csv")
print("FULL DATA AUDIT COMPLETED")