"""
Migrant Life in Europe: Employment & Housing Insights

Streamlit dashboard. Run from the project root with:
    streamlit run dashboard/app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

import charts
from charts import INDICATORS, GROUPS, COUNTRY_NAMES


DATA_FOLDER = Path(__file__).resolve().parent.parent / "data" / "analysis_ready"

BAND_ICON = {"good": "🟢", "mixed": "🟡", "hard": "🔴"}
BAND_WORD = {"good": "Among the better countries",
             "mixed": "Around the middle",
             "hard": "Among the harder countries"}

st.set_page_config(page_title="Migrant Life in Europe",
                   page_icon="🏠", layout="wide")


@st.cache_data
def get_data():
    return charts.load_all(DATA_FOLDER)


try:
    data = get_data()
except FileNotFoundError as error:
    st.error(
        "Could not find the analysis files.\n\n"
        f"Looked in: `{DATA_FOLDER}`\n\n"
        f"Missing: `{error.filename}`\n\n"
        "Run the scripts in `scripts/` first to produce the gap tables."
    )
    st.stop()

years = sorted({int(y) for df in data.values() for y in df["year"].dropna().unique()})


# ------------------------------------------------------------------- sidebar

st.sidebar.title("Migrant Life in Europe")
view = st.sidebar.radio(
    "Choose a view",
    ["Migrant Guide", "Expert View"],
    captions=["Plain language, for anyone", "Full data, charts and rankings"]
)
st.sidebar.divider()


# -------------------------------------------------------------- migrant guide

if view == "Migrant Guide":
    st.title("Which countries are easier or harder for someone like me?")
    st.caption(
        "Based on official Eurostat statistics for 2015-2024. This shows what "
        "is typical for a large group of people. It is not a prediction about "
        "any individual, and it is not advice."
    )

    left, right = st.columns([2, 1])
    with left:
        group = st.radio(
            "Where were you born?",
            list(GROUPS.keys()),
            format_func=lambda g: GROUPS[g],
            horizontal=True
        )
    with right:
        # A three-year window needs three years behind it, so the earliest
        # end-year offered is the third year of the data.
        guide_years = years[charts.GUIDE_WINDOW - 1:]
        year = st.selectbox("Period ending", guide_years,
                            index=len(guide_years) - 1)

    table = charts.guide_table(data, group, year)

    if table.empty:
        st.warning(f"There is not enough data up to {year}. Try an earlier period.")
        st.stop()

    first_year = year - charts.GUIDE_WINDOW + 1
    st.markdown(
        "🟢 among the better third of EU countries &nbsp;&nbsp; "
        "🟡 around the middle &nbsp;&nbsp; "
        "🔴 among the harder third"
    )
    st.caption(
        f"Figures are averaged over {first_year}-{year}. Migrant populations "
        "are small in several countries, so a single year can move by ten "
        "points on sampling noise alone. Averaging three years gives a steadier "
        "picture. The Expert View shows single years if you want to see the "
        "year-to-year movement."
    )

    def as_display(rows):
        frame = pd.DataFrame({"Country": rows["country_name"]})
        for indicator, settings in INDICATORS.items():
            band_column = f"{indicator}_band"
            if band_column not in rows.columns:
                continue
            frame[settings["label"]] = [
                f"{BAND_ICON.get(b, '·')}  {r:.1f}%" if pd.notna(r) else "no data"
                for b, r in zip(rows[band_column], rows[f"{indicator}_rate"])
            ]
        return frame

    ranked = table[table["enough_data"]]
    thin = table[~table["enough_data"]]

    display = as_display(ranked)
    st.dataframe(display, hide_index=True, width='stretch',
                 height=min(760, 36 * len(display) + 40))

    st.caption(
        "The percentage is the average share of people in your group, in that "
        "country, in that situation. The colour compares that country with the "
        "rest of the EU over the same period."
    )

    if not thin.empty:
        names = ", ".join(thin["country_name"])
        with st.expander(f"Not enough data to rank: {names}"):
            st.markdown(
                "Eurostat does not publish a reliable figure for your group in "
                "these countries for most indicators in this period, usually "
                "because the group is small there. That is a gap in the data, "
                "**not** a sign that these countries are good or bad. "
                "Whatever figures do exist are shown below."
            )
            st.dataframe(as_display(thin), hide_index=True,
                         width='stretch')

    st.divider()
    st.subheader("Look at one country closely")

    options = list(table["country"])
    chosen = st.selectbox(
        "Country", options, format_func=lambda c: COUNTRY_NAMES.get(c, (c,))[0]
    )
    row = table[table["country"] == chosen].iloc[0]

    st.markdown(f"### {row['country_name']}")

    columns = st.columns(len(INDICATORS))
    for column, (indicator, settings) in zip(columns, INDICATORS.items()):
        band = row.get(f"{indicator}_band")
        rate = row.get(f"{indicator}_rate")
        native = row.get(f"{indicator}_native")

        with column:
            st.markdown(f"**{settings['guide_question']}**")
            if pd.isna(rate):
                st.markdown("No reliable figure for your group here.")
                continue

            st.markdown(f"## {BAND_ICON.get(band, '·')} {rate:.1f}%")
            st.caption(settings["unit"])
            if pd.notna(native):
                difference = rate - native
                direction = "more" if difference > 0 else "fewer"
                st.markdown(
                    f"{BAND_WORD.get(band, '')}.  \n"
                    f"Local people: **{native:.1f}%** "
                    f"({abs(difference):.1f} points {direction} than your group)."
                )

    st.info(
        "These are averages across a whole country and several years. Your own "
        "situation will depend on your job, your language, your city and much "
        "else that this data cannot see."
    )


# ----------------------------------------------------------------- expert view

else:
    st.title("Migrant-native gaps in employment and housing")
    st.caption("Eurostat, EU-27, 2015-2024, ages 20-64. "
               "Gap = migrant group rate minus reference group rate.")

    indicator = st.sidebar.selectbox(
        "Indicator", list(INDICATORS.keys()),
        format_func=lambda i: INDICATORS[i]["label"]
    )
    group = st.sidebar.selectbox(
        "Migrant group", list(GROUPS.keys()), format_func=lambda g: GROUPS[g]
    )
    year = st.sidebar.select_slider("Year", options=years, value=years[-1])
    measure = st.sidebar.radio(
        "Measure", ["gap", "ratio"],
        format_func=lambda m: "Gap (percentage points)" if m == "gap"
        else "Ratio (migrant ÷ reference)",
        help=("The two measures rank countries differently. A small gap on a "
              "very low national rate can still be a large ratio.")
    )

    df = data[indicator]
    settings = INDICATORS[indicator]
    st.sidebar.caption(f"Source: {settings['source']}")

    snapshot = df[(df["year"] == year) & (df["migrant_group"] == group)]
    available = snapshot["gap"].notna().sum()

    metric_columns = st.columns(4)
    metric_columns[0].metric("Countries with data", f"{available} of 27")
    if available:
        usable = snapshot.dropna(subset=["disadvantage"])
        metric_columns[1].metric("Average disadvantage",
                                 f"{usable['disadvantage'].mean():+.1f} pp")
        worst = usable.loc[usable["disadvantage"].idxmax()]
        metric_columns[2].metric("Widest gap", worst["country_name"],
                                 f"{worst['disadvantage']:+.1f} pp")
        best = usable.loc[usable["disadvantage"].idxmin()]
        metric_columns[3].metric("Narrowest gap", best["country_name"],
                                 f"{best['disadvantage']:+.1f} pp")

    map_tab, trend_tab, rank_tab, profile_tab = st.tabs(
        ["Europe map", "Trends", "Country ranking", "Country profile"]
    )

    with map_tab:
        st.plotly_chart(charts.europe_map(df, indicator, year, group, measure),
                        width='stretch')

    with trend_tab:
        st.plotly_chart(charts.trend_chart(df, indicator), width='stretch')
        st.caption(
            "Unweighted average across countries with data that year, not a "
            "population-weighted EU figure. The number of countries behind "
            "each point varies, so part of any movement reflects which "
            "countries reported."
        )

    with rank_tab:
        st.plotly_chart(charts.ranking_bar(df, indicator, year, group, measure),
                        width='stretch')
        if measure == "gap":
            st.caption(
                "Switch the measure in the sidebar to see how much this "
                "ranking changes. Countries with very low national rates move "
                "a long way."
            )

    with profile_tab:
        countries = sorted(df["country"].dropna().unique())
        chosen = st.selectbox(
            "Country", countries,
            index=countries.index("DE") if "DE" in countries else 0,
            format_func=lambda c: COUNTRY_NAMES.get(c, (c,))[0],
            key="profile_country"
        )
        st.plotly_chart(charts.country_profile(data, chosen, group),
                        width='stretch')
        st.caption(
            "Employment and unemployment compare by country of birth; the two "
            "housing indicators compare by citizenship. These are different "
            "populations and are not combined."
        )

st.sidebar.divider()
st.sidebar.caption(
    "Capstone project, MSc Data Science, Winter 2026/27.  \n"
    "Sirisha Kummari. Data: Eurostat EU-LFS and EU-SILC."
)
