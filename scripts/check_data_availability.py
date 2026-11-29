
import pandas as pd
from pathlib import Path

p = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone" / "data" / "cleaned"

files = [
    "unemployment_cleaned.csv",
    "employment_cleaned.csv",
    "overcrowding_cleaned.csv",
    "housing_cost_overburden_cleaned.csv"
]

for filename in files:
    df = pd.read_csv(p / filename)

    years = [c for c in df.columns if c.isdigit()]

    if "c_birth" in df.columns:
        group_column = "c_birth"
    else:
        group_column = "citizen"

    print("\n---", filename, "---")

    for group, data in df.groupby(group_column):
        available = data[years].notna().sum().sum()
        possible = len(data) * len(years)
        complete = data[years].notna().all(axis=1).sum()

        print(
            group,
            "Available:", available, "/", possible,
            "| Countries with all 10 years:", complete
        )
