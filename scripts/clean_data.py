
import pandas as pd
from pathlib import Path

# Project folders
base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"
raw_folder = base / "data" / "raw"
clean_folder = base / "data" / "cleaned"

clean_folder.mkdir(parents=True, exist_ok=True)

# EU-27 countries
eu27 = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK",
    "EE", "FI", "FR", "DE", "EL", "HU", "IE",
    "IT", "LV", "LT", "LU", "MT", "NL", "PL",
    "PT", "RO", "SK", "SI", "ES", "SE"
]

# Dataset names
files = [
    "unemployment_raw.csv",
    "employment_raw.csv",
    "overcrowding_raw.csv",
    "housing_cost_overburden_raw.csv"
]

for filename in files:
    df = pd.read_csv(raw_folder / filename)

    # Keep only EU-27 countries
    df = df[df["geo\\TIME_PERIOD"].isin(eu27)].copy()

    # Keep only years 2015–2024
    metadata = [
        "freq", "unit", "sex", "age",
        "c_birth", "citizen", "geo\\TIME_PERIOD"
    ]

    year_columns = [
        str(year) for year in range(2015, 2025)
        if str(year) in df.columns
    ]

    columns_to_keep = [
        col for col in metadata if col in df.columns
    ] + year_columns

    df = df[columns_to_keep]

    # Save cleaned file
    output_name = filename.replace("_raw.csv", "_cleaned.csv")
    df.to_csv(clean_folder / output_name, index=False)

    print(f"\n{output_name}")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

print("\nAll four datasets cleaned successfully!")
