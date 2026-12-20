import pandas as pd
from pathlib import Path

print("\nSTEP 25 - SHOP LOCATION QUALITY INVESTIGATION")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

shops = pd.read_csv(
    PROCESSED_DIR / "shop_locations_master.csv",
    low_memory=False
)

print("\n1. SHOP LOCATION DATASET")
print("Total rows:", len(shops))
print("Total columns:", len(shops.columns))

# Check required columns
required = ["distCode", "shopNo", "latitude", "longitude", "address"]

missing_columns = [
    col for col in required if col not in shops.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# 2. Missing-value summary
print("\n2. MISSING VALUE SUMMARY")

for col in ["latitude", "longitude", "address"]:
    print(
        col,
        "missing:",
        shops[col].isna().sum(),
        "percentage:",
        round(shops[col].isna().mean() * 100, 2)
    )

# 3. Unique shop counts
print("\n3. UNIQUE SHOP COUNTS")

print(
    "Unique shops:",
    shops[["distCode", "shopNo"]].drop_duplicates().shape[0]
)

# 4. Coordinate completeness
no_coordinates = shops[
    shops["latitude"].isna() &
    shops["longitude"].isna()
]

one_coordinate_missing = shops[
    shops["latitude"].isna() ^
    shops["longitude"].isna()
]

complete_coordinates = shops[
    shops["latitude"].notna() &
    shops["longitude"].notna()
]

print("\n4. COORDINATE COMPLETENESS")
print("Both coordinates missing:", len(no_coordinates))
print("Only one coordinate missing:", len(one_coordinate_missing))
print("Both coordinates available:", len(complete_coordinates))

# 5. Geographic range validation
shops["latitude_num"] = pd.to_numeric(
    shops["latitude"], errors="coerce"
)

shops["longitude_num"] = pd.to_numeric(
    shops["longitude"], errors="coerce"
)

invalid_coordinates = shops[
    shops["latitude_num"].notna() &
    shops["longitude_num"].notna() &
    (
        ~shops["latitude_num"].between(-90, 90) |
        ~shops["longitude_num"].between(-180, 180)
    )
]

print("\n5. INVALID GEOGRAPHIC COORDINATES")
print("Invalid coordinate pairs:", len(invalid_coordinates))

# 6. Save detailed reports
no_coordinates.to_csv(
    OUTPUT_DIR / "shops_without_coordinates.csv",
    index=False
)

one_coordinate_missing.to_csv(
    OUTPUT_DIR / "shops_with_partial_coordinates.csv",
    index=False
)

invalid_coordinates.to_csv(
    OUTPUT_DIR / "shops_with_invalid_coordinates.csv",
    index=False
)

print("\nReports saved successfully.")
print("STEP 25 COMPLETED")