import pandas as pd
from pathlib import Path

print("\nSTEP 26 - SHOP LOCATION COMPLETENESS CLASSIFICATION")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

df = pd.read_csv(
    PROCESSED_DIR / "shop_locations_master.csv",
    low_memory=False
)

has_lat = df["latitude"].notna()
has_lon = df["longitude"].notna()
has_address = (
    df["address"].notna() &
    df["address"].astype(str).str.strip().ne("")
)

conditions = [
    has_lat & has_lon & has_address,
    has_lat & has_lon & ~has_address,
    ~has_lat & ~has_lon & has_address,
    ~has_lat & ~has_lon & ~has_address
]

labels = [
    "Complete location",
    "Coordinates available, address missing",
    "Address available, coordinates missing",
    "Coordinates and address missing"
]

df["Location_Completeness"] = "Other / Review"

for condition, label in zip(conditions, labels):
    df.loc[condition, "Location_Completeness"] = label

summary = (
    df["Location_Completeness"]
    .value_counts()
    .rename_axis("Location_Status")
    .reset_index(name="Shop_Count")
)

summary["Percentage"] = (
    summary["Shop_Count"] / len(df) * 100
).round(2)

print("\nLOCATION COMPLETENESS SUMMARY")
print(summary.to_string(index=False))

summary.to_csv(
    OUTPUT_DIR / "shop_location_completeness_summary.csv",
    index=False
)

df.to_csv(
    OUTPUT_DIR / "shop_location_completeness_details.csv",
    index=False
)

print("\nReports saved successfully.")
print("STEP 26 COMPLETED")