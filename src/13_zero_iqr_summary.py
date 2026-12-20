import pandas as pd
from pathlib import Path

print("\nSTEP 14 - ZERO IQR SUMMARY ANALYSIS")

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "outputs" / "zero_iqr_investigation_report.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

df = pd.read_csv(INPUT_FILE)

# Classify each file-column check
df["Column_Status"] = df["Positive_Count"].apply(
    lambda x: "ALL ZERO" if x == 0 else "HAS POSITIVE VALUES"
)

# Summarise across files for each dataset and column
summary = df.groupby(
    ["Dataset", "Column"], as_index=False
).agg(
    Files_Checked=("File", "count"),
    All_Zero_Files=("Column_Status",
                    lambda x: (x == "ALL ZERO").sum()),
    Files_With_Positive_Values=("Column_Status",
                    lambda x: (x == "HAS POSITIVE VALUES").sum()),
    Total_Zero_Values=("Zero_Count", "sum"),
    Total_Positive_Values=("Positive_Count", "sum"),
    Total_Positive_Outlier_Flags=("Positive_Outlier_Count", "sum"),
    Maximum_Positive_Value=("Max_Positive", "max")
)

summary.to_csv(
    OUTPUT_DIR / "zero_iqr_summary_report.csv",
    index=False
)

print("\nSummary completed successfully.")
print("Columns summarised:", len(summary))
print("\nDataset-wise summary:")
print(summary.groupby("Dataset").agg(
    Columns=("Column", "count"),
    All_Zero_Files=("All_Zero_Files", "sum"),
    Positive_Values=("Total_Positive_Values", "sum"),
    Outlier_Flags=("Total_Positive_Outlier_Flags", "sum")
))

print("\nReport saved: outputs/zero_iqr_summary_report.csv")