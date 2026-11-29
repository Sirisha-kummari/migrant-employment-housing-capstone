
import sys
from pathlib import Path

base = Path.home() / "OneDrive" / "Documents" / "Migrant_Employment_Housing_Capstone"

# The chart functions live with the dashboard so that the exported charts and
# the dashboard can never drift apart.
sys.path.insert(0, str(base / "dashboard"))

import charts
from charts import INDICATORS, GROUPS

input_folder = base / "data" / "analysis_ready"
output_folder = base / "reports" / "plotly"

output_folder.mkdir(parents=True, exist_ok=True)

data = charts.load_all(input_folder)

LATEST_YEAR = 2024
GROUP = "NEU27_2020_FOR"

for indicator, settings in INDICATORS.items():

    df = data[indicator]

    figures = {
        f"{indicator}_trends": charts.trend_chart(df, indicator),
        f"{indicator}_map": charts.europe_map(df, indicator, LATEST_YEAR, GROUP),
        f"{indicator}_ranking": charts.ranking_bar(df, indicator, LATEST_YEAR, GROUP)
    }

    for name, figure in figures.items():
        html_file = output_folder / f"{name}.html"
        figure.write_html(html_file, include_plotlyjs="cdn")
        print("Saved:", html_file.name)

# One page holding every trend chart, for quick review
sections = []
for position, (indicator, settings) in enumerate(INDICATORS.items()):
    figure = charts.trend_chart(data[indicator], indicator)
    # The first chart pulls in the Plotly library; the rest reuse it. Letting
    # Plotly write the script tag keeps the JavaScript version matched to the
    # installed Python package instead of a hardcoded CDN link.
    sections.append(figure.to_html(
        full_html=False,
        include_plotlyjs="cdn" if position == 0 else False
    ))

combined = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Migrant Life in Europe - trend charts</title>
<style>
  body {{ font-family: Segoe UI, Calibri, sans-serif; margin: 40px auto;
         max-width: 1000px; color: #222; }}
  h1 {{ color: #1F3864; margin-bottom: 4px; }}
  p.sub {{ color: #666; margin-top: 0; }}
</style>
</head>
<body>
<h1>Migrant Life in Europe: Employment &amp; Housing Insights</h1>
<p class="sub">Gap between migrant and reference group rates, EU average, 2015-2024.
Unweighted averages across countries with data in each year.
Source: Eurostat EU-LFS and EU-SILC. Sirisha Kummari, {LATEST_YEAR + 1}.</p>
{"".join(sections)}
</body>
</html>"""

combined_file = output_folder / "all_trends.html"
combined_file.write_text(combined, encoding="utf-8")
print("Saved:", combined_file.name)

print(f"\nExported {len(INDICATORS) * 3 + 1} interactive charts to {output_folder}")
