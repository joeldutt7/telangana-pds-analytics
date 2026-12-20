from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

results = []

print("=" * 60)
print("TELANGANA PDS ANALYTICS")
print("STEP 10 - DATA QUALITY VALIDATION")
print("=" * 60)

for folder in sorted(DATA_DIR.iterdir()):

    if not folder.is_dir():
        continue

    files = sorted(folder.glob("*.csv"))

    for file in files:

        df = pd.read_csv(file, low_memory=False)

        # Check negative numeric values
        numeric_columns = df.select_dtypes(
            include="number"
        ).columns

        negative_values = int(
            (df[numeric_columns] < 0).sum().sum()
        )

        # Check invalid dates
        invalid_dates = 0

        if "dateTime" in df.columns:
            parsed_dates = pd.to_datetime(
                df["dateTime"], errors="coerce"
            )
            invalid_dates = int(
                (parsed_dates.isna() & df["dateTime"].notna()).sum()
            )

        results.append({
            "Dataset": folder.name,
            "File": file.name,
            "Rows": len(df),
            "Negative_Values": negative_values,
            "Invalid_Dates": invalid_dates
        })

        print(
            f"{file.name} | "
            f"Negative: {negative_values} | "
            f"Invalid Dates: {invalid_dates}"
        )

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "data_quality_validation.csv",
    index=False
)

print("\nDATA QUALITY VALIDATION COMPLETED")
print("Report saved: outputs/data_quality_validation.csv")
print("=" * 60)