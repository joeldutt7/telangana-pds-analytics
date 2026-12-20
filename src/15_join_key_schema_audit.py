import pandas as pd
from pathlib import Path

print("\nSTEP 16 - SCHEMA AND JOIN-KEY AUDIT")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

KEYS = ["distCode", "shopNo"]

results = []
duplicate_details = []
reference_schemas = {}

for folder in sorted(RAW_DIR.iterdir()):

    if not folder.is_dir():
        continue

    csv_files = sorted(folder.glob("*.csv"))

    if not csv_files:
        continue

    dataset = folder.name
    print(f"\nChecking {dataset}: {len(csv_files)} files")

    for file_path in csv_files:

        try:
            # Read column names
            header = pd.read_csv(file_path, nrows=0)
            columns = header.columns.tolist()

            missing_columns = [
                col for col in KEYS if col not in columns
            ]

            if missing_columns:
                results.append({
                    "Dataset": dataset,
                    "File": file_path.name,
                    "Rows": None,
                    "Missing_Key_Rows": None,
                    "Duplicate_Key_Rows": None,
                    "Unique_Shops": None,
                    "Missing_Columns": ", ".join(missing_columns),
                    "Schema_Match": "No",
                    "Status": "JOIN KEY COLUMN MISSING"
                })
                continue

            # Compare schema with first file in this dataset
            if dataset not in reference_schemas:
                reference_schemas[dataset] = columns

            schema_match = (
                columns == reference_schemas[dataset]
            )

            # Read join keys as strings
            df = pd.read_csv(
                file_path,
                usecols=KEYS,
                dtype=str,
                low_memory=False
            )

            for col in KEYS:
                df[col] = df[col].str.strip()

            missing_mask = (
                df[KEYS].isna().any(axis=1) |
                (df[KEYS] == "").any(axis=1)
            )

            valid_df = df.loc[~missing_mask]

            duplicate_mask = valid_df.duplicated(
                subset=KEYS, keep=False
            )

            duplicates = valid_df.loc[duplicate_mask]

            # Save duplicate examples, if any
            if not duplicates.empty:
                sample = duplicates.copy()
                sample.insert(0, "File", file_path.name)
                sample.insert(0, "Dataset", dataset)
                duplicate_details.append(sample)

            missing_count = int(missing_mask.sum())
            duplicate_count = int(duplicate_mask.sum())

            if missing_count > 0 or duplicate_count > 0:
                status = "REVIEW REQUIRED"
            elif not schema_match:
                status = "SCHEMA MISMATCH"
            else:
                status = "PASS"

            results.append({
                "Dataset": dataset,
                "File": file_path.name,
                "Rows": len(df),
                "Missing_Key_Rows": missing_count,
                "Duplicate_Key_Rows": duplicate_count,
                "Unique_Shops": valid_df.drop_duplicates(
                    subset=KEYS
                ).shape[0],
                "Missing_Columns": "",
                "Schema_Match": "Yes" if schema_match else "No",
                "Status": status
            })

        except Exception as e:
            print("Error reading:", file_path.name, e)

            results.append({
                "Dataset": dataset,
                "File": file_path.name,
                "Rows": None,
                "Missing_Key_Rows": None,
                "Duplicate_Key_Rows": None,
                "Unique_Shops": None,
                "Missing_Columns": "",
                "Schema_Match": "Unknown",
                "Status": "ERROR"
            })

# Save main audit report
report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "join_key_schema_audit.csv",
    index=False
)

# Save duplicate details separately
if duplicate_details:
    duplicate_report = pd.concat(
        duplicate_details, ignore_index=True
    )
else:
    duplicate_report = pd.DataFrame(
        columns=["Dataset", "File", "distCode", "shopNo"]
    )

duplicate_report.to_csv(
    OUTPUT_DIR / "join_key_duplicate_details.csv",
    index=False
)

print("\nAUDIT SUMMARY")
print("Total files checked:", len(report))
print("\nStatus counts:")
print(report["Status"].value_counts(dropna=False))

print("\nDataset-wise results:")
print(
    report.groupby("Dataset").agg(
        Files_Checked=("File", "count"),
        Missing_Key_Rows=("Missing_Key_Rows", "sum"),
        Duplicate_Key_Rows=("Duplicate_Key_Rows", "sum"),
        Schema_Mismatches=(
            "Schema_Match",
            lambda x: (x == "No").sum()
        )
    )
)

print("\nReports saved:")
print("outputs/join_key_schema_audit.csv")
print("outputs/join_key_duplicate_details.csv")

print("\nStep 16 audit completed.")