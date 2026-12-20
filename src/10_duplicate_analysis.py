from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

results = []

print("=" * 60)
print("TELANGANA PDS ANALYTICS")
print("STEP 11 - DUPLICATE RECORD ANALYSIS")
print("=" * 60)

for folder in sorted(DATA_DIR.iterdir()):

    if not folder.is_dir():
        continue

    for file in sorted(folder.glob("*.csv")):

        df = pd.read_csv(file, low_memory=False)

        duplicate_count = int(
            df.duplicated().sum()
        )

        results.append({
            "Dataset": folder.name,
            "File": file.name,
            "Total_Rows": len(df),
            "Duplicate_Rows": duplicate_count,
            "Unique_Rows": len(df) - duplicate_count
        })

        print(
            f"{file.name} | "
            f"Rows: {len(df)} | "
            f"Duplicates: {duplicate_count}"
        )

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "duplicate_analysis_report.csv",
    index=False
)

print("\nDUPLICATE ANALYSIS COMPLETED")
print("Report saved: outputs/duplicate_analysis_report.csv")
print("=" * 60)