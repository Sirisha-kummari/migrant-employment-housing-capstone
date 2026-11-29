
import pandas as pd
from pathlib import Path

folder = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone" / "data" / "cleaned"

files = [
    "unemployment_cleaned.csv",
    "employment_cleaned.csv",
    "overcrowding_cleaned.csv",
    "housing_cost_overburden_cleaned.csv"
]

for filename in files:
    df = pd.read_csv(folder / filename)

    group_column = "c_birth" if "c_birth" in df.columns else "citizen"
    years = [str(y) for y in range(2015, 2025)]

    print("\n---", filename, "---")
    print("Unique countries:", df["geo\\TIME_PERIOD"].nunique())
    print("Year columns complete:", all(y in df.columns for y in years))
    print("Groups:", sorted(df[group_column].dropna().unique()))
    print("Duplicate country/group rows:", df.duplicated(["geo\\TIME_PERIOD", group_column]).sum())

print("\nValidation check completed!")
