"""
generate_data.py
================
Generates realistic synthetic IPL datasets (matches.csv and deliveries.csv).
This mimics the real Kaggle IPL dataset structure so all analysis code works
with real data too — just drop real CSVs into the /data folder.
"""

import pandas as pd
import numpy as np
import random
import os

# ── Reproducibility ──────────────────────────────────────────────────────────
random.seed(42)
np.random.seed(42)

# ── Constants ─────────────────────────────────────────────────────────────────
TEAMS = [
    "Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bangalore",
    "Kolkata Knight Riders", "Delhi Capitals", "Rajasthan Royals",
    "Sunrisers Hyderabad", "Punjab Kings", "Gujarat Titans",
    "Lucknow Super Giants",
]

VENUES = [
    "Wankhede Stadium, Mumbai", "MA Chidambaram Stadium, Chennai",
    "Eden Gardens, Kolkata", "M Chinnaswamy Stadium, Bangalore",
    "Arun Jaitley Stadium, Delhi", "Sawai Mansingh Stadium, Jaipur",
    "Rajiv Gandhi International Stadium, Hyderabad",
    "Punjab Cricket Association Stadium, Mohali",
    "Narendra Modi Stadium, Ahmedabad", "BRSABV Ekana Cricket Stadium, Lucknow",
]

TEAM_VENUES = {
    "Mumbai Indians": "Wankhede Stadium, Mumbai",
    "Chennai Super Kings": "MA Chidambaram Stadium, Chennai",
    "Kolkata Knight Riders": "Eden Gardens, Kolkata",
    "Royal Challengers Bangalore": "M Chinnaswamy Stadium, Bangalore",
    "Delhi Capitals": "Arun Jaitley Stadium, Delhi",
    "Rajasthan Royals": "Sawai Mansingh Stadium, Jaipur",
    "Sunrisers Hyderabad": "Rajiv Gandhi International Stadium, Hyderabad",
    "Punjab Kings": "Punjab Cricket Association Stadium, Mohali",
    "Gujarat Titans": "Narendra Modi Stadium, Ahmedabad",
    "Lucknow Super Giants": "BRSABV Ekana Cricket Stadium, Lucknow",
}

# Batsmen pool per team (top 4 + middle order)
BATSMEN = {
    "Mumbai Indians":        ["Rohit Sharma","Ishan Kishan","Suryakumar Yadav","Tilak Varma","Hardik Pandya","Tim David","Nehal Wadhera"],
    "Chennai Super Kings":   ["Ruturaj Gaikwad","Devon Conway","Ajinkya Rahane","Shivam Dube","MS Dhoni","Ambati Rayudu","Ravindra Jadeja"],
    "Royal Challengers Bangalore": ["Virat Kohli","Faf du Plessis","Glenn Maxwell","Rajat Patidar","Dinesh Karthik","Shahbaz Ahmed","Anuj Rawat"],
    "Kolkata Knight Riders": ["Shreyas Iyer","Venkatesh Iyer","Andre Russell","Sunil Narine","Rinku Singh","Nitish Rana","Jason Roy"],
    "Delhi Capitals":        ["David Warner","Prithvi Shaw","Rishabh Pant","Mitchell Marsh","Axar Patel","Rovman Powell","Yash Dhull"],
    "Rajasthan Royals":      ["Jos Buttler","Yashasvi Jaiswal","Sanju Samson","Devdutt Padikkal","Shimron Hetmyer","Riyan Parag","Dhruv Jurel"],
    "Sunrisers Hyderabad":   ["Abhishek Sharma","Travis Head","Aiden Markram","Heinrich Klaasen","Abdul Samad","Shahbaz Ahmed","Glenn Phillips"],
    "Punjab Kings":          ["Shikhar Dhawan","Jonny Bairstow","Liam Livingstone","Sam Curran","Jitesh Sharma","Rishi Dhawan","Shahrukh Khan"],
    "Gujarat Titans":        ["Shubman Gill","Wriddhiman Saha","Sai Sudharsan","David Miller","Hardik Pandya","Abhinav Manohar","Vijay Shankar"],
    "Lucknow Super Giants":  ["KL Rahul","Quinton de Kock","Deepak Hooda","Nicholas Pooran","Marcus Stoinis","Ayush Badoni","Krunal Pandya"],
}

BOWLERS = {
    "Mumbai Indians":        ["Jasprit Bumrah","Piyush Chawla","Arshad Khan","Jason Behrendorff","Akash Madhwal"],
    "Chennai Super Kings":   ["Deepak Chahar","Tushar Deshpande","Matheesha Pathirana","Moeen Ali","Ravindra Jadeja"],
    "Royal Challengers Bangalore": ["Mohammed Siraj","Harshal Patel","Josh Hazlewood","Wanindu Hasaranga","Karn Sharma"],
    "Kolkata Knight Riders": ["Pat Cummins","Varun Chakravarthy","Tim Southee","Shardul Thakur","Sunil Narine"],
    "Delhi Capitals":        ["Anrich Nortje","Khaleel Ahmed","Kuldeep Yadav","Ishant Sharma","Axar Patel"],
    "Rajasthan Royals":      ["Trent Boult","Yuzvendra Chahal","Sandeep Sharma","Jason Holder","Ravichandran Ashwin"],
    "Sunrisers Hyderabad":   ["Bhuvneshwar Kumar","T Natarajan","Mayank Markande","Umran Malik","Fazalhaq Farooqi"],
    "Punjab Kings":          ["Arshdeep Singh","Rahul Chahar","Nathan Ellis","Kagiso Rabada","Harpreet Brar"],
    "Gujarat Titans":        ["Mohammed Shami","Alzarri Joseph","Rashid Khan","Noor Ahmad","Mohit Sharma"],
    "Lucknow Super Giants":  ["Avesh Khan","Mohsin Khan","Ravi Bishnoi","Mark Wood","Yash Thakur"],
}

SEASONS = list(range(2008, 2024))


def simulate_innings(batting_team, bowling_team, powerplay=True):
    """Simulate ball-by-ball delivery data for one innings."""
    batsmen = BATSMEN[batting_team].copy()
    bowlers  = BOWLERS[bowling_team].copy()

    deliveries = []
    wickets = 0
    total_runs = 0
    striker_idx = 0
    non_striker_idx = 1
    ball_no = 0

    for over in range(20):
        bowler = bowlers[over % len(bowlers)]
        legal_balls = 0
        while legal_balls < 6:
            ball_no += 1
            is_wide = random.random() < 0.04
            is_noball = (not is_wide) and random.random() < 0.02

            # Run generation (weighted toward low scores)
            if is_wide or is_noball:
                runs_batter = 0
                extras = 1
                extra_type = "wides" if is_wide else "noballs"
                total_extra = 1
            else:
                legal_balls += 1
                extras = 0
                extra_type = None
                total_extra = 0
                # Weighted run distribution
                run_weights = [35, 30, 10, 5, 5, 5, 10]  # 0,1,2,3,4,dot(miss),6
                runs_batter = random.choices([0,1,2,3,4,0,6], weights=run_weights)[0]

            # Wicket
            is_wicket = 0
            wicket_kind = None
            player_out = None
            if not is_wide and not is_noball and runs_batter == 0 and random.random() < 0.06 and wickets < 9:
                is_wicket = 1
                wicket_kind = random.choice(["caught","bowled","lbw","run out","stumped"])
                player_out = batsmen[striker_idx] if striker_idx < len(batsmen) else "Unknown"
                wickets += 1

            deliveries.append({
                "over": over + 1,
                "ball": legal_balls if not (is_wide or is_noball) else legal_balls + 0.5,
                "batsman": batsmen[striker_idx] if striker_idx < len(batsmen) else "Tail-ender",
                "non_striker": batsmen[non_striker_idx] if non_striker_idx < len(batsmen) else "Tail-ender",
                "bowler": bowler,
                "is_super_over": 0,
                "wide_runs": 1 if is_wide else 0,
                "bye_runs": 0,
                "legbye_runs": 0,
                "noball_runs": 1 if is_noball else 0,
                "penalty_runs": 0,
                "batsman_runs": runs_batter,
                "extra_runs": total_extra,
                "total_runs": runs_batter + total_extra,
                "player_dismissed": player_out,
                "dismissal_kind": wicket_kind,
                "fielder": random.choice(BATSMEN[bowling_team]) if wicket_kind in ["caught","run out"] else None,
            })
            total_runs += runs_batter + total_extra

            # Rotate strike on odd runs
            if runs_batter % 2 == 1:
                striker_idx, non_striker_idx = non_striker_idx, striker_idx
            if is_wicket:
                striker_idx = min(wickets + 1, len(batsmen) - 1)

            if wickets >= 10:
                break
        if over == 5:
            pass  # powerplay end marker (no action needed)
        if wickets >= 10:
            break

    return deliveries, total_runs


def generate_matches(n_matches=756):
    """Generate n_matches rows mimicking matches.csv structure."""
    matches = []
    match_id = 1

    for season in SEASONS:
        season_teams = TEAMS.copy()
        random.shuffle(season_teams)
        # ~14 group matches per team → ~70 matches/season
        n_season = random.randint(55, 74)

        for _ in range(n_season):
            team1, team2 = random.sample(season_teams, 2)
            venue = TEAM_VENUES.get(team1, random.choice(VENUES))
            toss_winner = random.choice([team1, team2])
            toss_decision = random.choice(["bat", "field"])
            batting_first = team1 if (toss_winner == team1 and toss_decision == "bat") or \
                                      (toss_winner == team2 and toss_decision == "field") else team2
            bowling_first = team2 if batting_first == team1 else team1

            # Win probability slightly biased toward toss winner
            win_prob_t1 = 0.55 if toss_winner == team1 else 0.45
            winner = team1 if random.random() < win_prob_t1 else team2
            result = random.choice(["runs", "wickets"])
            result_margin = random.randint(1, 99) if result == "runs" else random.randint(1, 9)

            matches.append({
                "id": match_id,
                "season": season,
                "city": venue.split(",")[-1].strip(),
                "date": f"{season}-04-{random.randint(1,30):02d}",
                "team1": team1,
                "team2": team2,
                "toss_winner": toss_winner,
                "toss_decision": toss_decision,
                "result": result,
                "dl_applied": 0,
                "winner": winner,
                "win_by_runs": result_margin if result == "runs" else 0,
                "win_by_wickets": result_margin if result == "wickets" else 0,
                "player_of_match": random.choice(BATSMEN[winner]),
                "venue": venue,
                "umpire1": "Umpire A",
                "umpire2": "Umpire B",
            })
            match_id += 1
            if match_id > n_matches:
                break
        if match_id > n_matches:
            break

    return pd.DataFrame(matches)


def generate_deliveries(matches_df):
    """Generate delivery-level data for every match."""
    all_deliveries = []

    for _, match in matches_df.iterrows():
        mid = match["id"]
        team1, team2 = match["team1"], match["team2"]

        for innings_no, (bat, bowl) in enumerate([(team1, team2), (team2, team1)], 1):
            rows, _ = simulate_innings(bat, bowl)
            for row in rows:
                row["match_id"] = mid
                row["inning"] = innings_no
                row["batting_team"] = bat
                row["bowling_team"] = bowl
                all_deliveries.append(row)

    return pd.DataFrame(all_deliveries)


def main():
    out = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(out, exist_ok=True)

    print("⏳  Generating matches.csv ...")
    matches_df = generate_matches(756)
    matches_df.to_csv(f"{out}/matches.csv", index=False)
    print(f"✅  matches.csv  → {len(matches_df)} rows")

    print("⏳  Generating deliveries.csv (this may take ~30 s) ...")
    deliveries_df = generate_deliveries(matches_df)
    deliveries_df.to_csv(f"{out}/deliveries.csv", index=False)
    print(f"✅  deliveries.csv → {len(deliveries_df)} rows")


if __name__ == "__main__":
    main()
