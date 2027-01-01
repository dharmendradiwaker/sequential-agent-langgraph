from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from nodes_edge import graph


STEPS = {
    "llm_query_classifier": "📍 City identified",
    "extract_weather": "🛰️ Weather data fetched",
    "llm_summary": "✍️ Summary written",
}

EXAMPLES = ["Dehradun", "Mumbai", "London", "Tokyo"]

BACKGROUND = Path(__file__).parent / "assets" / "background.jpg"

STYLE = """
<style>
.block-container {max-width: 900px; padding: 2rem 2rem 2.5rem; margin: 2rem auto;
    background: rgba(248, 250, 252, .92);
    border-radius: 28px; box-shadow: 0 20px 50px rgba(2, 6, 23, .35);}
[data-testid="stHeader"] {background: transparent;}
.hero {text-align: center; margin-bottom: 1rem;}
.hero h1 {font-size: 2.6rem; font-weight: 800; margin: 0; padding: 0;
    background: linear-gradient(90deg, #1d4ed8, #06b6d4);
    -webkit-background-clip: text; background-clip: text; color: transparent;}
.hero p {color: #64748b; margin: .3rem 0 0;}
.card {border-radius: 22px; padding: 1.6rem 1.8rem; color: #fff;
    box-shadow: 0 12px 30px rgba(15, 23, 42, .18);}
.card .city {font-size: 1.5rem; font-weight: 700;}
.card .sub {opacity: .85; font-size: .9rem;}
.card .now {display: flex; align-items: center; gap: 1.2rem; margin: .8rem 0 1.2rem;}
.card .icon {font-size: 4rem; line-height: 1;}
.card .temp {font-size: 3.6rem; font-weight: 800; line-height: 1;}
.stats {display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: .7rem;}
.stat {background: rgba(255, 255, 255, .18); border-radius: 14px; padding: .7rem .9rem;}
.stat span {display: block; font-size: .75rem; opacity: .85;}
.stat b {font-size: 1.15rem;}
.days {display: grid; grid-template-columns: repeat(7, minmax(84px, 1fr)); gap: .6rem;
    overflow-x: auto; padding: .4rem 0 .8rem;}
.day {background: #fff; border: 1px solid #e2e8f0; border-radius: 16px;
    padding: .7rem .3rem; text-align: center; color: #0f172a;}
.day .name {font-size: .8rem; color: #64748b;}
.day .icon {font-size: 1.8rem;}
.day .low {color: #94a3b8; margin-left: .3rem;}
</style>
"""


def background_style():
    """CSS that shows the background image behind the whole page."""
    image = b64encode(BACKGROUND.read_bytes()).decode()
    return (
        '<style>[data-testid="stApp"] {'
        f'background: url("data:image/jpeg;base64,{image}") center / cover no-repeat;'
        "}</style>"
    )


def look(conditions):
    """Pick an icon and a card gradient for a conditions string."""
    text = (conditions or "").lower()
    for word, icon, colors in (
        ("thunder", "⛈️", "#312e81, #6d28d9"),
        ("snow", "❄️", "#0369a1, #7dd3fc"),
        ("rain", "🌧️", "#1e3a8a, #0e7490"),
        ("fog", "🌫️", "#475569, #94a3b8"),
        ("overcast", "☁️", "#334155, #64748b"),
        ("partially", "⛅", "#1d4ed8, #38bdf8"),
        ("clear", "☀️", "#ea580c, #d97706"),
    ):
        if word in text:
            return icon, colors
    return "🌤️", "#1d4ed8, #06b6d4"


def show(value, unit=""):
    return "–" if value is None else f"{escape(str(value))}{unit}"


def run_pipeline(query):
    """Run the graph, reporting each step as it finishes."""
    state = {}
    with st.status("Checking the sky...", expanded=True) as status:
        for update in graph.stream({"query": query}, stream_mode="updates"):
            for node, values in update.items():
                state.update(values)
                st.write(STEPS.get(node, node))
        status.update(label="Forecast ready", state="complete", expanded=False)
    return state


def current_card(city, info):
    current = info.get("currentConditions") or {}
    icon, colors = look(current.get("conditions"))
    stats = "".join(
        f'<div class="stat"><span>{label}</span><b>{show(current.get(key), unit)}</b></div>'
        for label, key, unit in (
            ("🌡️ Feels like", "feelslike", " °F"),
            ("💧 Humidity", "humidity", " %"),
            ("💨 Wind", "windspeed", " mph"),
            ("🧭 Pressure", "pressure", " hPa"),
        )
    )
    st.html(
        f'<div class="card" style="background: linear-gradient(135deg, {colors});">'
        f'<div class="city">{escape(city)}</div>'
        f'<div class="sub">{escape(str(info.get("timezone", "")))}</div>'
        f'<div class="now"><div class="icon">{icon}</div>'
        f'<div><div class="temp">{show(current.get("temp"), "°F")}</div>'
        f'<div>{show(current.get("conditions"))}</div></div></div>'
        f'<div class="stats">{stats}</div></div>'
    )


def day_strip(days):
    tiles = "".join(
        f'<div class="day"><div class="name">{date.fromisoformat(day["datetime"]):%a %d}</div>'
        f'<div class="icon" title="{show(day.get("conditions"))}">{look(day.get("conditions"))[0]}</div>'
        f'<b>{show(day.get("tempmax"), "°")}</b><span class="low">{show(day.get("tempmin"), "°")}</span></div>'
        for day in days[:7]
    )
    st.html(f'<div class="days">{tiles}</div>')


def temperature_chart(table):
    base = alt.Chart(table).encode(x=alt.X("datetime:T", title=None, axis=alt.Axis(format="%d %b")))
    band = base.mark_area(opacity=0.2, color="#2563eb").encode(
        y=alt.Y("tempmin:Q", title="°F", scale=alt.Scale(zero=False)),
        y2="tempmax:Q",
    )
    line = base.mark_line(point=True, color="#2563eb", strokeWidth=3).encode(
        y="temp:Q",
        tooltip=[
            alt.Tooltip("datetime:T", title="Date"),
            alt.Tooltip("tempmax:Q", title="High °F"),
            alt.Tooltip("temp:Q", title="Average °F"),
            alt.Tooltip("tempmin:Q", title="Low °F"),
        ],
    )
    st.altair_chart(band + line, width="stretch")
    st.caption("Line: daily average. Shaded area: daily low to high.")


def show_result(state):
    # extract_weather returns the daily records followed by one location record
    *days, info = state["temp"]
    current_card(state["city"], info)

    if days:
        st.markdown("#### Next 7 days")
        day_strip(days)

    summary_tab, chart_tab, data_tab = st.tabs(["📝 Analysis", "📈 Trend", "📋 Data"])

    with summary_tab:
        with st.container(border=True):
            st.markdown(state["summary"])

    if days:
        table = pd.DataFrame(days)
        with chart_tab:
            temperature_chart(table)
        with data_tab:
            st.dataframe(
                table,
                hide_index=True,
                width="stretch",
                column_config={
                    "datetime": "Date",
                    "tempmax": "High °F",
                    "tempmin": "Low °F",
                    "temp": "Average °F",
                    "humidity": "Humidity %",
                    "windspeed": "Wind mph",
                    "pressure": "Pressure hPa",
                    "visibility": "Visibility mi",
                    "conditions": "Conditions",
                },
            )


def pick_example(city):
    st.session_state["query"] = f"What is the weather in {city}?"
    st.session_state["run_example"] = True


st.set_page_config(page_title="Weather Agent", page_icon="⛅")
st.html(STYLE)
st.html(background_style())
st.html(
    '<div class="hero"><h1>⛅ Weather Agent</h1>'
    "<p>Ask in plain words. Get live conditions, a forecast and an AI analysis.</p></div>"
)

with st.form("query_form", border=False):
    input_col, button_col = st.columns([5, 1], vertical_alignment="bottom")
    query = input_col.text_input(
        "Ask about the weather",
        key="query",
        placeholder="What is the weather in Dehradun?",
        label_visibility="collapsed",
    )
    submitted = button_col.form_submit_button("Search", type="primary", width="stretch")

for column, city in zip(st.columns(len(EXAMPLES)), EXAMPLES):
    column.button(city, on_click=pick_example, args=(city,), width="stretch")

if st.session_state.pop("run_example", False) or submitted:
    # Drop the previous answer so it is never shown under a new question
    st.session_state.pop("result", None)
    if not query.strip():
        st.warning("Please enter a question that names a city.")
    else:
        try:
            st.session_state["result"] = run_pipeline(query.strip())
        except Exception as error:
            st.error(f"Could not get the weather: {type(error).__name__}: {error}")

if "result" in st.session_state:
    show_result(st.session_state["result"])
