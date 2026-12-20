from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("TELANGANA PDS ANALYTICS")
print("STEP 08 - SCHEMA CONSISTENCY CHECK")
print("=" * 60)

results = []

for folder in sorted(DATA_DIR.iterdir()):

    if not folder.is_dir():
        continue

    files = sorted(folder.glob("*.csv"))

    if not files:
        continue

    reference_columns = list(
        pd.read_csv(files[0], nrows=0).columns
    )

    consistent = True

    for file in files[1:]:

        columns = list(
            pd.read_csv(file, nrows=0).columns
        )

        if columns != reference_columns:
            consistent = False
            print("\nSCHEMA MISMATCH:", file.name)

            print("Expected:", reference_columns)
            print("Found:", columns)

    results.append({
        "Dataset": folder.name,
        "Files": len(files),
        "Columns": len(reference_columns),
        "Schema_Consistent": consistent
    })

    print(
        f"{folder.name} | "
        f"Files: {len(files)} | "
        f"Columns: {len(reference_columns)} | "
        f"Consistent: {consistent}"
    )

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "schema_consistency_report.csv",
    index=False
)

print("\nSCHEMA CHECK COMPLETED")
print(report)
print("Report saved successfully.")