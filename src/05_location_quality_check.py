import pandas as pd

file_path = (
    "data/raw/shop status details/"
    "shop-status-details_6_2025.csv"
)

df = pd.read_csv(file_path)

print("=" * 60)
print("SHOP LOCATION QUALITY CHECK")
print("=" * 60)

# Missing coordinate analysis
missing_lat = df["latitude"].isna()
missing_lon = df["longitude"].isna()
missing_address = df["address"].isna()

print("\nMissing latitude:", missing_lat.sum())
print("Missing longitude:", missing_lon.sum())
print("Missing address:", missing_address.sum())

print("\nCoordinate combinations:")

print(
    "Both missing:",
    (missing_lat & missing_lon).sum()
)

print(
    "Latitude only missing:",
    (missing_lat & ~missing_lon).sum()
)

print(
    "Longitude only missing:",
    (~missing_lat & missing_lon).sum()
)

print(
    "Address and coordinates all missing:",
    (missing_address & missing_lat & missing_lon).sum()
)

# Display affected shop records
affected = df[
    missing_lat | missing_lon | missing_address
]

print("\nAffected shop records:")
print(
    affected[
        ["distName", "officeName", "shopNo",
         "address", "longitude", "latitude"]
    ].to_string(index=False)
)

# Check duplicate shop identifiers
print("\nDuplicate shop identifiers:")
print(
    df.duplicated(
        subset=["distCode", "shopNo"]
    ).sum()
)

print("\nLOCATION QUALITY CHECK COMPLETED")