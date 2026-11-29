
import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

input_file = base / "data" / "analysis_ready" / "housing_cost_overburden_long.csv"
output_folder = base / "data" / "analysis_ready"

df = pd.read_csv(input_file)

wide = df.pivot(
    index=["country", "year"],
    columns="comparison_group",
    values="value"
).reset_index()

results = []

for group in ["EU27_2020_FOR", "NEU27_2020_FOR"]:
    comparison = wide[["country", "year", "NAT", group]].copy()

    comparison = comparison.rename(columns={
        "NAT": "national_housing_cost_rate",
        group: "migrant_housing_cost_rate"
    })

    comparison["migrant_group"] = group

    comparison["housing_cost_gap"] = (
        comparison["migrant_housing_cost_rate"]
        - comparison["national_housing_cost_rate"]
    )

    results.append(comparison)

gap_df = pd.concat(results, ignore_index=True)

output_file = output_folder / "housing_cost_gap.csv"
gap_df.to_csv(output_file, index=False)

print("Housing cost gap calculation completed!")
print("Total rows:", len(gap_df))
print("Available gap values:", gap_df["housing_cost_gap"].notna().sum())
print("Missing gap values:", gap_df["housing_cost_gap"].isna().sum())
print("\nFirst 10 results:")
print(gap_df.head(10).to_string(index=False))
