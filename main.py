"""
main.py
=======
IPL Data Analytics — Complete Visualization Pipeline
======================================================
Runs every analysis function from analysis.py and saves
publication-quality charts to the /charts folder.

Run with:
    python main.py

All charts are saved as PNG files you can include in your
GitHub README or project report.
"""

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")                     # headless backend for script mode
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch

import analysis as an

warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(__file__)
DATA_DIR   = os.path.join(BASE_DIR, "data")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

# ── Global dark theme ─────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "#0d1117",
    "axes.facecolor":    "#161b22",
    "axes.edgecolor":    "#30363d",
    "axes.labelcolor":   "#c9d1d9",
    "axes.titlecolor":   "#f0f6fc",
    "axes.titlesize":    14,
    "axes.labelsize":    11,
    "xtick.color":       "#8b949e",
    "ytick.color":       "#8b949e",
    "text.color":        "#c9d1d9",
    "grid.color":        "#21262d",
    "grid.linestyle":    "--",
    "grid.alpha":        0.6,
    "legend.facecolor":  "#21262d",
    "legend.edgecolor":  "#30363d",
    "font.family":       "DejaVu Sans",
    "figure.dpi":        120,
})

# IPL colour palette
IPL_COLORS = [
    "#f5a623", "#e84393", "#00b4d8", "#06d6a0",
    "#ef476f", "#ffd166", "#118ab2", "#073b4c",
    "#8338ec", "#3a86ff",
]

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

def save(fig, name: str):
    """Save figure and close it cleanly."""
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✅  Saved → charts/{name}")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 1 — Team Wins (Horizontal Bar)
# ══════════════════════════════════════════════════════════════════════════════
def plot_team_wins(matches):
    wins = an.team_wins(matches)
    colors = [TEAM_COLORS.get(t, "#f5a623") for t in wins.index]

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.barh(wins.index, wins.values, color=colors, edgecolor="none", height=0.65)

    # Value labels
    for bar, val in zip(bars, wins.values):
        ax.text(val + 1, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", ha="left", fontsize=10, color="#f0f6fc")

    ax.set_xlabel("Number of Wins", labelpad=8)
    ax.set_title("🏆  Team-Wise Match Wins — All Seasons", pad=15, fontsize=16, fontweight="bold")
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "01_team_wins.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 2 — Top 10 Batsmen (Vertical Bar with gradient effect)
# ══════════════════════════════════════════════════════════════════════════════
def plot_top_batsmen(deliveries):
    df = an.top_batsmen(deliveries, n=10)

    fig, ax = plt.subplots(figsize=(13, 6))
    colors = IPL_COLORS[:len(df)]
    bars = ax.bar(df["player"], df["runs"], color=colors, edgecolor="none", width=0.6)

    for bar, val in zip(bars, df["runs"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 30,
                f"{val:,}", ha="center", va="bottom", fontsize=9, color="#f0f6fc")

    ax.set_title("🏏  Top 10 Batsmen by Total Runs", pad=15, fontsize=16, fontweight="bold")
    ax.set_ylabel("Total Runs")
    ax.set_xticklabels(df["player"], rotation=30, ha="right", fontsize=9)
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "02_top_batsmen.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 3 — Top 10 Wicket Takers
# ══════════════════════════════════════════════════════════════════════════════
def plot_wicket_takers(deliveries):
    df = an.top_wicket_takers(deliveries, n=10)

    fig, ax = plt.subplots(figsize=(13, 6))
    colors = ["#ef476f"] * len(df)
    bars = ax.bar(df["player"], df["wickets"], color=colors, edgecolor="none", width=0.6)

    for bar, val in zip(bars, df["wickets"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                str(val), ha="center", va="bottom", fontsize=9, color="#f0f6fc")

    ax.set_title("🎳  Top 10 Wicket Takers — All Seasons", pad=15, fontsize=16, fontweight="bold")
    ax.set_ylabel("Wickets")
    ax.set_xticklabels(df["player"], rotation=30, ha="right", fontsize=9)
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "03_top_wicket_takers.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 4 — Toss Decision Analysis (Pie + Bar Subplot)
# ══════════════════════════════════════════════════════════════════════════════
def plot_toss_analysis(matches):
    df = an.toss_analysis(matches)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # Pie chart — toss decisions
    wedge_colors = ["#f5a623", "#00b4d8"]
    ax1.pie(df["count"], labels=df["toss_decision"], autopct="%1.1f%%",
            colors=wedge_colors, startangle=90,
            textprops={"color": "#f0f6fc", "fontsize": 12},
            wedgeprops={"edgecolor": "#0d1117", "linewidth": 2})
    ax1.set_title("Toss Decisions (Bat vs Field)", fontsize=13, pad=12)

    # Bar chart — win % when toss winner chose each option
    bars = ax2.bar(df["toss_decision"], df["win_pct"],
                   color=wedge_colors, edgecolor="none", width=0.4)
    for bar, val in zip(bars, df["win_pct"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                 f"{val:.1f}%", ha="center", va="bottom", fontsize=11, color="#f0f6fc")
    ax2.set_ylabel("Win % (Toss Winner)")
    ax2.set_ylim(0, 80)
    ax2.set_title("Toss Winner Win % by Decision", fontsize=13, pad=12)
    ax2.grid(axis="y", alpha=0.4)
    ax2.spines[["top","right","left","bottom"]].set_visible(False)

    fig.suptitle("🪙  Toss Decision Analysis", fontsize=16, fontweight="bold", y=1.01)
    fig.tight_layout()
    save(fig, "04_toss_analysis.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 5 — Win Percentage (Horizontal Bar)
# ══════════════════════════════════════════════════════════════════════════════
def plot_win_percentage(matches):
    df = an.win_percentage(matches)
    colors = [TEAM_COLORS.get(t, "#8338ec") for t in df.index]

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.barh(df.index, df["win_pct"], color=colors, edgecolor="none", height=0.65)

    for bar, val in zip(bars, df["win_pct"]):
        ax.text(val + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=9, color="#f0f6fc")

    ax.set_xlabel("Win Percentage (%)")
    ax.set_title("📊  Win Percentage by Team", pad=15, fontsize=16, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.grid(axis="x", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "05_win_percentage.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 6 — Venue Analysis (Bar)
# ══════════════════════════════════════════════════════════════════════════════
def plot_venue_analysis(matches):
    df = an.venue_analysis(matches, top_n=10)
    # Shorten venue names
    df["short_venue"] = df["venue"].str.split(",").str[0]

    fig, ax = plt.subplots(figsize=(13, 6))
    colors = [IPL_COLORS[i % len(IPL_COLORS)] for i in range(len(df))]
    bars = ax.bar(df["short_venue"], df["matches"], color=colors, edgecolor="none", width=0.6)

    for bar, val in zip(bars, df["matches"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                str(val), ha="center", va="bottom", fontsize=9, color="#f0f6fc")

    ax.set_title("🏟️  Top 10 Venues by Matches Played", pad=15, fontsize=16, fontweight="bold")
    ax.set_ylabel("Matches Played")
    ax.set_xticklabels(df["short_venue"], rotation=35, ha="right", fontsize=8)
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "06_venue_analysis.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 7 — Season-Wise Performance (Line Graph)
# ══════════════════════════════════════════════════════════════════════════════
def plot_season_performance(matches):
    df = an.season_performance(matches)

    fig, ax1 = plt.subplots(figsize=(14, 6))
    ax2 = ax1.twinx()

    line1 = ax1.plot(df["season"], df["total_matches"], marker="o",
                     color="#f5a623", linewidth=2.5, label="Total Matches", markersize=6)
    line2 = ax2.plot(df["season"], df["avg_margin"], marker="s",
                     color="#00b4d8", linewidth=2.5, linestyle="--",
                     label="Avg Win Margin", markersize=6)

    ax1.set_xlabel("Season", labelpad=8)
    ax1.set_ylabel("Total Matches", color="#f5a623")
    ax2.set_ylabel("Avg Win Margin (index)", color="#00b4d8")
    ax1.tick_params(axis="y", labelcolor="#f5a623")
    ax2.tick_params(axis="y", labelcolor="#00b4d8")
    ax1.set_xticks(df["season"])
    ax1.set_xticklabels(df["season"], rotation=45)

    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="upper left")
    ax1.set_title("📅  Season-Wise Performance (2008–2023)", pad=15,
                  fontsize=16, fontweight="bold")
    ax1.grid(alpha=0.4)
    fig.tight_layout()
    save(fig, "07_season_performance.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 8 — Runs Distribution (Histogram)
# ══════════════════════════════════════════════════════════════════════════════
def plot_runs_distribution(deliveries):
    data = an.runs_distribution(deliveries)

    fig, ax = plt.subplots(figsize=(10, 6))
    counts = data.value_counts().sort_index()
    bars = ax.bar(counts.index, counts.values, color="#3a86ff", edgecolor="#0d1117", width=0.6)

    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 500,
                f"{val:,}", ha="center", va="bottom", fontsize=9, color="#c9d1d9")

    ax.set_title("📈  Distribution of Runs Per Ball", pad=15, fontsize=16, fontweight="bold")
    ax.set_xlabel("Runs Scored on a Delivery")
    ax.set_ylabel("Frequency")
    ax.set_xticks([0, 1, 2, 3, 4, 5, 6])
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "08_runs_distribution.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 9 — Strike Rate (Scatter Plot)
# ══════════════════════════════════════════════════════════════════════════════
def plot_strike_rate(deliveries):
    df = an.player_strike_rate(deliveries, min_balls=300).head(20)

    fig, ax = plt.subplots(figsize=(12, 7))
    scatter = ax.scatter(df["balls"], df["runs"], c=df["strike_rate"],
                         cmap="plasma", s=120, edgecolors="#30363d", linewidths=0.5)

    cbar = plt.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label("Strike Rate", color="#c9d1d9")
    cbar.ax.yaxis.set_tick_params(color="#c9d1d9")

    for _, row in df.iterrows():
        ax.annotate(row["batsman"],
                    (row["balls"], row["runs"]),
                    textcoords="offset points", xytext=(6, 4),
                    fontsize=7, color="#c9d1d9")

    ax.set_xlabel("Balls Faced")
    ax.set_ylabel("Total Runs")
    ax.set_title("⚡  Strike Rate Analysis (Scatter) — Min 300 Balls", pad=15,
                 fontsize=16, fontweight="bold")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, "09_strike_rate_scatter.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 10 — Boundary Analysis (Grouped Bar)
# ══════════════════════════════════════════════════════════════════════════════
def plot_boundary_analysis(deliveries):
    df = an.boundary_analysis(deliveries).head(10)
    x  = np.arange(len(df))
    w  = 0.35

    fig, ax = plt.subplots(figsize=(14, 6))
    b1 = ax.bar(x - w/2, df["fours"], width=w, color="#f5a623", label="Fours (4s)", edgecolor="none")
    b2 = ax.bar(x + w/2, df["sixes"], width=w, color="#ef476f", label="Sixes (6s)", edgecolor="none")

    ax.set_xticks(x)
    ax.set_xticklabels(df["player"], rotation=30, ha="right", fontsize=9)
    ax.set_ylabel("Count")
    ax.set_title("💥  Boundary Analysis — Top 10 Players (4s & 6s)", pad=15,
                 fontsize=16, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    fig.tight_layout()
    save(fig, "10_boundary_analysis.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 11 — Powerplay vs Death Overs (Subplot grid)
# ══════════════════════════════════════════════════════════════════════════════
def plot_powerplay_death(deliveries):
    pp    = an.powerplay_analysis(deliveries).head(8)
    death = an.death_overs_analysis(deliveries).head(8)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # Powerplay
    colors = [TEAM_COLORS.get(t, "#8338ec") for t in pp["batting_team"]]
    ax1.barh(pp["batting_team"], pp["avg_pp_runs"], color=colors, edgecolor="none")
    ax1.set_title("Powerplay Avg Runs (Overs 1-6)", fontsize=13, pad=10)
    ax1.set_xlabel("Avg Runs per Match")
    ax1.invert_yaxis()
    ax1.grid(axis="x", alpha=0.4)
    ax1.spines[["top","right","left","bottom"]].set_visible(False)

    # Death overs
    colors2 = [TEAM_COLORS.get(t, "#8338ec") for t in death["batting_team"]]
    ax2.barh(death["batting_team"], death["death_runs"], color=colors2, edgecolor="none")
    ax2.set_title("Death Overs Total Runs (Overs 17-20)", fontsize=13, pad=10)
    ax2.set_xlabel("Total Runs")
    ax2.invert_yaxis()
    ax2.grid(axis="x", alpha=0.4)
    ax2.spines[["top","right","left","bottom"]].set_visible(False)

    fig.suptitle("⚾  Powerplay vs Death Overs Analysis", fontsize=16,
                 fontweight="bold", y=1.02)
    fig.tight_layout()
    save(fig, "11_powerplay_death_overs.png")


# ══════════════════════════════════════════════════════════════════════════════
#  CHART 12 — Orange & Purple Cap Leaderboard (Dual Subplot)
# ══════════════════════════════════════════════════════════════════════════════
def plot_cap_leaderboards(deliveries, matches):
    orange = an.orange_cap_leaderboard(deliveries, matches)
    purple = an.purple_cap_leaderboard(deliveries, matches)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # Orange cap
    ax1.barh(orange["season"].astype(str), orange["runs"],
             color="#f5a623", edgecolor="none")
    for i, (_, row) in enumerate(orange.iterrows()):
        ax1.text(5, i, f"  {row['orange_cap_holder']}  ({row['runs']} runs)",
                 va="center", fontsize=8, color="#0d1117", fontweight="bold")
    ax1.set_title("🟠  Orange Cap Holders by Season", fontsize=13, pad=10)
    ax1.set_xlabel("Runs Scored")
    ax1.invert_yaxis()
    ax1.spines[["top","right","left","bottom"]].set_visible(False)

    # Purple cap
    ax2.barh(purple["season"].astype(str), purple["wickets"],
             color="#8338ec", edgecolor="none")
    for i, (_, row) in enumerate(purple.iterrows()):
        ax2.text(0.2, i, f"  {row['purple_cap_holder']}  ({row['wickets']} wkts)",
                 va="center", fontsize=8, color="#f0f6fc", fontweight="bold")
    ax2.set_title("🟣  Purple Cap Holders by Season", fontsize=13, pad=10)
    ax2.set_xlabel("Wickets Taken")
    ax2.invert_yaxis()
    ax2.spines[["top","right","left","bottom"]].set_visible(False)

    fig.suptitle("🏅  Season Award Leaderboards", fontsize=16, fontweight="bold", y=1.02)
    fig.tight_layout()
    save(fig, "12_cap_leaderboards.png")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    print("\n" + "═" * 60)
    print("  🏏  IPL DATA ANALYTICS — Generating All Charts")
    print("═" * 60 + "\n")

    # ── Load data ────────────────────────────────────────────────────────────
    print("📂  Loading datasets...")
    matches, deliveries = an.load_data(
        os.path.join(DATA_DIR, "matches.csv"),
        os.path.join(DATA_DIR, "deliveries.csv"),
    )
    print(f"    matches.csv    → {len(matches):,} rows")
    print(f"    deliveries.csv → {len(deliveries):,} rows\n")

    # ── Generate charts ──────────────────────────────────────────────────────
    print("🎨  Generating charts...\n")

    plot_team_wins(matches)
    plot_top_batsmen(deliveries)
    plot_wicket_takers(deliveries)
    plot_toss_analysis(matches)
    plot_win_percentage(matches)
    plot_venue_analysis(matches)
    plot_season_performance(matches)
    plot_runs_distribution(deliveries)
    plot_strike_rate(deliveries)
    plot_boundary_analysis(deliveries)
    plot_powerplay_death(deliveries)
    plot_cap_leaderboards(deliveries, matches)

    print(f"\n🎉  All {len(os.listdir(CHARTS_DIR))} charts saved to → {CHARTS_DIR}")
    print("═" * 60 + "\n")


if __name__ == "__main__":
    main()
