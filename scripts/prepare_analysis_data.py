
import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

clean_folder = base / "data" / "cleaned"
output_folder = base / "data" / "analysis_ready"

output_folder.mkdir(parents=True, exist_ok=True)

files = [
    "unemployment_cleaned.csv",
    "employment_cleaned.csv",
    "overcrowding_cleaned.csv",
    "housing_cost_overburden_cleaned.csv"
]

for filename in files:
    df = pd.read_csv(clean_folder / filename)

    group_column = "c_birth" if "c_birth" in df.columns else "citizen"

    years = [str(year) for year in range(2015, 2025)]

    long_df = df.melt(
        id_vars=["geo\\TIME_PERIOD", group_column],
        value_vars=years,
        var_name="year",
        value_name="value"
    )

    long_df = long_df.rename(
        columns={
            "geo\\TIME_PERIOD": "country",
            group_column: "comparison_group"
        }
    )

    long_df["year"] = long_df["year"].astype(int)

    output_name = filename.replace("_cleaned.csv", "_long.csv")
    long_df.to_csv(output_folder / output_name, index=False)

    print("\n", output_name)
    print("Rows:", len(long_df))
    print("Columns:", list(long_df.columns))

print("\nAll four datasets converted to long format!")
