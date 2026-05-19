"""
analysis.py
===========
Core IPL Data Analytics module.

This file contains clean, well-commented functions for every analysis
required in the project.  Each function:
  - accepts pre-loaded DataFrames (so loading happens once)
  - returns a processed DataFrame / Series ready for plotting
  - includes a docstring explaining the logic

Beginner tip: read the docstring of each function before looking at the code.
"""

import pandas as pd
import numpy as np


# ══════════════════════════════════════════════════════════════════════════════
#  1.  DATA LOADING & VALIDATION
# ══════════════════════════════════════════════════════════════════════════════

def load_data(matches_path: str, deliveries_path: str):
    """
    Load and lightly validate the two CSV datasets.

    Parameters
    ----------
    matches_path    : path to matches.csv
    deliveries_path : path to deliveries.csv

    Returns
    -------
    (matches_df, deliveries_df) as a tuple of DataFrames
    """
    try:
        matches    = pd.read_csv(matches_path)
        deliveries = pd.read_csv(deliveries_path)
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Dataset not found: {e}") from e

    # Basic sanity checks
    required_match_cols = ["id", "season", "team1", "team2", "winner",
                           "toss_winner", "toss_decision", "venue"]
    required_del_cols   = ["match_id", "inning", "batting_team", "bowling_team",
                           "over", "batsman", "bowler", "batsman_runs",
                           "total_runs"]
    for col in required_match_cols:
        assert col in matches.columns, f"Missing column in matches: {col}"
    for col in required_del_cols:
        assert col in deliveries.columns, f"Missing column in deliveries: {col}"

    # Drop rows with no winner (Super-overs, abandoned matches, etc.)
    matches = matches.dropna(subset=["winner"])
    return matches, deliveries


# ══════════════════════════════════════════════════════════════════════════════
#  2.  TEAM-WISE ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def team_wins(matches: pd.DataFrame) -> pd.Series:
    """
    Count total match wins per team across all seasons.

    Logic: group the matches DataFrame by 'winner' and count rows.
    Sort descending so the most successful team comes first.
    """
    wins = (matches.groupby("winner")
                   .size()
                   .sort_values(ascending=False)
                   .rename("wins"))
    return wins


def win_percentage(matches: pd.DataFrame) -> pd.DataFrame:
    """
    Compute win percentage for every team.

    Formula:  win_pct = (wins / total_matches_played) × 100

    A team's total matches = number of times it appeared as team1 OR team2.
    """
    wins   = matches["winner"].value_counts().rename("wins")
    played = (pd.concat([matches["team1"], matches["team2"]])
                .value_counts()
                .rename("played"))

    df = pd.DataFrame({"wins": wins, "played": played}).dropna()
    df["win_pct"] = (df["wins"] / df["played"] * 100).round(2)
    return df.sort_values("win_pct", ascending=False)


def toss_analysis(matches: pd.DataFrame) -> pd.DataFrame:
    """
    Analyse toss decisions (bat vs field) and whether the toss winner
    also won the match.

    Returns a DataFrame with columns:
        toss_decision | count | toss_winner_won
    """
    df = matches.copy()
    df["toss_winner_won"] = df["toss_winner"] == df["winner"]

    summary = (df.groupby("toss_decision")
                 .agg(count=("id", "count"),
                      toss_winner_won=("toss_winner_won", "sum"))
                 .reset_index())
    summary["win_pct"] = (summary["toss_winner_won"] / summary["count"] * 100).round(1)
    return summary


# ══════════════════════════════════════════════════════════════════════════════
#  3.  BATTING ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def top_batsmen(deliveries: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Return the top-n batsmen by total runs scored (excluding extras).

    We use 'batsman_runs' which counts only runs credited to the batter
    (not wides/no-balls that go as extras).
    """
    runs = (deliveries.groupby("batsman")["batsman_runs"]
                      .sum()
                      .sort_values(ascending=False)
                      .head(n)
                      .reset_index()
                      .rename(columns={"batsman": "player",
                                       "batsman_runs": "runs"}))
    return runs


def player_strike_rate(deliveries: pd.DataFrame, min_balls: int = 200) -> pd.DataFrame:
    """
    Compute strike rate for batsmen with at least `min_balls` faced.

    Strike Rate = (total runs / balls faced) × 100

    We exclude wide deliveries from balls faced since they don't count.
    """
    # Only legal deliveries for ball count
    legal = deliveries[deliveries["wide_runs"] == 0]

    balls  = legal.groupby("batsman").size().rename("balls")
    runs   = legal.groupby("batsman")["batsman_runs"].sum().rename("runs")

    sr_df  = pd.DataFrame({"balls": balls, "runs": runs})
    sr_df  = sr_df[sr_df["balls"] >= min_balls]
    sr_df["strike_rate"] = (sr_df["runs"] / sr_df["balls"] * 100).round(2)
    return sr_df.sort_values("strike_rate", ascending=False).reset_index()


def boundary_analysis(deliveries: pd.DataFrame) -> pd.DataFrame:
    """
    Count fours (4) and sixes (6) per batsman.

    Useful for understanding aggressive vs conservative batters.
    """
    fours  = deliveries[deliveries["batsman_runs"] == 4].groupby("batsman").size()
    sixes  = deliveries[deliveries["batsman_runs"] == 6].groupby("batsman").size()

    df = pd.DataFrame({"fours": fours, "sixes": sixes}).fillna(0).astype(int)
    df["total_boundaries"] = df["fours"] + df["sixes"]
    df = df.sort_values("total_boundaries", ascending=False).head(15).reset_index()
    df.rename(columns={"batsman": "player"}, inplace=True)
    return df


def orange_cap_leaderboard(deliveries: pd.DataFrame,
                            matches: pd.DataFrame) -> pd.DataFrame:
    """
    Orange Cap = most runs in a single season.

    We merge deliveries → matches to get the season, then find the
    top scorer per season.
    """
    d = deliveries.merge(matches[["id", "season"]], left_on="match_id", right_on="id")
    season_runs = (d.groupby(["season", "batsman"])["batsman_runs"]
                    .sum()
                    .reset_index()
                    .sort_values(["season", "batsman_runs"], ascending=[True, False]))
    orange = season_runs.groupby("season").first().reset_index()
    orange.rename(columns={"batsman": "orange_cap_holder",
                           "batsman_runs": "runs"}, inplace=True)
    return orange


def highest_score_analysis(deliveries: pd.DataFrame,
                            matches: pd.DataFrame) -> pd.DataFrame:
    """
    Find the highest individual score (by a single batsman in one match).
    """
    score = (deliveries.groupby(["match_id", "batsman"])["batsman_runs"]
                       .sum()
                       .reset_index()
                       .sort_values("batsman_runs", ascending=False)
                       .head(20))
    score = score.merge(matches[["id", "season"]], left_on="match_id", right_on="id")
    score.rename(columns={"batsman": "player", "batsman_runs": "score"}, inplace=True)
    return score[["season", "match_id", "player", "score"]]


def runs_distribution(deliveries: pd.DataFrame) -> pd.Series:
    """
    Return per-ball run values for histogram plotting.
    Useful to see how often batters score 0, 1, 2, 3, 4, 6 on each ball.
    """
    return deliveries["batsman_runs"]


# ══════════════════════════════════════════════════════════════════════════════
#  4.  BOWLING ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def top_wicket_takers(deliveries: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Return top-n bowlers by wicket count.

    We only count legitimate wickets (not run-outs which are not credited
    to the bowler).  Dismissal kinds that credit the bowler:
        caught, bowled, lbw, stumped, caught and bowled, hit wicket
    """
    # Deliveries where a wicket fell AND the bowler gets credit
    bowler_wickets = ["caught", "bowled", "lbw", "stumped",
                      "caught and bowled", "hit wicket"]

    wkt = deliveries[
        (deliveries["player_dismissed"].notna()) &
        (deliveries["dismissal_kind"].isin(bowler_wickets))
    ]
    wickets = (wkt.groupby("bowler")
                  .size()
                  .sort_values(ascending=False)
                  .head(n)
                  .reset_index()
                  .rename(columns={"bowler": "player", 0: "wickets"}))
    wickets.columns = ["player", "wickets"]
    return wickets


def purple_cap_leaderboard(deliveries: pd.DataFrame,
                            matches: pd.DataFrame) -> pd.DataFrame:
    """
    Purple Cap = most wickets in a single season.
    Same idea as orange cap but for bowlers.
    """
    bowler_wickets = ["caught", "bowled", "lbw", "stumped",
                      "caught and bowled", "hit wicket"]
    wkt = deliveries[
        (deliveries["player_dismissed"].notna()) &
        (deliveries["dismissal_kind"].isin(bowler_wickets))
    ]
    d = wkt.merge(matches[["id", "season"]], left_on="match_id", right_on="id")
    season_wkts = (d.groupby(["season", "bowler"])
                    .size()
                    .reset_index(name="wickets")
                    .sort_values(["season", "wickets"], ascending=[True, False]))
    purple = season_wkts.groupby("season").first().reset_index()
    purple.rename(columns={"bowler": "purple_cap_holder"}, inplace=True)
    return purple


# ══════════════════════════════════════════════════════════════════════════════
#  5.  VENUE & SEASON ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def venue_analysis(matches: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """
    Count matches played at each venue and find the winning pattern.
    """
    venue_counts = (matches.groupby("venue")
                           .size()
                           .sort_values(ascending=False)
                           .head(top_n)
                           .reset_index()
                           .rename(columns={0: "matches"}))
    venue_counts.columns = ["venue", "matches"]
    return venue_counts


def season_performance(matches: pd.DataFrame) -> pd.DataFrame:
    """
    For each season return:
        - total matches played
        - average win margin (runs + wickets combined — normalised)
        - number of unique teams that played
    """
    df = matches.copy()
    df["win_margin"] = df["win_by_runs"] + df["win_by_wickets"] * 10  # rough normalisation

    summary = df.groupby("season").agg(
        total_matches=("id", "count"),
        avg_margin=("win_margin", "mean"),
        unique_teams=("winner", "nunique"),
    ).reset_index()
    return summary


# ══════════════════════════════════════════════════════════════════════════════
#  6.  ADVANCED: POWERPLAY & DEATH OVERS
# ══════════════════════════════════════════════════════════════════════════════

def powerplay_analysis(deliveries: pd.DataFrame) -> pd.DataFrame:
    """
    Powerplay = overs 1-6.
    Returns average runs per team in powerplay and wickets lost.
    """
    pp = deliveries[deliveries["over"].between(1, 6)]
    runs = pp.groupby("batting_team")["total_runs"].sum().rename("pp_runs")
    wkts = (pp[pp["player_dismissed"].notna()]
              .groupby("batting_team")
              .size()
              .rename("pp_wickets"))
    df = pd.concat([runs, wkts], axis=1).fillna(0).astype({"pp_wickets": int})
    matches_count = deliveries["match_id"].nunique()
    df["avg_pp_runs"] = (df["pp_runs"] / matches_count).round(2)
    return df.sort_values("avg_pp_runs", ascending=False).reset_index()


def death_overs_analysis(deliveries: pd.DataFrame) -> pd.DataFrame:
    """
    Death overs = overs 17-20.
    Returns total runs and wickets in death overs per team.
    """
    death = deliveries[deliveries["over"].between(17, 20)]
    runs  = death.groupby("batting_team")["total_runs"].sum().rename("death_runs")
    wkts  = (death[death["player_dismissed"].notna()]
               .groupby("batting_team")
               .size()
               .rename("death_wickets"))
    df = pd.concat([runs, wkts], axis=1).fillna(0).astype({"death_wickets": int})
    return df.sort_values("death_runs", ascending=False).reset_index()


# ══════════════════════════════════════════════════════════════════════════════
#  7.  MATCH PREDICTION (BASIC)
# ══════════════════════════════════════════════════════════════════════════════

def head_to_head(matches: pd.DataFrame, team_a: str, team_b: str) -> dict:
    """
    Simple head-to-head record between two teams.
    Returns a dict with wins for each side and the predicted winner
    (team with higher historical win rate).
    """
    h2h = matches[
        ((matches["team1"] == team_a) & (matches["team2"] == team_b)) |
        ((matches["team1"] == team_b) & (matches["team2"] == team_a))
    ]
    total = len(h2h)
    if total == 0:
        return {"team_a": team_a, "team_b": team_b,
                "team_a_wins": 0, "team_b_wins": 0,
                "total": 0, "predicted_winner": "Not enough data"}

    a_wins = (h2h["winner"] == team_a).sum()
    b_wins = (h2h["winner"] == team_b).sum()
    predicted = team_a if a_wins >= b_wins else team_b
    return {
        "team_a": team_a, "team_b": team_b,
        "team_a_wins": int(a_wins), "team_b_wins": int(b_wins),
        "total": int(total),
        "predicted_winner": predicted,
    }
