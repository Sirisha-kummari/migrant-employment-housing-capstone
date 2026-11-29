
import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"
input_file = base / "data" / "analysis_ready" / "housing_cost_gap.csv"
output_folder = base / "data" / "analysis_ready"

df = pd.read_csv(input_file)

summary = (
    df.groupby(["country", "migrant_group"])["housing_cost_gap"]
    .agg(
        average_gap="mean",
        available_years="count"
    )
    .reset_index()
)

summary["average_gap"] = summary["average_gap"].round(2)

summary = summary.sort_values(
    ["migrant_group", "average_gap"]
)

output_file = output_folder / "housing_cost_country_summary.csv"
summary.to_csv(output_file, index=False)

print("Country-level housing cost analysis completed!")

for group in summary["migrant_group"].unique():
    group_data = summary[summary["migrant_group"] == group]
    group_data = group_data[group_data["average_gap"].notna()]

    print("\n---", group, "---")
    print("\nSmallest average gaps:")
    print(group_data.head(5).to_string(index=False))

    print("\nLargest average gaps:")
    print(group_data.tail(5).sort_values(
        "average_gap", ascending=False
    ).to_string(index=False))

print("\nTotal country/group summaries:", len(summary))
print("Saved:", output_file)
