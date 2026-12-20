import pandas as pd
from pathlib import Path

print("\nSTEP 21 - SHARED COLUMN CONSISTENCY AUDIT")

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

transactions = pd.read_csv(
    PROCESSED_DIR / "transactions_master.csv",
    dtype={"distCode": str, "shopNo": str}
)

card_status = pd.read_csv(
    PROCESSED_DIR / "card_status_master.csv",
    dtype={"distCode": str, "shopNo": str}
)

KEYS = ["distCode", "shopNo", "month", "year"]

for df in [transactions, card_status]:
    for col in ["distCode", "shopNo"]:
        df[col] = df[col].str.strip()

    for col in ["month", "year"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Compare only matching monthly shop records
matched = transactions.merge(
    card_status,
    on=KEYS,
    how="inner",
    suffixes=("_trans", "_card")
)

print("\nMatched monthly records:", len(matched))

shared_columns = [
    "distName",
    "officeCode",
    "officeName"
]

results = []

for column in shared_columns:

    trans_col = column + "_trans"
    card_col = column + "_card"

    if trans_col not in matched.columns or card_col not in matched.columns:
        print("Column not found:", column)
        continue

    left = matched[trans_col].astype("string").str.strip()
    right = matched[card_col].astype("string").str.strip()

    both_present = left.notna() & right.notna()

    equal = left.eq(right).fillna(False)
    mismatch = both_present & ~equal

    results.append({
        "Column": column,
        "Matched_Rows": len(matched),
        "Both_Values_Present": int(both_present.sum()),
        "Matching_Values": int((both_present & equal).sum()),
        "Mismatching_Values": int(mismatch.sum()),
        "Transaction_Only_Values": int(
            (left.notna() & right.isna()).sum()
        ),
        "Card_Status_Only_Values": int(
            (left.isna() & right.notna()).sum()
        )
    })

    # Save mismatch examples
    if mismatch.any():
        examples = matched.loc[
            mismatch,
            KEYS + [trans_col, card_col]
        ].head(100)

        examples.to_csv(
            OUTPUT_DIR / f"{column}_mismatch_examples.csv",
            index=False
        )

report = pd.DataFrame(results)

report.to_csv(
    OUTPUT_DIR / "shared_column_consistency_report.csv",
    index=False
)

print("\nSHARED COLUMN COMPARISON")
print(report.to_string(index=False))

print("\nReport saved:")
print("outputs/shared_column_consistency_report.csv")

print("\nSTEP 21 COMPLETED")