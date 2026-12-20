from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("TELANGANA PDS ANALYTICS")
print("STEP 09 - DATA TYPE ANALYSIS")
print("=" * 60)

all_results = []

for folder in sorted(DATA_DIR.iterdir()):

    if not folder.is_dir():
        continue

    files = sorted(folder.glob("*.csv"))

    if not files:
        continue

    # Use the first file for initial data type inspection
    df = pd.read_csv(files[0], low_memory=False)

    print(f"\nDATASET: {folder.name}")
    print("-" * 60)

    for column in df.columns:

        dtype = str(df[column].dtype)

        print(f"{column}: {dtype}")

        all_results.append({
            "Dataset": folder.name,
            "Column": column,
            "Data_Type": dtype,
            "Unique_Values": df[column].nunique(),
            "Missing_Values": df[column].isna().sum()
        })

report = pd.DataFrame(all_results)

report.to_csv(
    OUTPUT_DIR / "data_type_report.csv",
    index=False
)

print("\n" + "=" * 60)
print("DATA TYPE ANALYSIS COMPLETED")
print("Report saved: outputs/data_type_report.csv")
print("=" * 60)