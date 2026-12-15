import pandas as pd
import streamlit as st

st.set_page_config(page_title="FPL Player Insights", layout="wide")
st.title("FPL Player Insights 2026/27")


@st.cache_data
def load(name):
    return pd.read_csv(f"data/processed/{name}.csv")


players = load("players")
form = load("form")
xg = load("xg")

tab1, tab2, tab3 = st.tabs(["Players", "Form & trends", "Goals vs xG"])

with tab1:
    position = st.selectbox("Position", ["All", "GKP", "DEF", "MID", "FWD"])
    max_price = st.slider("Max price (£m)", 4.0, 15.0, 15.0, 0.1)
    view = players[players["price"] <= max_price]
    if position != "All":
        view = view[view["position"] == position]
    st.dataframe(view.sort_values("total_points", ascending=False), hide_index=True)

with tab2:
    st.caption("Average points: last 5 gameweeks vs the 5 before")
    cols = ["web_name", "club", "position", "price", "recent_avg", "change"]
    left, right = st.columns(2)
    left.subheader("Rising")
    left.dataframe(form.sort_values("change", ascending=False).head(15)[cols], hide_index=True)
    right.subheader("Falling")
    right.dataframe(form.sort_values("change").head(15)[cols], hide_index=True)

with tab3:
    st.caption("Goals minus expected goals. Positive means scoring above chances created.")
    cols = ["web_name", "club", "goals_scored", "expected_goals", "goals_minus_xg"]
    left, right = st.columns(2)
    left.subheader("Above xG")
    left.dataframe(xg.sort_values("goals_minus_xg", ascending=False).head(15)[cols], hide_index=True)
    right.subheader("Below xG")
    right.dataframe(xg.sort_values("goals_minus_xg").head(15)[cols], hide_index=True)