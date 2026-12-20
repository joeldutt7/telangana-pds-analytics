import pandas as pd
from pathlib import Path

print("\nSTEP 15 - ZERO-VARIATION AND COLUMN COVERAGE VALIDATION")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

# Columns to validate in each dataset
targets = {
    "card status data": ["gasCylinders", "units"],
    "transactions data": ["rgdal", "sugar", "totalAmount"]
}

results = []

for folder_name, columns in targets.items():

    folder = RAW_DIR / folder_name

    if not folder.exists():
        print("Folder not found:", folder)
        continue

    csv_files = sorted(folder.glob("*.csv"))

    print(f"\nChecking {folder_name}: {len(csv_files)} files")

    for file_path in csv_files:

        df = pd.read_csv(file_path, low_memory=False)

        for column in columns:

            if column not in df.columns:
                results.append({
                    "Dataset": folder_name,
                    "File": file_path.name,
                    "Column": column,
                    "Column_Present": "No",
                    "Total_Rows": len(df),
                    "Non_Null_Values": 0,
                    "Zero_Count": 0,
                    "Positive_Count": 0,
                    "Unique_Numeric_Values": 0,
                    "Status": "COLUMN MISSING"
                })
                continue

            values = pd.to_numeric(
                df[column], errors="coerce"
            )

            non_null = values.dropna()
            zero_count = (non_null == 0).sum()
            positive_count = (non_null > 0).sum()
            unique_count = non_null.nunique()

            if len(non_null) == 0:
                status = "NO NUMERIC VALUES"
            elif unique_count == 1 and zero_count == len(non_null):
                status = "ALL ZERO"
            elif unique_count == 1:
                status = "CONSTANT VALUE"
            else:
                status = "HAS VARIATION"

            results.append({
                "Dataset": folder_name,
                "File": file_path.name,
                "Column": column,
                "Column_Present": "Yes",
                "Total_Rows": len(df),
                "Non_Null_Values": len(non_null),
                "Zero_Count": zero_count,
                "Positive_Count": positive_count,
                "Unique_Numeric_Values": unique_count,
                "Status": status
            })

report = pd.DataFrame(results)

output_file = OUTPUT_DIR / "zero_variation_validation_report.csv"
report.to_csv(output_file, index=False)

print("\nVALIDATION SUMMARY")
print("Total checks:", len(report))

print("\nStatus counts:")
print(report["Status"].value_counts(dropna=False))

print("\nColumn-wise summary:")
print(
    report.groupby(["Dataset", "Column", "Status"])
    .size()
    .to_string()
)

print("\nReport saved:", output_file)
print("\nStep 15 completed successfully.")