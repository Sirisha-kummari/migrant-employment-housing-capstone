"""
Shared data loading and Plotly chart functions.

Imported by app.py (the Streamlit dashboard) and by
scripts/export_plotly_charts.py (which saves standalone HTML charts).

Keeping the charts here means the dashboard and the exported charts can
never drift apart.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ---------------------------------------------------------------- indicators

# "higher_is_better" records whether a HIGHER rate is good for the migrant
# group. Employment is the only indicator where it is.
INDICATORS = {
    "employment": {
        "label": "Employment rate",
        "file": "employment_gap.csv",
        "native_column": "native_employment_rate",
        "migrant_column": "migrant_employment_rate",
        "gap_column": "employment_gap",
        "higher_is_better": True,
        "unit": "% of people aged 20-64 in work",
        "source": "Eurostat lfsa_ergacob (country of birth)",
        "guide_question": "How many people like me are in work?"
    },
    "unemployment": {
        "label": "Unemployment rate",
        "file": "unemployment_gap.csv",
        "native_column": "native_unemployment_rate",
        "migrant_column": "migrant_unemployment_rate",
        "gap_column": "unemployment_gap",
        "higher_is_better": False,
        "unit": "% of people aged 20-64 unemployed",
        "source": "Eurostat lfsa_urgacob (country of birth)",
        "guide_question": "How many people like me are out of work?"
    },
    "overcrowding": {
        "label": "Overcrowding rate",
        "file": "overcrowding_gap.csv",
        "native_column": "national_overcrowding_rate",
        "migrant_column": "migrant_overcrowding_rate",
        "gap_column": "overcrowding_gap",
        "higher_is_better": False,
        "unit": "% living in an overcrowded home",
        "source": "Eurostat ilc_lvho15 (citizenship)",
        "guide_question": "How many people like me live somewhere too small?"
    },
    "housing_cost": {
        "label": "Housing cost overburden rate",
        "file": "housing_cost_gap.csv",
        "native_column": "national_housing_cost_rate",
        "migrant_column": "migrant_housing_cost_rate",
        "gap_column": "housing_cost_gap",
        "higher_is_better": False,
        "unit": "% spending over 40% of income on housing",
        "source": "Eurostat ilc_lvho25 (citizenship)",
        "guide_question": "How many people like me are stretched by housing costs?"
    }
}

GROUPS = {
    "EU27_2020_FOR": "Born in another EU country",
    "NEU27_2020_FOR": "Born outside the EU"
}

# Eurostat uses EL for Greece, not GR. Plotly's choropleth needs ISO-3.
COUNTRY_NAMES = {
    "AT": ("Austria", "AUT"), "BE": ("Belgium", "BEL"), "BG": ("Bulgaria", "BGR"),
    "HR": ("Croatia", "HRV"), "CY": ("Cyprus", "CYP"), "CZ": ("Czechia", "CZE"),
    "DK": ("Denmark", "DNK"), "EE": ("Estonia", "EST"), "FI": ("Finland", "FIN"),
    "FR": ("France", "FRA"), "DE": ("Germany", "DEU"), "EL": ("Greece", "GRC"),
    "HU": ("Hungary", "HUN"), "IE": ("Ireland", "IRL"), "IT": ("Italy", "ITA"),
    "LV": ("Latvia", "LVA"), "LT": ("Lithuania", "LTU"), "LU": ("Luxembourg", "LUX"),
    "MT": ("Malta", "MLT"), "NL": ("Netherlands", "NLD"), "PL": ("Poland", "POL"),
    "PT": ("Portugal", "PRT"), "RO": ("Romania", "ROU"), "SK": ("Slovakia", "SVK"),
    "SI": ("Slovenia", "SVN"), "ES": ("Spain", "ESP"), "SE": ("Sweden", "SWE")
}

# Colours are kept consistent across every chart in the dashboard.
WORSE = "#B2182B"     # migrants worse off than the reference group
BETTER = "#2166AC"    # migrants better off
NEUTRAL = "#F7F7F7"
GROUP_COLOURS = {"EU27_2020_FOR": "#4C72B0", "NEU27_2020_FOR": "#DD8452"}

MIN_COUNTRIES_FOR_TERCILES = 6


# ------------------------------------------------------------------- loading

def load_indicator(data_folder, indicator):
    """Read one indicator's gap table and add disadvantage and ratio columns."""
    settings = INDICATORS[indicator]
    df = pd.read_csv(data_folder / settings["file"])

    df = df.rename(columns={
        settings["native_column"]: "native_rate",
        settings["migrant_column"]: "migrant_rate",
        settings["gap_column"]: "gap"
    })

    df["country_name"] = df["country"].map(lambda c: COUNTRY_NAMES.get(c, (c, c))[0])
    df["iso3"] = df["country"].map(lambda c: COUNTRY_NAMES.get(c, (c, c))[1])
    df["group_label"] = df["migrant_group"].map(GROUPS)
    df["indicator"] = indicator

    # A zero reference rate makes the ratio meaningless, so it is excluded.
    usable = df["native_rate"].notna() & df["migrant_rate"].notna() & (df["native_rate"] != 0)
    df["ratio"] = (df["migrant_rate"] / df["native_rate"]).where(usable)

    # "Disadvantage" is oriented so that a positive value always means
    # migrants are worse off, whichever indicator is being shown.
    flip = -1 if settings["higher_is_better"] else 1
    df["disadvantage"] = df["gap"] * flip
    df["disadvantage_ratio"] = df["ratio"] ** flip

    return df


def load_all(data_folder):
    return {name: load_indicator(data_folder, name) for name in INDICATORS}


# -------------------------------------------------------------------- charts

def _empty(message):
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False,
                       font=dict(size=14, color="#666666"))
    fig.update_layout(xaxis=dict(visible=False), yaxis=dict(visible=False),
                      height=320, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def trend_chart(df, indicator):
    """EU-level average gap per year, one line per migrant group."""
    settings = INDICATORS[indicator]

    trends = (
        df.dropna(subset=["gap"])
          .groupby(["year", "migrant_group"])
          .agg(average_gap=("gap", "mean"), countries=("gap", "count"))
          .reset_index()
    )
    if trends.empty:
        return _empty("No data available for this indicator.")

    trends["group_label"] = trends["migrant_group"].map(GROUPS)

    fig = px.line(
        trends, x="year", y="average_gap", color="migrant_group",
        markers=True,
        color_discrete_map=GROUP_COLOURS,
        custom_data=["group_label", "countries"],
        labels={"year": "Year", "average_gap": "Average gap (percentage points)"}
    )
    fig.update_traces(hovertemplate=(
        "<b>%{customdata[0]}</b><br>%{x}<br>"
        "Average gap: %{y:.2f} pp<br>Countries with data: %{customdata[1]}<extra></extra>"
    ))
    fig.add_hline(y=0, line_dash="dash", line_color="#888888")

    # The EU Labour Force Survey changed methodology in 2021.
    if indicator in ("employment", "unemployment"):
        fig.add_vline(x=2021, line_dash="dot", line_color="#BBBBBB")
        fig.add_annotation(x=2021, yref="paper", y=1.02, text="EU-LFS break",
                           showarrow=False, font=dict(size=10, color="#888888"))

    fig.update_layout(
        title=f"{settings['label']}: gap vs the reference group, 2015-2024",
        legend_title_text="", hovermode="x unified",
        height=430, margin=dict(l=20, r=20, t=70, b=20)
    )
    for trace in fig.data:
        trace.name = GROUPS.get(trace.name, trace.name)
    return fig


def europe_map(df, indicator, year, group, measure="gap"):
    """Choropleth of the selected year. Countries without data stay blank."""
    settings = INDICATORS[indicator]
    column = "disadvantage" if measure == "gap" else "disadvantage_ratio"

    snapshot = df[(df["year"] == year) & (df["migrant_group"] == group)].dropna(subset=[column])
    if snapshot.empty:
        return _empty(f"No {settings['label'].lower()} data for {year}.")

    if measure == "gap":
        limit = max(abs(snapshot[column].min()), abs(snapshot[column].max()))
        scale_range = (-limit, limit)
        midpoint = 0
        bar_title = "Disadvantage<br>(pp)"
        value_format = "%{z:.1f} pp"
    else:
        limit = max(abs(snapshot[column] - 1).max(), 0.1)
        scale_range = (1 - limit, 1 + limit)
        midpoint = 1
        bar_title = "Disadvantage<br>(ratio)"
        value_format = "%{z:.2f}x"

    fig = px.choropleth(
        snapshot, locations="iso3", color=column,
        hover_name="country_name", scope="europe",
        color_continuous_scale=[BETTER, NEUTRAL, WORSE],
        range_color=scale_range, color_continuous_midpoint=midpoint
    )
    fig.update_traces(hovertemplate="<b>%{hovertext}</b><br>" + value_format + "<extra></extra>")
    fig.update_layout(
        title=(f"{settings['label']} — {GROUPS[group]}, {year}<br>"
               f"<sup>Red = migrants worse off. Blank = no reliable data "
               f"({len(snapshot)} of 27 countries shown).</sup>"),
        coloraxis_colorbar_title_text=bar_title,
        height=520, margin=dict(l=10, r=10, t=90, b=10)
    )
    fig.update_geos(projection_scale=1.05, center=dict(lat=55, lon=13))
    return fig


def ranking_bar(df, indicator, year, group, measure="gap"):
    """Countries ranked from most to least disadvantaged in the selected year."""
    settings = INDICATORS[indicator]
    column = "disadvantage" if measure == "gap" else "disadvantage_ratio"

    snapshot = (df[(df["year"] == year) & (df["migrant_group"] == group)]
                .dropna(subset=[column])
                .sort_values(column))
    if snapshot.empty:
        return _empty(f"No {settings['label'].lower()} data for {year}.")

    baseline = 0 if measure == "gap" else 1
    snapshot["colour"] = snapshot[column].map(lambda v: WORSE if v > baseline else BETTER)
    suffix = " pp" if measure == "gap" else "x"

    fig = go.Figure(go.Bar(
        x=snapshot[column], y=snapshot["country_name"], orientation="h",
        marker_color=snapshot["colour"],
        customdata=snapshot[["native_rate", "migrant_rate"]],
        hovertemplate=("<b>%{y}</b><br>Disadvantage: %{x:.2f}" + suffix +
                       "<br>Migrant group: %{customdata[1]:.1f}%"
                       "<br>Reference group: %{customdata[0]:.1f}%<extra></extra>")
    ))
    fig.add_vline(x=baseline, line_color="#888888")
    fig.update_layout(
        title=(f"{settings['label']} — {GROUPS[group]}, {year}<br>"
               f"<sup>{len(snapshot)} of 27 countries have usable data</sup>"),
        xaxis_title="Disadvantage (positive = migrants worse off)",
        yaxis_title="", height=max(420, 22 * len(snapshot) + 140),
        margin=dict(l=10, r=20, t=90, b=40)
    )
    return fig


def country_profile(data, country, group):
    """All four indicators for one country, migrant rate against reference rate."""
    rows = []
    for indicator, df in data.items():
        subset = df[(df["country"] == country) & (df["migrant_group"] == group)]
        subset = subset.dropna(subset=["migrant_rate", "native_rate"])
        if subset.empty:
            continue
        latest = subset.sort_values("year").iloc[-1]
        rows.append({
            "indicator": INDICATORS[indicator]["label"],
            "Reference group": latest["native_rate"],
            "Migrant group": latest["migrant_rate"],
            "year": int(latest["year"])
        })

    if not rows:
        return _empty("No data available for this country and group.")

    profile = pd.DataFrame(rows)
    melted = profile.melt(id_vars=["indicator", "year"],
                          var_name="population", value_name="rate")

    fig = px.bar(
        melted, x="rate", y="indicator", color="population",
        barmode="group", orientation="h",
        color_discrete_map={"Reference group": "#9FB6CD", "Migrant group": "#DD8452"},
        labels={"rate": "Rate (%)", "indicator": ""}
    )
    name = COUNTRY_NAMES.get(country, (country,))[0]
    years = ", ".join(str(y) for y in sorted(profile["year"].unique()))
    fig.update_layout(
        title=f"{name} — {GROUPS[group]}<br><sup>Most recent year available: {years}</sup>",
        legend_title_text="", height=400, margin=dict(l=10, r=20, t=80, b=40)
    )
    return fig


# ------------------------------------------------------- migrant guide logic

GUIDE_WINDOW = 3


def guide_table(data, group, year, window=GUIDE_WINDOW):
    """
    One row per country for the Migrant Guide.

    The colour is driven by the migrant group's OWN rate, not by the gap or
    the ratio. Someone deciding where to move wants to know what is likely to
    happen to them, which is a question about the level. The comparison with
    local people is shown alongside as context, because it answers a different
    question: whether the country treats migrants differently.

    Rates are averaged over the last `window` years rather than read off a
    single year. Migrant populations are small in several countries, so a
    single-year figure can swing by ten points on sampling noise alone:
    Estonia's EU-born employment rate reads 82.4% in 2023 and 93.1% in 2024.
    Showing one of those to someone deciding where to move would be
    misleading. The Expert View keeps single years, so the volatility stays
    visible to anyone who wants to look at it.

    Countries are then placed in the best, middle or worst third of the EU for
    each indicator. Terciles are used rather than fixed thresholds because what
    counts as a high overcrowding rate differs completely from what counts as a
    high unemployment rate.
    """
    rows = {}
    window_years = range(year - window + 1, year + 1)

    for indicator, df in data.items():
        settings = INDICATORS[indicator]

        period = df[(df["year"].isin(window_years)) & (df["migrant_group"] == group)]
        period = period.dropna(subset=["migrant_rate"])

        if period.empty:
            continue

        averaged = (
            period.groupby("country")
                  .agg(country_name=("country_name", "first"),
                       migrant_rate=("migrant_rate", "mean"),
                       native_rate=("native_rate", "mean"),
                       years_used=("migrant_rate", "count"))
                  .reset_index()
        )

        if len(averaged) < MIN_COUNTRIES_FOR_TERCILES:
            continue

        # For employment a high rate is good, so the ranking is reversed.
        ascending = not settings["higher_is_better"]
        ranked = averaged.sort_values("migrant_rate", ascending=ascending)
        cut = max(1, len(ranked) // 3)

        best = set(ranked.head(cut)["country"])
        worst = set(ranked.tail(cut)["country"])

        for row in averaged.itertuples():
            entry = rows.setdefault(row.country, {"country": row.country,
                                                  "country_name": row.country_name})
            if row.country in best:
                band = "good"
            elif row.country in worst:
                band = "hard"
            else:
                band = "mixed"

            entry[f"{indicator}_band"] = band
            entry[f"{indicator}_rate"] = row.migrant_rate
            entry[f"{indicator}_native"] = row.native_rate
            entry[f"{indicator}_years"] = row.years_used

    table = pd.DataFrame(rows.values())
    if table.empty:
        return table

    score = {"good": 0, "mixed": 1, "hard": 2}
    band_columns = [c for c in table.columns if c.endswith("_band")]

    def average_score(row):
        # Only indicators that actually have a band count. Missing data must
        # never be scored, or a country with one bad indicator and three gaps
        # looks worse than a country with four bad indicators.
        bands = [value for value in row if isinstance(value, str)]
        if not bands:
            return float("nan")
        return sum(score[band] for band in bands) / len(bands)

    table["overall"] = table[band_columns].apply(average_score, axis=1)
    table["indicators_available"] = table[band_columns].notna().sum(axis=1)

    # Countries measured on only one or two indicators cannot be compared
    # fairly with countries measured on all four, so they are flagged and the
    # dashboard lists them separately rather than ranking them.
    table["enough_data"] = table["indicators_available"] >= 3

    return table.sort_values(["enough_data", "overall", "country_name"],
                             ascending=[False, True, True])
