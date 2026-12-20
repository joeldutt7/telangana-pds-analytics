from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("TELANGANA PDS ANALYTICS")
print("STEP 07 - DATASET PROFILING")
print("=" * 60)

profile = []

for file in sorted(DATA_DIR.rglob("*.csv")):

    try:
        df = pd.read_csv(file, low_memory=False)

        profile.append({
            "File_Name": file.name,
            "Dataset_Category": file.parent.name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Column_Names": ", ".join(df.columns),
            "Duplicate_Rows": int(df.duplicated().sum()),
            "Memory_MB": round(
                df.memory_usage(deep=True).sum() / (1024 ** 2), 2
            )
        })

        print(
            f"{file.name} | "
            f"Rows: {len(df)} | "
            f"Columns: {len(df.columns)}"
        )

    except Exception as e:
        print(f"ERROR: {file.name} | {e}")

profile_df = pd.DataFrame(profile)

output_file = OUTPUT_DIR / "dataset_profile.csv"
profile_df.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("TOTAL FILES PROFILED:", len(profile_df))
print("PROFILE SAVED:", output_file)
print("DATASET PROFILING COMPLETED")
print("=" * 60)