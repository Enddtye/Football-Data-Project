# app_analysis.py
# Description: Visual analysis of the football database using Streamlit.

import pandas as pd
import altair as alt
import streamlit as st
from db_helpers import color_form_sequence
from dotenv import load_dotenv
load_dotenv()


from db_helpers import (
    ORDER_MINUTES, kpis, home_away_totals, minutes_block,
    lineups, prep_minutes
)
from ui_sidebar import select_filters

# --- UI ---
st.set_page_config(page_title="Football DB — Visualization", layout="wide")
st.title("Visualization — Football DB")

# --- Left sidebar ---
league_id, team_id, season, team_name = select_filters()

# --- Analysis ---
meta, clean = kpis(team_id, season)
if meta.empty:
    st.info("No data found for this selection.")
    st.stop()

row = meta.iloc[0]
st.subheader(f"{row['team']} • {int(row['season'])} — {row['name_league']} ({row['country']})")

# KPIs: rank & points as metrics; form & note as text
cr = clean.iloc[0]
k1, k2, k3, k4 = st.columns([1,1,1.5,2])
k1.metric("Rank", str(int(row["rank"])) if pd.notna(row["rank"]) else "—")
k2.metric("Points",     str(int(row["points"])) if pd.notna(row["points"]) else "—")

form_seq_last_five = cr.get("last_5_form", "—")
k3.markdown("**Form (seq)**", unsafe_allow_html=True)
k3.markdown(color_form_sequence(form_seq_last_five), unsafe_allow_html=True)

k4.markdown(f"**Note**  \n{row.get('description','—')}")

# Yellow/Red/Goals totals
if clean.empty:
    st.write("—")
else:
    cr = clean.iloc[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Yellows / match",           str(cr.get("match_yellow_cards", 0)))
    m2.metric("Reds / match",           str(cr.get("match_red_cards", 0)))
    m3.metric("Total Goals For",     str(cr.get("goals_for_total", 0)))
    m4.metric("Total Goals Against",   str(cr.get("goals_against_total", 0)))

# Details Home/Away/Total
gfor, gag, avgf, avga = home_away_totals(team_id, season)
with st.expander("Goal & xG averages (home/away/total)"):
    c1, c2 = st.columns(2)
    if (not gfor.empty) and (not gag.empty):
        show = gfor[["home", "away", "total"]].T
        show.columns = ["Goals For"]
        show["Goals Against"] = gag[["home", "away", "total"]].T.values
        c1.dataframe(show)
    if (not avgf.empty) and (not avga.empty):
        show2 = avgf[["home", "away", "total"]].T
        show2.columns = ["xG For (avg)"]
        show2["xG Against (avg)"] = avga[["home", "away", "total"]].T.values
        c2.dataframe(show2)

# Lineups (pie chart)
lu = lineups(team_id, season)
with st.expander("Most used formations"):
    if lu.empty:
        st.write("—")
    else:
        data = lu[['formation', 'played']].copy()
        chart = alt.Chart(data).mark_arc(innerRadius=60).encode(
            theta='played',
            color='formation',
            tooltip=['formation', 'played']
        )
        st.altair_chart(chart, use_container_width=True)
        
# Forms and forms pie chart
cr = clean.iloc[0] if not clean.empty else {}
row = meta.iloc[0] if not meta.empty else {}

count_form_win  = int(cr.get("count_form_win", 0))
count_form_draw = int(cr.get("count_form_draw", 0))
count_form_loss = int(cr.get("count_form_loss", 0))
longest_streak_win  = cr.get("longest_streak_win", 0)
longest_streak_draw = cr.get("longest_streak_draw", 0)
longest_streak_loss = cr.get("longest_streak_loss", 0)
form_seq_total = row.get("form_sequence", "—")

with st.expander("Form analysis"):
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**Form (season)**", unsafe_allow_html=True)
        st.markdown(color_form_sequence(form_seq_total), unsafe_allow_html=True)
        st.metric("Longest W", str(longest_streak_win))
        st.metric("Longest D", str(longest_streak_draw))
        st.metric("Longest L", str(longest_streak_loss))

    with c2:
        total = count_form_win + count_form_draw + count_form_loss
        if total == 0:
            st.write("—")
        else:
            data = pd.DataFrame({
                "result": ["Win", "Draw", "Loss"],
                "count": [count_form_win, count_form_draw, count_form_loss]
            })
            chart = alt.Chart(data).mark_arc().encode(
                theta="count",
                color="result",
                tooltip=["result", "count"]
            )
            st.altair_chart(chart, use_container_width=True)
        

# Goals by interval
c_for, c_against = st.columns(2)
gf = minutes_block("GoalsForMinute", team_id, season)
ga = minutes_block("GoalsAgainstMinute", team_id, season)

with c_for:
    with st.expander("Goals For by minute range"):
        if gf.empty:
            st.write("—")
        else:
            chart =(
                alt.Chart(gf)
                .mark_bar(color = "green")
                .encode (
                    x=alt.X(
                        "minute_range:N",
                        sort = ORDER_MINUTES,
                        title = "Minute range" 
                    ),
                    y = alt.Y(
                        "total:Q",
                        title="number of goals scored"
                    ),
                    tooltip=["minute_range","total"]
                )
                .properties(height=400) 
            )
            st.altair_chart(chart, use_container_width=True)

with c_against:
    with st.expander("Goals Against by minute range"):
        if ga.empty:
            st.write("—")
        else:
            chart = (
                alt.Chart(ga)
                .mark_bar(color = "orange")
                .encode(
                    x=alt.X(
                        "minute_range:N",
                        sort = ORDER_MINUTES,
                        title = "Minute range"    
                    ),
                    y=alt.Y(
                        "total:Q",
                        title= "number of goals conceded"
                    ),
                    tooltip=["minute_range", "total"] 
                )
                .properties(height=400) 
            )
            st.altair_chart(chart, use_container_width=True)

# Yellow / Red cards per interval
j_card_match, r_card_match = st.columns(2)
rc = minutes_block("RedCardsMinute", team_id, season)
yc = minutes_block("YellowCardsMinute", team_id, season)

with j_card_match:
    with st.expander("Yellow cards by minute range"):
        if yc.empty:
            st.write("—")
        else:
            chart = (
                alt.Chart(yc)
                .mark_bar(color = "yellow")
                .encode(
                    x=alt.X(
                        "minute_range:N",                  
                        sort=ORDER_MINUTES,                
                        title="Minute range" 
                    ),
                    y=alt.Y(
                        "total:Q",                         
                        title="Number of red cards"   
                    ),
                    tooltip=["minute_range", "total"]      
                )
                .properties(height=300) 
            )
            st.altair_chart(chart, use_container_width=True)
            
with r_card_match:
    with st.expander("Red cards by minute range"):
        if rc.empty:
            st.write("—")
        else:
            chart = (
                alt.Chart(rc)
                .mark_bar(color = "red")
                .encode(
                    x=alt.X(
                        "minute_range:N",                  
                        sort=ORDER_MINUTES,                 
                        title="Minute range" 
                    ),
                    y=alt.Y(
                        "total:Q",                          
                        title="Number of red cards"    
                    ),
                    tooltip=["minute_range", "total"]       
                )
                .properties(height=300) 
            )
            st.altair_chart(chart, use_container_width=True)


# Yellow vs Goals conceded — curves

base_minutes = pd.DataFrame({"minute_range": ORDER_MINUTES})
ga_m = prep_minutes(ga, "buts_encaisses")
yc_m = prep_minutes(yc, "jaunes")

comp = (base_minutes
        .merge(ga_m, on="minute_range", how="left")
        .merge(yc_m, on="minute_range", how="left"))

for c in ["buts_encaisses", "jaunes"]:
    comp[c] = comp[c].fillna(0).astype(float)

comp_long = comp.melt(id_vars="minute_range", var_name="metric", value_name="valeur")
with st.expander("Yellow Cards vs Goals Against"):
    if comp_long.empty:
        st.write("—")
    else:
        chart = (
            alt.Chart(comp_long)
            .mark_area(opacity=0.7)
            .encode(
                x=alt.X(
                    "minute_range:N", 
                    sort=ORDER_MINUTES, 
                    title="Minute range"
                ),
                y=alt.Y(
                    "valeur:Q",
                    stack=None,
                    title="Total"
                ),
                color=alt.Color("metric:N", title="", legend=alt.Legend(orient="top")),
                tooltip=["minute_range", "metric", "valeur"]
            )
            .properties(height=300)
        )
        st.altair_chart(chart, use_container_width=True)

st.caption("© Streamlit • Local Football API DB")