import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

input_file = base / "data" / "analysis_ready" / "overcrowding_gap.csv"
output_folder = base / "data" / "analysis_ready"

df = pd.read_csv(input_file)

trends = (
    df.groupby(["year", "migrant_group"])["overcrowding_gap"]
    .agg(
        average_gap="mean",
        countries_available="count"
    )
    .reset_index()
)

trends["average_gap"] = trends["average_gap"].round(2)

output_file = output_folder / "overcrowding_trends.csv"
trends.to_csv(output_file, index=False)

print("Overcrowding trend analysis completed!")
print(trends.to_string(index=False))
print("\nSaved:", output_file)