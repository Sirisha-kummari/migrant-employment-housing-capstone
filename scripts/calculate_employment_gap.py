
import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

input_file = base / "data" / "analysis_ready" / "employment_long.csv"
output_folder = base / "data" / "analysis_ready"

df = pd.read_csv(input_file)

# Arrange native-born and migrant values side by side
wide = df.pivot(
    index=["country", "year"],
    columns="comparison_group",
    values="value"
).reset_index()

# Calculate gaps for both migrant groups
results = []

for group in ["EU27_2020_FOR", "NEU27_2020_FOR"]:
    comparison = wide[["country", "year", "NAT", group]].copy()

    comparison = comparison.rename(columns={
        "NAT": "native_employment_rate",
        group: "migrant_employment_rate"
    })

    comparison["migrant_group"] = group

    comparison["employment_gap"] = (
        comparison["migrant_employment_rate"]
        - comparison["native_employment_rate"]
    )

    results.append(comparison)

gap_df = pd.concat(results, ignore_index=True)

output_file = output_folder / "employment_gap.csv"
gap_df.to_csv(output_file, index=False)

print("Employment gap calculation completed!")
print("Total rows:", len(gap_df))
print("Available gap values:", gap_df["employment_gap"].notna().sum())
print("Missing gap values:", gap_df["employment_gap"].isna().sum())
print("\nFirst 10 results:")
print(gap_df.head(10).to_string(index=False))
