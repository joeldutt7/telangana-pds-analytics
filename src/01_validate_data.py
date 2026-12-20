import os
import glob
import re
from collections import Counter

BASE_PATH = "data/raw"

folders = {
    "Transactions": "transactions data",
    "Card Status": "card status data",
    "Shop Locations": "shop status details"
}

print("=" * 60)
print("TELANGANA PDS ANALYTICS - DATA VALIDATION")
print("=" * 60)

for dataset, folder in folders.items():

    folder_path = os.path.join(BASE_PATH, folder)
    files = glob.glob(os.path.join(folder_path, "*.csv"))

    print(f"\n{dataset}")
    print("-" * 60)
    print("Total CSV files:", len(files))

    if dataset == "Shop Locations":
        for file in files:
            print("File:", os.path.basename(file))
        continue

    month_year = []

    for file in files:
        filename = os.path.basename(file)

        match = re.search(r"_(\d{1,2})_(20\d{2})\.csv$", filename)

        if match:
            month = int(match.group(1))
            year = int(match.group(2))
            month_year.append((year, month))

    counts = Counter(year for year, month in month_year)

    print("\nYear-wise file count:")

    for year in sorted(counts):
        print(year, ":", counts[year], "files")

    print("\nMissing months:")

    for year in [2023, 2024, 2025]:
        available = {
            month for y, month in month_year if y == year
        }

        missing = sorted(set(range(1, 13)) - available)

        print(year, ":", missing if missing else "None")

print("\n" + "=" * 60)
print("VALIDATION COMPLETED")
print("=" * 60)