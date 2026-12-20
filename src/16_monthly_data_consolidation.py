import pandas as pd
from pathlib import Path
import re

print("\nSTEP 17 - MONTHLY DATA CONSOLIDATION")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATASETS = {
    "transactions": {
        "folder": "transactions data",
        "expected_files": 29,
        "output": "transactions_master.csv"
    },
    "card_status": {
        "folder": "card status data",
        "expected_files": 30,
        "output": "card_status_master.csv"
    },
    "shop_locations": {
        "folder": "shop status details",
        "expected_files": 1,
        "output": "shop_locations_master.csv"
    }
}

JOIN_KEYS = ["distCode", "shopNo"]
MONTHLY_KEYS = ["distCode", "shopNo", "month", "year"]

consolidation_summary = []
monthly_coverage = []


def consolidate_dataset(dataset_name, config):

    folder = RAW_DIR / config["folder"]
    files = sorted(folder.glob("*.csv"))

    print(f"\nProcessing {dataset_name}: {len(files)} files")

    if len(files) != config["expected_files"]:
        raise ValueError(
            f"Expected {config['expected_files']} files, "
            f"but found {len(files)} in {folder}"
        )

    dataframes = []
    reference_columns = None

    for file_path in files:

        df = pd.read_csv(file_path, low_memory=False)

        # Verify consistent column structure
        if reference_columns is None:
            reference_columns = df.columns.tolist()
        elif df.columns.tolist() != reference_columns:
            raise ValueError(
                f"Schema mismatch found in {file_path.name}"
            )

        # Preserve source file for traceability
        df["source_file"] = file_path.name

        # Validate month/year against filename
        if dataset_name != "shop_locations":

            match = re.search(
                r"_(\d{1,2})_(\d{4})\.csv$",
                file_path.name
            )

            if not match:
                raise ValueError(
                    f"Cannot extract month/year: {file_path.name}"
                )

            file_month = int(match.group(1))
            file_year = int(match.group(2))

            if not {"month", "year"}.issubset(df.columns):
                raise ValueError(
                    f"Month/year columns missing: {file_path.name}"
                )

            if not (
                (pd.to_numeric(df["month"], errors="coerce") == file_month).all()
                and
                (pd.to_numeric(df["year"], errors="coerce") == file_year).all()
            ):
                raise ValueError(
                    f"Month/year mismatch in {file_path.name}"
                )

            monthly_coverage.append({
                "Dataset": dataset_name,
                "File": file_path.name,
                "Month": file_month,
                "Year": file_year,
                "Rows": len(df)
            })

        dataframes.append(df)

        print(f"  Loaded {file_path.name}: {len(df)} rows")

    master = pd.concat(dataframes, ignore_index=True)

    # Check required join keys
    missing_keys = [
        key for key in JOIN_KEYS if key not in master.columns
    ]

    if missing_keys:
        raise ValueError(
            f"Join keys missing in {dataset_name}: {missing_keys}"
        )

    # Count missing join-key rows
    missing_key_rows = master[JOIN_KEYS].isna().any(axis=1).sum()

    # Check duplicate records at the correct level
    if dataset_name == "shop_locations":
        duplicate_mask = master.duplicated(
            subset=JOIN_KEYS, keep=False
        )
    else:
        duplicate_mask = master.duplicated(
            subset=MONTHLY_KEYS, keep=False
        )

    duplicate_rows = int(duplicate_mask.sum())

    output_path = PROCESSED_DIR / config["output"]
    master.to_csv(output_path, index=False)

    consolidation_summary.append({
        "Dataset": dataset_name,
        "Source_Files": len(files),
        "Total_Rows": len(master),
        "Total_Columns": len(master.columns),
        "Missing_Join_Key_Rows": int(missing_key_rows),
        "Duplicate_Key_Rows": duplicate_rows,
        "Output_File": config["output"]
    })

    print(f"  Consolidated rows: {len(master)}")
    print(f"  Columns: {len(master.columns)}")
    print(f"  Missing join-key rows: {missing_key_rows}")
    print(f"  Duplicate key rows: {duplicate_rows}")
    print(f"  Saved: {output_path}")

    return master


# Consolidate the three datasets
transactions = consolidate_dataset(
    "transactions", DATASETS["transactions"]
)

card_status = consolidate_dataset(
    "card_status", DATASETS["card_status"]
)

shop_locations = consolidate_dataset(
    "shop_locations", DATASETS["shop_locations"]
)

# Save consolidation summary
summary_df = pd.DataFrame(consolidation_summary)

summary_df.to_csv(
    OUTPUT_DIR / "data_consolidation_summary.csv",
    index=False
)

# Save monthly coverage report
coverage_df = pd.DataFrame(monthly_coverage)

coverage_df.to_csv(
    OUTPUT_DIR / "monthly_data_coverage.csv",
    index=False
)

print("\nCONSOLIDATION SUMMARY")
print(summary_df.to_string(index=False))

print("\nMONTHLY COVERAGE")
print(
    coverage_df.groupby(["Dataset", "Year"])
    .agg(
        Months_Available=("Month", "nunique"),
        Files=("File", "count"),
        Total_Rows=("Rows", "sum")
    )
    .to_string()
)

print("\nReports saved:")
print("outputs/data_consolidation_summary.csv")
print("outputs/monthly_data_coverage.csv")

print("\nSTEP 17 COMPLETED SUCCESSFULLY")