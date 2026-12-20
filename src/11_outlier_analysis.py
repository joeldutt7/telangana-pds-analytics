from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

# Columns that are identifiers or time fields,
# not suitable for ordinary outlier detection.
exclude_columns = [
    "distCode",
    "officeCode",
    "shopNo",
    "month",
    "year",
    "cardTypeId"
]

results = []

print("=" * 65)
print("TELANGANA PDS ANALYTICS")
print("STEP 12 - OUTLIER ANALYSIS")
print("=" * 65)

for folder in sorted(DATA_DIR.iterdir()):

    if not folder.is_dir():
        continue

    for file in sorted(folder.glob("*.csv")):

        df = pd.read_csv(file, low_memory=False)

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:

            if column in exclude_columns:
                continue

            series = df[column].dropna()

            if len(series) < 4:
                continue

            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)

            IQR = Q3 - Q1

            lower_limit = Q1 - 1.5 * IQR
            upper_limit = Q3 + 1.5 * IQR

            outliers = series[
                (series < lower_limit) |
                (series > upper_limit)
            ]

            results.append({
                "Dataset": folder.name,
                "File": file.name,
                "Column": column,
                "Total_Values": len(series),
                "Outlier_Count": len(outliers),
                "Lower_Limit": lower_limit,
                "Upper_Limit": upper_limit
            })

            if len(outliers) > 0:
                print(
                    f"{file.name} | {column} | "
                    f"Outliers: {len(outliers)}"
                )

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "outlier_analysis_report.csv",
    index=False
)

print("\nOUTLIER ANALYSIS COMPLETED")
print("Report saved: outputs/outlier_analysis_report.csv")
print("Columns analysed:", len(report))
print("Total outliers:", report["Outlier_Count"].sum())
print("=" * 65)