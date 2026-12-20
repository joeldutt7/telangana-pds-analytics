import pandas as pd
import os
import glob

BASE_PATH = "data/raw"

datasets = {
    "Transactions": "transactions data",
    "Card Status": "card status data",
    "Shop Locations": "shop status details"
}

for dataset_name, folder in datasets.items():

    folder_path = os.path.join(BASE_PATH, folder)
    files = sorted(glob.glob(os.path.join(folder_path, "*.csv")))

    print("\n" + "=" * 65)
    print(dataset_name.upper())
    print("=" * 65)

    if not files:
        print("No CSV files found!")
        continue

    # Inspect the first available CSV file
    file_path = files[0]

    df = pd.read_csv(file_path)

    print("File:", os.path.basename(file_path))
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nFirst 5 Records:")
    print(df.head())

print("\nDATASET INSPECTION COMPLETED")