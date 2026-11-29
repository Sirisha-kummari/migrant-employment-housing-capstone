import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"
folder = base / "data" / "analysis_ready"

files = [
    "unemployment_long.csv",
    "employment_long.csv",
    "overcrowding_long.csv",
    "housing_cost_overburden_long.csv"
]

for filename in files:
    df = pd.read_csv(folder / filename)

    print("\n---", filename, "---")
    print("Numeric values:", pd.api.types.is_numeric_dtype(df["value"]))
    print("Missing values:", df["value"].isna().sum())
    print("Minimum:", df["value"].min())
    print("Maximum:", df["value"].max())
    print("Values below 0:", (df["value"] < 0).sum())
    print("Values above 100:", (df["value"] > 100).sum())

print("\nValue quality check completed!")