"""Clean the raw sales data and save a tidy version.

Steps:
  1. Remove exact duplicate rows
  2. Standardize text (e.g. "north", "NORTH " -> "North")
  3. Drop rows with missing or impossible values
  4. Add calculated columns (revenue, month)
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "sales_raw.csv"
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"rows_in": len(df)}

    df = df.drop_duplicates()
    log["duplicates_removed"] = log["rows_in"] - len(df)

    df["region"] = df["region"].str.strip().str.title()

    before = len(df)
    df = df.dropna(subset=["region", "quantity"])
    log["missing_removed"] = before - len(df)

    before = len(df)
    df = df[df["quantity"] > 0]
    log["invalid_quantity_removed"] = before - len(df)

    df = df.astype({"quantity": int})
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["revenue"] = (df["unit_price"] * df["quantity"] * (1 - df["discount"])).round(2)

    log["rows_out"] = len(df)
    return df, log


def main() -> None:
    df, log = clean(pd.read_csv(RAW))
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    print("Cleaning summary:")
    for k, v in log.items():
        print(f"  {k:<26}{v:>6,}")


if __name__ == "__main__":
    main()
