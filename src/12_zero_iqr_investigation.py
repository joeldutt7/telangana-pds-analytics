import pandas as pd
from pathlib import Path

print("\nSTEP 13 - ZERO IQR INVESTIGATION")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTLIER_REPORT = OUTPUT_DIR / "outlier_analysis_report.csv"

outlier_df = pd.read_csv(OUTLIER_REPORT)

# Select columns where both IQR limits are zero
zero_iqr = outlier_df[
    (outlier_df["Lower_Limit"] == 0) &
    (outlier_df["Upper_Limit"] == 0)
]

results = []

for _, row in zero_iqr.iterrows():

    file_path = (
        RAW_DIR / row["Dataset"] / row["File"]
    )

    if not file_path.exists():
        print("File not found:", file_path)
        continue

    df = pd.read_csv(file_path)

    column = row["Column"]

    if column not in df.columns:
        continue

    values = pd.to_numeric(
        df[column], errors="coerce"
    ).dropna()

    positive = values[values > 0]
    zero_count = (values == 0).sum()

    if len(positive) > 0:
        q1 = positive.quantile(0.25)
        q3 = positive.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        positive_outliers = (
            (positive < lower) | (positive > upper)
        ).sum()

        min_positive = positive.min()
        median_positive = positive.median()
        max_positive = positive.max()
    else:
        q1 = q3 = iqr = 0
        positive_outliers = 0
        min_positive = median_positive = max_positive = 0

    results.append({
        "Dataset": row["Dataset"],
        "File": row["File"],
        "Column": column,
        "Total_Values": len(values),
        "Zero_Count": zero_count,
        "Positive_Count": len(positive),
        "Zero_Percentage": round(
            zero_count / len(values) * 100, 2
        ) if len(values) else 0,
        "Positive_Q1": q1,
        "Positive_Q3": q3,
        "Positive_IQR": iqr,
        "Positive_Outlier_Count": positive_outliers,
        "Min_Positive": min_positive,
        "Median_Positive": median_positive,
        "Max_Positive": max_positive
    })

report = pd.DataFrame(results)

output_file = OUTPUT_DIR / "zero_iqr_investigation_report.csv"
report.to_csv(output_file, index=False)

print("\nZero-IQR columns investigated:", len(report))
print("Report saved to:", output_file)
print("\nInvestigation completed successfully.")