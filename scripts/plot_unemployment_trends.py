import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

input_file = base / "data" / "analysis_ready" / "unemployment_trends.csv"

df = pd.read_csv(input_file)

for group in df["migrant_group"].unique():
    group_data = df[df["migrant_group"] == group]

    label = "Other-EU migrants" if group == "EU27_2020_FOR" else "Non-EU migrants"

    plt.plot(
        group_data["year"],
        group_data["average_gap"],
        marker="o",
        label=label
    )

plt.axhline(y=0, linestyle="--", linewidth=1)
plt.title("Unemployment Gap Between Migrants and Native-Born People (2015–2024)")
plt.xlabel("Year")
plt.ylabel("Unemployment Gap (percentage points)")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(base / "reports" / "unemployment_trends.png", dpi=300, bbox_inches="tight")
plt.show()