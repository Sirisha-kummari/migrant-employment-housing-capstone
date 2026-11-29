# Migrant Life in Europe: Employment & Housing Insights

Capstone project, MSc Data Science, Winter 2026/27
Sirisha Kummari · Supervisor: Dr. Humera Noor

Measures the gap between migrant and native-born outcomes in employment and
housing across the EU-27, 2015–2024, and presents the results in an interactive
dashboard for both researchers and migrants themselves.

## Indicators

| Indicator | Eurostat dataset | Migrant group defined by |
|---|---|---|
| Employment rate | `lfsa_ergacob` | Country of birth |
| Unemployment rate | `lfsa_urgacob` | Country of birth |
| Overcrowding rate | `ilc_lvho15` | Citizenship |
| Housing cost overburden rate | `ilc_lvho25` | Citizenship |

Scope: EU-27, 2015–2024, ages 20–64. Three comparison groups: nationals /
native-born, migrants from another EU country, migrants from outside the EU.

Gap = migrant group rate − reference group rate.
Ratio = migrant group rate ÷ reference group rate.

## Running the pipeline

Scripts are run in order from the project root:

```
python scripts/clean_data.py              # filter raw Eurostat files to EU-27, 2015-2024
python scripts/prepare_analysis_data.py   # reshape to long format
python scripts/validate_data.py           # structural checks
python scripts/check_data_availability.py # coverage by group
python scripts/check_value_quality.py     # numeric range checks

python scripts/calculate_employment_gap.py
python scripts/calculate_unemployment_gap.py
python scripts/calculate_overcrowding_gap.py
python scripts/calculate_housing_cost_gap.py
python scripts/calculate_ratios.py        # all four indicators

python scripts/analyse_employment_by_country.py
python scripts/analyse_employment_trends.py
# ... and the equivalent scripts for the other three indicators

python scripts/export_plotly_charts.py    # interactive charts to reports/plotly/
```

## Running the dashboard

```
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The dashboard reads from `data/analysis_ready/`, so the gap scripts must have
been run first. It has two views:

- **Migrant Guide** — plain language, traffic lights, for anyone.
- **Expert View** — map, trends, country ranking and country profile, with a
  switch between the gap and ratio measures.

## A note on the two measures

The gap and the ratio rank countries very differently. Cyprus has a housing
cost overburden gap of +7.5 percentage points for non-EU migrants, which is
mid-table, but a ratio of 6.35× — second worst in the EU — because the national
rate there is close to 1%. Greece is the reverse: the widest gap in the EU, but
a mid-table ratio, because Greek nationals are also heavily burdened.

The Expert View therefore offers both. The Migrant Guide uses neither: its
traffic lights are driven by the migrant group's own rate, because someone
deciding where to move is asking what is likely to happen to them, not how
their outcome compares with a local person's.

## Data coverage

Of 2,160 possible country-year comparisons across the four indicators, 1,818
have a usable value — 84.2%. Missing values are never filled or estimated.
Coverage is reported alongside every figure, and countries measured on fewer
than three indicators are listed separately in the Migrant Guide rather than
ranked, so that a gap in the data is never read as a result.

## Limitations

- EU-level figures are unweighted country averages, not population-weighted.
- Employment and unemployment use country of birth; housing uses citizenship.
  These are different populations and are never combined into a single score.
- The EU Labour Force Survey changed methodology in 2021; this break is marked
  on the employment and unemployment trend charts.
- All results are descriptive. The project measures the size of a gap and makes
  no claim about its cause.

## Source

Eurostat, EU Labour Force Survey and EU-SILC. Accessed via the `eurostat`
Python package.
