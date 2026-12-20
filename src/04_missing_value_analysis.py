import os
import glob
import pandas as pd

BASE_PATH = "data/raw"

datasets = {
    "Transactions": "transactions data",
    "Card Status": "card status data",
    "Shop Locations": "shop status details"
}

os.makedirs("outputs", exist_ok=True)

for name, folder in datasets.items():

    print("\n" + "=" * 65)
    print(name.upper(), "- MISSING VALUE ANALYSIS")
    print("=" * 65)

    files = sorted(
        glob.glob(os.path.join(BASE_PATH, folder, "*.csv"))
    )

    missing_counts = pd.Series(dtype="int64")
    total_rows = 0

    for file in files:

        df = pd.read_csv(file)

        total_rows += len(df)

        current_missing = df.isnull().sum()

        if missing_counts.empty:
            missing_counts = current_missing
        else:
            missing_counts = missing_counts.add(
                current_missing, fill_value=0
            )

    report = pd.DataFrame({
        "Column": missing_counts.index,
        "Missing_Count": missing_counts.values.astype(int)
    })

    report["Missing_Percentage"] = (
        report["Missing_Count"] / total_rows * 100
    ).round(2)

    report = report.sort_values(
        "Missing_Count", ascending=False
    )

    print("Total rows:", total_rows)
    print("\nMissing values by column:")
    print(report.to_string(index=False))

    print("\nCompletely empty columns:")
    print(
        report.loc[
            report["Missing_Count"] == total_rows,
            "Column"
        ].tolist()
    )

    output_name = name.lower().replace(" ", "_")

    report.to_csv(
        f"outputs/{output_name}_missing_report.csv",
        index=False
    )

print("\nMISSING VALUE ANALYSIS COMPLETED")