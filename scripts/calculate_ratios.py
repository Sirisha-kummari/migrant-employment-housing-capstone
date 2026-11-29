
import pandas as pd
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

input_folder = base / "data" / "analysis_ready"
output_folder = base / "data" / "analysis_ready"

# Each indicator stores its rates under slightly different column names.
# "higher_is_worse" records how to read a ratio above 1 for that indicator.
indicators = {
    "employment": {
        "native_column": "native_employment_rate",
        "migrant_column": "migrant_employment_rate",
        "higher_is_worse": False
    },
    "unemployment": {
        "native_column": "native_unemployment_rate",
        "migrant_column": "migrant_unemployment_rate",
        "higher_is_worse": True
    },
    "overcrowding": {
        "native_column": "national_overcrowding_rate",
        "migrant_column": "migrant_overcrowding_rate",
        "higher_is_worse": True
    },
    "housing_cost": {
        "native_column": "national_housing_cost_rate",
        "migrant_column": "migrant_housing_cost_rate",
        "higher_is_worse": True
    }
}

for indicator, settings in indicators.items():

    df = pd.read_csv(input_folder / f"{indicator}_gap.csv")

    native = df[settings["native_column"]]
    migrant = df[settings["migrant_column"]]

    # A zero reference rate would make the ratio meaningless, so it is
    # excluded rather than allowed to produce an infinite value.
    usable = native.notna() & migrant.notna() & (native != 0)

    df["ratio"] = (migrant / native).where(usable).round(3)

    output_file = output_folder / f"{indicator}_ratio.csv"
    df.to_csv(output_file, index=False)

    # Country-level summary, same shape as the existing gap summaries
    summary = (
        df.groupby(["country", "migrant_group"])["ratio"]
        .agg(
            average_ratio="mean",
            available_years="count"
        )
        .reset_index()
    )

    summary["average_ratio"] = summary["average_ratio"].round(3)
    summary = summary.sort_values(["migrant_group", "average_ratio"])

    summary_file = output_folder / f"{indicator}_ratio_summary.csv"
    summary.to_csv(summary_file, index=False)

    direction = "above 1 = worse for migrants" if settings["higher_is_worse"] \
        else "above 1 = better for migrants"

    print(f"\n--- {indicator} ---")
    print("Interpretation:", direction)
    print("Total rows:", len(df))
    print("Available ratios:", int(df['ratio'].notna().sum()))
    print("Missing ratios:", int(df['ratio'].isna().sum()))

    for group in summary["migrant_group"].unique():
        group_data = summary[
            (summary["migrant_group"] == group) & summary["average_ratio"].notna()
        ]

        if group_data.empty:
            continue

        print(f"\n  {group}")
        print("  Lowest average ratios:")
        print(group_data.head(3).to_string(index=False))
        print("  Highest average ratios:")
        print(group_data.tail(3).sort_values(
            "average_ratio", ascending=False
        ).to_string(index=False))

print("\nRatio calculation completed for all four indicators!")
