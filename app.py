"""
app.py  ──  IPL Analytics Streamlit Dashboard
==============================================
Run with:
    streamlit run app.py

Features:
    • Sidebar navigation between 8 analysis sections
    • Team selection dropdown & player comparison
    • Interactive Plotly charts (hover, zoom, filter)
    • Dark theme throughout
    • Beginner-friendly code with clear comments
"""

import os
import warnings
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import analysis as an

warnings.filterwarnings("ignore")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG  (must be the VERY FIRST Streamlit call)
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="🏏 IPL Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS (dark, modern, IPL-branded) ─────────────────────────────────
st.markdown("""
<style>
/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Segoe UI', sans-serif;
    background-color: #0d1117;
    color: #c9d1d9;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
    border-right: 1px solid #30363d;
}
section[data-testid="stSidebar"] * { color: #c9d1d9 !important; }

/* ── Metric cards ── */
[data-testid="metric-container"] {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 16px 20px;
}
[data-testid="stMetricValue"] { color: #f5a623 !important; font-size: 1.8rem !important; }
[data-testid="stMetricLabel"] { color: #8b949e !important; }

/* ── Section headings ── */
h1 { color: #f5a623 !important; font-weight: 700; }
h2 { color: #f0f6fc !important; }
h3 { color: #c9d1d9 !important; }

/* ── DataFrames ── */
.dataframe { background: #161b22; color: #c9d1d9; }

/* ── Selectbox ── */
.stSelectbox label { color: #8b949e !important; }

/* ── Divider ── */
hr { border-color: #30363d; }
</style>
""", unsafe_allow_html=True)

# ── Plotly default template ────────────────────────────────────────────────
PLOTLY_TEMPLATE = "plotly_dark"
TEAM_COLORS = {
    "Mumbai Indians":               "#004c93",
    "Chennai Super Kings":          "#f9cd05",
    "Royal Challengers Bangalore":  "#ec1c24",
    "Kolkata Knight Riders":        "#3a225d",
    "Delhi Capitals":               "#17479e",
    "Rajasthan Royals":             "#ea1a85",
    "Sunrisers Hyderabad":          "#f7a721",
    "Punjab Kings":                 "#d71920",
    "Gujarat Titans":               "#1d2951",
    "Lucknow Super Giants":         "#a0e1e6",
}


# ══════════════════════════════════════════════════════════════════════════════
#  DATA LOADING  (cached so it only runs once)
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data
def load():
    base = os.path.dirname(__file__)
    return an.load_data(
        os.path.join(base, "data", "matches.csv"),
        os.path.join(base, "data", "deliveries.csv"),
    )

try:
    matches, deliveries = load()
except FileNotFoundError:
    st.error("❌  Datasets not found. Run `python generate_data.py` first.")
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR  — Navigation & Filters
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # IPL logo / banner
    st.markdown("""
    <div style="text-align:center;padding:10px 0 20px;">
        <div style="font-size:3rem;">🏏</div>
        <div style="font-size:1.4rem;font-weight:700;color:#f5a623;
                    letter-spacing:2px;">IPL ANALYTICS</div>
        <div style="font-size:0.75rem;color:#8b949e;margin-top:4px;">
            Indian Premier League · 2008 – 2023
        </div>
    </div>
    <hr>
    """, unsafe_allow_html=True)

    page = st.radio(
        "📌 Navigate to",
        [
            "🏠 Overview",
            "🏆 Team Analysis",
            "🏏 Batting",
            "🎳 Bowling",
            "🏟️ Venues & Seasons",
            "⚡ Powerplay & Death",
            "🏅 Cap Leaderboards",
            "🔮 Match Prediction",
        ],
        label_visibility="collapsed",
    )

    st.markdown("<hr>", unsafe_allow_html=True)

    all_teams  = sorted(matches["team1"].unique().tolist())
    all_seasons = sorted(matches["season"].unique().tolist())

    st.markdown("### 🎚️ Filters")
    selected_team    = st.selectbox("Select Team", ["All Teams"] + all_teams)
    selected_seasons = st.slider("Season Range",
                                 min_value=int(all_seasons[0]),
                                 max_value=int(all_seasons[-1]),
                                 value=(int(all_seasons[0]), int(all_seasons[-1])))

# ── Apply season filter globally ──────────────────────────────────────────
mask    = matches["season"].between(*selected_seasons)
matches_f = matches[mask]
del_ids   = matches_f["id"].tolist()
del_f     = deliveries[deliveries["match_id"].isin(del_ids)]


# ══════════════════════════════════════════════════════════════════════════════
#  HELPER: KPI Row
# ══════════════════════════════════════════════════════════════════════════════
def kpi_row():
    total_matches   = len(matches_f)
    total_runs      = del_f["total_runs"].sum()
    total_sixes     = (del_f["batsman_runs"] == 6).sum()
    total_fours     = (del_f["batsman_runs"] == 4).sum()
    unique_players  = del_f["batsman"].nunique()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🏏 Matches",      f"{total_matches:,}")
    c2.metric("🏃 Total Runs",   f"{total_runs:,}")
    c3.metric("💥 Sixes",        f"{total_sixes:,}")
    c4.metric("🔴 Fours",        f"{total_fours:,}")
    c5.metric("👤 Players",      f"{unique_players:,}")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("🏏 IPL Data Analytics Dashboard")
    st.markdown(
        "> **Welcome!** This dashboard covers 16 seasons of IPL cricket (2008–2023). "
        "Use the sidebar to explore team stats, batting & bowling records, venue "
        "insights, powerplay data, and a basic match predictor."
    )
    st.markdown("---")
    kpi_row()
    st.markdown("---")

    col1, col2 = st.columns(2)

    # Team wins bar chart
    with col1:
        st.subheader("🏆 Team Wins — All Seasons")
        wins = an.team_wins(matches_f).reset_index()
        wins.columns = ["team", "wins"]
        wins["color"] = wins["team"].map(TEAM_COLORS).fillna("#8338ec")
        fig = px.bar(wins, x="wins", y="team", orientation="h",
                     color="team", color_discrete_map=TEAM_COLORS,
                     template=PLOTLY_TEMPLATE, text="wins")
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, yaxis=dict(autorange="reversed"),
                          margin=dict(l=0, r=0, t=10, b=0), height=380)
        st.plotly_chart(fig, use_container_width=True)

    # Toss decision pie
    with col2:
        st.subheader("🪙 Toss Decisions")
        toss = an.toss_analysis(matches_f)
        fig = px.pie(toss, values="count", names="toss_decision",
                     color_discrete_sequence=["#f5a623", "#00b4d8"],
                     template=PLOTLY_TEMPLATE, hole=0.45)
        fig.update_traces(textinfo="percent+label",
                          textfont_size=14,
                          marker=dict(line=dict(color="#0d1117", width=2)))
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=380)
        st.plotly_chart(fig, use_container_width=True)

    # Season line chart
    st.subheader("📅 Matches Played Per Season")
    sp = an.season_performance(matches_f)
    fig = px.line(sp, x="season", y="total_matches", markers=True,
                  color_discrete_sequence=["#f5a623"],
                  template=PLOTLY_TEMPLATE,
                  labels={"season": "Season", "total_matches": "Matches"})
    fig.update_traces(line_width=2.5, marker_size=8)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=300)
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: TEAM ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏆 Team Analysis":
    st.title("🏆 Team Analysis")
    kpi_row()
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Win Percentage by Team")
        wp = an.win_percentage(matches_f).reset_index()
        fig = px.bar(wp, x="win_pct", y="index", orientation="h",
                     color="index", color_discrete_map=TEAM_COLORS,
                     template=PLOTLY_TEMPLATE,
                     text=wp["win_pct"].apply(lambda x: f"{x:.1f}%"),
                     labels={"index": "Team", "win_pct": "Win %"})
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, yaxis=dict(autorange="reversed"),
                          margin=dict(l=0, r=0, t=10, b=0), height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Toss Winner Match Win Rate")
        toss = an.toss_analysis(matches_f)
        fig = px.bar(toss, x="toss_decision", y="win_pct",
                     color="toss_decision",
                     color_discrete_sequence=["#f5a623", "#00b4d8"],
                     template=PLOTLY_TEMPLATE,
                     text=toss["win_pct"].apply(lambda x: f"{x:.1f}%"),
                     labels={"toss_decision": "Toss Decision", "win_pct": "Win %"})
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False,
                          margin=dict(l=0, r=0, t=10, b=0), height=400)
        st.plotly_chart(fig, use_container_width=True)

    # Team-specific deep dive
    st.markdown("---")
    st.subheader("🔍 Team Deep Dive")
    team_sel = st.selectbox("Choose a team", all_teams, key="deep_dive")
    tm = matches_f[(matches_f["team1"] == team_sel) | (matches_f["team2"] == team_sel)]
    wins_tm = (tm["winner"] == team_sel).sum()
    played_tm = len(tm)

    d1, d2, d3 = st.columns(3)
    d1.metric("Matches Played", played_tm)
    d2.metric("Matches Won",    wins_tm)
    d3.metric("Win %",          f"{wins_tm/played_tm*100:.1f}%" if played_tm else "—")

    # Season-wise wins for selected team
    if played_tm > 0:
        team_season = (tm[tm["winner"] == team_sel]
                       .groupby("season").size().reset_index(name="wins"))
        fig = px.bar(team_season, x="season", y="wins",
                     color_discrete_sequence=[TEAM_COLORS.get(team_sel, "#f5a623")],
                     template=PLOTLY_TEMPLATE,
                     labels={"season": "Season", "wins": "Wins"},
                     title=f"{team_sel} — Season-Wise Wins")
        st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: BATTING
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏏 Batting":
    st.title("🏏 Batting Analysis")
    kpi_row()
    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Top Batsmen", "Strike Rate", "Boundaries", "Runs Distribution"])

    with tab1:
        n_top = st.slider("Show top N batsmen", 5, 20, 10)
        top_bat = an.top_batsmen(del_f, n=n_top)
        fig = px.bar(top_bat, x="player", y="runs",
                     color="runs", color_continuous_scale="plasma",
                     template=PLOTLY_TEMPLATE, text="runs",
                     labels={"player": "Batsman", "runs": "Runs"})
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False, height=450,
                          xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        min_b = st.slider("Minimum balls faced", 100, 500, 300)
        sr = an.player_strike_rate(del_f, min_balls=min_b).head(25)
        fig = px.scatter(sr, x="balls", y="runs", size="strike_rate",
                         color="strike_rate", hover_name="batsman",
                         color_continuous_scale="turbo",
                         template=PLOTLY_TEMPLATE,
                         labels={"balls": "Balls Faced", "runs": "Total Runs",
                                 "strike_rate": "Strike Rate"})
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        bd = an.boundary_analysis(del_f).head(12)
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Fours (4s)", x=bd["player"], y=bd["fours"],
                             marker_color="#f5a623"))
        fig.add_trace(go.Bar(name="Sixes (6s)", x=bd["player"], y=bd["sixes"],
                             marker_color="#ef476f"))
        fig.update_layout(barmode="group", template=PLOTLY_TEMPLATE,
                          height=450, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        dist = an.runs_distribution(del_f).value_counts().sort_index().reset_index()
        dist.columns = ["runs_per_ball", "count"]
        fig = px.bar(dist, x="runs_per_ball", y="count",
                     color_discrete_sequence=["#3a86ff"],
                     template=PLOTLY_TEMPLATE,
                     labels={"runs_per_ball": "Runs on a Delivery", "count": "Frequency"})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    # ── Player Comparison ────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("⚔️ Player Comparison")
    all_batsmen = sorted(del_f["batsman"].unique().tolist())
    pc1, pc2 = st.columns(2)
    p1 = pc1.selectbox("Player 1", all_batsmen, index=0)
    p2 = pc2.selectbox("Player 2", all_batsmen, index=min(1, len(all_batsmen)-1))

    def player_stats(name):
        legal = del_f[del_f["wide_runs"] == 0]
        runs  = del_f[del_f["batsman"] == name]["batsman_runs"].sum()
        balls = legal[legal["batsman"] == name].shape[0]
        sr    = round(runs / balls * 100, 2) if balls else 0
        fours = (del_f[(del_f["batsman"] == name) & (del_f["batsman_runs"] == 4)]
                 .shape[0])
        sixes = (del_f[(del_f["batsman"] == name) & (del_f["batsman_runs"] == 6)]
                 .shape[0])
        return {"Runs": runs, "Balls": balls, "SR": sr, "4s": fours, "6s": sixes}

    if p1 != p2:
        s1, s2 = player_stats(p1), player_stats(p2)
        cats = list(s1.keys())

        fig = go.Figure()
        fig.add_trace(go.Bar(name=p1, x=cats, y=list(s1.values()),
                             marker_color="#f5a623"))
        fig.add_trace(go.Bar(name=p2, x=cats, y=list(s2.values()),
                             marker_color="#00b4d8"))
        fig.update_layout(barmode="group", template=PLOTLY_TEMPLATE,
                          height=380, title=f"{p1}  vs  {p2}")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Please select two different players to compare.")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: BOWLING
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎳 Bowling":
    st.title("🎳 Bowling Analysis")
    kpi_row()
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top Wicket Takers")
        n_bowl = st.slider("Show top N bowlers", 5, 20, 10)
        wkt = an.top_wicket_takers(del_f, n=n_bowl)
        fig = px.bar(wkt, x="wickets", y="player", orientation="h",
                     color="wickets", color_continuous_scale="reds",
                     template=PLOTLY_TEMPLATE, text="wickets")
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False,
                          yaxis=dict(autorange="reversed"),
                          margin=dict(l=0, r=0, t=10, b=0), height=420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Dismissal Type Breakdown")
        dism = (del_f[del_f["player_dismissed"].notna()]
                .groupby("dismissal_kind").size()
                .sort_values(ascending=False)
                .reset_index())
        dism.columns = ["dismissal", "count"]
        fig = px.pie(dism, values="count", names="dismissal",
                     color_discrete_sequence=px.colors.qualitative.Bold,
                     template=PLOTLY_TEMPLATE, hole=0.4)
        fig.update_traces(textinfo="percent+label")
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=420)
        st.plotly_chart(fig, use_container_width=True)

    # Economy rate table
    st.subheader("📋 Economy Rate — Top Bowlers")
    legal = del_f[del_f["wide_runs"] == 0]
    eco   = (del_f.groupby("bowler")["total_runs"].sum()
               .rename("runs"))
    balls = (legal.groupby("bowler").size().rename("balls"))
    eco_df = pd.DataFrame({"runs": eco, "balls": balls}).dropna()
    eco_df = eco_df[eco_df["balls"] >= 200]
    eco_df["overs"]   = (eco_df["balls"] / 6).round(1)
    eco_df["economy"] = (eco_df["runs"] / eco_df["overs"]).round(2)
    eco_df = eco_df.sort_values("economy").head(15).reset_index()
    eco_df.rename(columns={"bowler": "Bowler", "runs": "Runs",
                            "balls": "Balls", "overs": "Overs",
                            "economy": "Economy"}, inplace=True)
    st.dataframe(eco_df[["Bowler", "Runs", "Balls", "Overs", "Economy"]],
                 use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: VENUES & SEASONS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏟️ Venues & Seasons":
    st.title("🏟️ Venues & Seasons")
    kpi_row()
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top Venues by Matches")
        venue = an.venue_analysis(matches_f, top_n=10)
        venue["short"] = venue["venue"].str.split(",").str[0]
        fig = px.bar(venue, x="matches", y="short", orientation="h",
                     color="matches", color_continuous_scale="viridis",
                     template=PLOTLY_TEMPLATE, text="matches")
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False,
                          yaxis=dict(autorange="reversed"),
                          margin=dict(l=0, r=0, t=10, b=0), height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Season-Wise Match Count")
        sp = an.season_performance(matches_f)
        fig = px.area(sp, x="season", y="total_matches",
                      color_discrete_sequence=["#f5a623"],
                      template=PLOTLY_TEMPLATE,
                      labels={"season": "Season", "total_matches": "Matches"})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🌡️ Season Heatmap — Runs Scored per Team per Season")
    d_merged = del_f.merge(matches_f[["id", "season"]], left_on="match_id", right_on="id")
    heat = (d_merged.groupby(["season", "batting_team"])["batsman_runs"]
                    .sum().reset_index())
    pivot = heat.pivot(index="batting_team", columns="season", values="batsman_runs").fillna(0)
    fig = px.imshow(pivot,
                    color_continuous_scale="YlOrRd",
                    template=PLOTLY_TEMPLATE,
                    labels={"x": "Season", "y": "Team", "color": "Runs"})
    fig.update_layout(height=420)
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: POWERPLAY & DEATH
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚡ Powerplay & Death":
    st.title("⚡ Powerplay & Death Overs")
    st.markdown(
        "> **Powerplay** = Overs 1–6 (fielding restrictions apply)  \n"
        "> **Death Overs** = Overs 17–20 (maximum aggression)"
    )
    kpi_row()
    st.markdown("---")

    pp    = an.powerplay_analysis(del_f)
    death = an.death_overs_analysis(del_f)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🟢 Avg Powerplay Runs (per match)")
        fig = px.bar(pp, x="avg_pp_runs", y="batting_team", orientation="h",
                     color="batting_team", color_discrete_map=TEAM_COLORS,
                     template=PLOTLY_TEMPLATE,
                     labels={"avg_pp_runs": "Avg Runs", "batting_team": "Team"})
        fig.update_layout(showlegend=False, yaxis=dict(autorange="reversed"), height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🔴 Total Death Over Runs")
        fig = px.bar(death, x="death_runs", y="batting_team", orientation="h",
                     color="batting_team", color_discrete_map=TEAM_COLORS,
                     template=PLOTLY_TEMPLATE,
                     labels={"death_runs": "Runs", "batting_team": "Team"})
        fig.update_layout(showlegend=False, yaxis=dict(autorange="reversed"), height=380)
        st.plotly_chart(fig, use_container_width=True)

    # Over-wise run rate line chart
    st.subheader("📈 Run Rate per Over (All Matches)")
    over_runs = (del_f.groupby("over")["total_runs"]
                      .mean()
                      .reset_index()
                      .rename(columns={"total_runs": "avg_runs"}))
    fig = px.line(over_runs, x="over", y="avg_runs", markers=True,
                  color_discrete_sequence=["#06d6a0"],
                  template=PLOTLY_TEMPLATE,
                  labels={"over": "Over", "avg_runs": "Avg Runs Per Over"})
    fig.add_vrect(x0=0.5, x1=6.5,   fillcolor="#06d6a0", opacity=0.08, line_width=0,
                  annotation_text="Powerplay", annotation_position="top left")
    fig.add_vrect(x0=16.5, x1=20.5, fillcolor="#ef476f", opacity=0.08, line_width=0,
                  annotation_text="Death", annotation_position="top right")
    fig.update_traces(line_width=2.5, marker_size=6)
    fig.update_layout(height=370)
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: CAP LEADERBOARDS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏅 Cap Leaderboards":
    st.title("🏅 Cap Leaderboards")
    st.markdown("> The **Orange Cap** goes to the season's top run-scorer. "
                "The **Purple Cap** goes to the season's top wicket-taker.")
    st.markdown("---")

    col1, col2 = st.columns(2)

    orange = an.orange_cap_leaderboard(del_f, matches_f)
    purple = an.purple_cap_leaderboard(del_f, matches_f)

    with col1:
        st.subheader("🟠 Orange Cap — Season-Wise")
        fig = px.bar(orange, x="season", y="runs",
                     text="orange_cap_holder",
                     color_discrete_sequence=["#f5a623"],
                     template=PLOTLY_TEMPLATE,
                     labels={"season": "Season", "runs": "Runs"})
        fig.update_traces(textposition="outside", textangle=-45, textfont_size=8)
        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(orange[["season", "orange_cap_holder", "runs"]].rename(
            columns={"season": "Season", "orange_cap_holder": "Player", "runs": "Runs"}),
            use_container_width=True)

    with col2:
        st.subheader("🟣 Purple Cap — Season-Wise")
        fig = px.bar(purple, x="season", y="wickets",
                     text="purple_cap_holder",
                     color_discrete_sequence=["#8338ec"],
                     template=PLOTLY_TEMPLATE,
                     labels={"season": "Season", "wickets": "Wickets"})
        fig.update_traces(textposition="outside", textangle=-45, textfont_size=8)
        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(purple[["season", "purple_cap_holder", "wickets"]].rename(
            columns={"season": "Season", "purple_cap_holder": "Player",
                     "wickets": "Wickets"}),
            use_container_width=True)

    # Highest individual score
    st.markdown("---")
    st.subheader("🚀 Top 10 Highest Individual Scores (in a match)")
    hs = an.highest_score_analysis(del_f, matches_f)
    st.dataframe(hs.head(10).rename(columns={
        "season": "Season", "match_id": "Match ID",
        "player": "Batsman", "score": "Score"}),
        use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: MATCH PREDICTION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔮 Match Prediction":
    st.title("🔮 Match Prediction (Basic)")
    st.markdown(
        "> **How it works:** We look at the historical head-to-head record "
        "between the two teams and predict the winner based on past win rates. "
        "This is a simple data-driven baseline — not a machine-learning model."
    )
    st.markdown("---")

    pc1, pc2 = st.columns(2)
    team_a = pc1.selectbox("🔵 Team A", all_teams, index=0)
    team_b = pc2.selectbox("🔴 Team B", all_teams, index=1)

    if team_a == team_b:
        st.warning("Please select two different teams.")
    else:
        result = an.head_to_head(matches_f, team_a, team_b)

        st.markdown("### 📊 Head-to-Head Record")
        m1, m2, m3 = st.columns(3)
        m1.metric(f"{team_a} Wins", result["team_a_wins"])
        m2.metric("Total Matches",  result["total"])
        m3.metric(f"{team_b} Wins", result["team_b_wins"])

        if result["total"] > 0:
            # Win share donut
            fig = go.Figure(go.Pie(
                labels=[team_a, team_b],
                values=[result["team_a_wins"], result["team_b_wins"]],
                hole=0.55,
                marker=dict(colors=[TEAM_COLORS.get(team_a, "#3a86ff"),
                                    TEAM_COLORS.get(team_b, "#ef476f")],
                            line=dict(color="#0d1117", width=2)),
                textinfo="percent+label",
                textfont_size=13,
            ))
            fig.update_layout(template=PLOTLY_TEMPLATE, height=320,
                              annotations=[dict(text="H2H", x=0.5, y=0.5,
                                                font_size=18, showarrow=False,
                                                font_color="#f5a623")])
            st.plotly_chart(fig, use_container_width=True)

            predicted = result["predicted_winner"]
            pred_color = TEAM_COLORS.get(predicted, "#f5a623")
            st.markdown(f"""
            <div style="
                background:linear-gradient(135deg,{pred_color}22,{pred_color}44);
                border:2px solid {pred_color};border-radius:16px;
                padding:20px 30px;text-align:center;margin-top:20px;">
                <div style="font-size:1rem;color:#8b949e;">🔮 Predicted Winner</div>
                <div style="font-size:2rem;font-weight:700;color:{pred_color};
                            margin:8px 0;">{predicted}</div>
                <div style="font-size:0.85rem;color:#8b949e;">
                    Based on {result['total']} historical matches
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("These teams haven't played each other in the selected season range.")

        # Season-wise H2H line chart
        if result["total"] > 5:
            st.markdown("---")
            st.subheader("📈 Season-wise H2H Wins")
            h2h_m = matches_f[
                ((matches_f["team1"] == team_a) & (matches_f["team2"] == team_b)) |
                ((matches_f["team1"] == team_b) & (matches_f["team2"] == team_a))
            ]
            a_wins = h2h_m[h2h_m["winner"] == team_a].groupby("season").size().rename(team_a)
            b_wins = h2h_m[h2h_m["winner"] == team_b].groupby("season").size().rename(team_b)
            h2h_df = pd.concat([a_wins, b_wins], axis=1).fillna(0).reset_index()
            fig = px.line(h2h_df, x="season", y=[team_a, team_b],
                          markers=True,
                          color_discrete_map={
                              team_a: TEAM_COLORS.get(team_a, "#3a86ff"),
                              team_b: TEAM_COLORS.get(team_b, "#ef476f"),
                          },
                          template=PLOTLY_TEMPLATE,
                          labels={"season": "Season", "value": "Wins"})
            fig.update_traces(line_width=2.5, marker_size=8)
            fig.update_layout(height=340)
            st.plotly_chart(fig, use_container_width=True)

# ── Footer ─────────────────────────────────────────────────────────────────
st.markdown("""
<hr>
<div style="text-align:center;color:#8b949e;font-size:0.8rem;padding:10px 0;">
    🏏 IPL Analytics Dashboard &nbsp;|&nbsp; Built with Python, Pandas, Plotly & Streamlit
    &nbsp;|&nbsp; Data: 2008–2023
</div>
""", unsafe_allow_html=True)
