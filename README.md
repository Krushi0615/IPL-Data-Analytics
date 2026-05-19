# 🏏 IPL Data Analytics Project

> A complete end-to-end data analytics project built on 16 seasons of Indian Premier League cricket data (2008–2023). Designed to be a strong **college final-year project**, **resume portfolio piece**, and **GitHub showcase**.

---

## 📁 Folder Structure

```
ipl_analytics/
│
├── data/                     # CSV datasets
│   ├── matches.csv           # Match-level data (756 matches)
│   └── deliveries.csv        # Ball-by-ball data (192k+ rows)
│
├── charts/                   # Auto-generated PNG charts (12 charts)
│   ├── 01_team_wins.png
│   ├── 02_top_batsmen.png
│   └── ... (12 total)
│
├── generate_data.py          # Generates realistic synthetic IPL datasets
├── analysis.py               # Core analytics functions (reusable module)
├── main.py                   # Runs all analyses → saves charts as PNG
├── app.py                    # 🌐 Streamlit interactive dashboard
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🚀 Quick Start

### 1. Clone / Download the project
```bash
git clone https://github.com/yourusername/ipl-analytics
cd ipl-analytics
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the datasets
```bash
python generate_data.py
```
> **Tip:** If you have the real Kaggle IPL dataset, just drop `matches.csv` and `deliveries.csv` into the `/data` folder and skip this step!

### 4. Run the chart pipeline
```bash
python main.py
```
All 12 charts will be saved to the `/charts` folder.

### 5. Launch the Streamlit Dashboard
```bash
streamlit run app.py
```
Opens at `http://localhost:8501` 🎉

---

## 📊 Analyses Included

| # | Analysis | Chart Type |
|---|----------|------------|
| 1 | Team-wise match wins | Horizontal Bar |
| 2 | Top 10 batsmen by runs | Vertical Bar |
| 3 | Top 10 wicket takers | Bar |
| 4 | Toss decision analysis | Pie + Bar subplot |
| 5 | Win percentage by team | Horizontal Bar |
| 6 | Top venues by matches | Bar |
| 7 | Season-wise performance | Dual-axis Line |
| 8 | Runs distribution | Histogram / Bar |
| 9 | Player strike rate | Scatter Plot |
| 10 | Boundary analysis (4s & 6s) | Grouped Bar |
| 11 | Powerplay vs Death overs | Subplot |
| 12 | Orange & Purple cap leaderboards | Dual Subplot |

---

## 🌐 Streamlit Dashboard Pages

| Page | Features |
|------|----------|
| 🏠 Overview | KPI cards, team wins, toss pie, season trend |
| 🏆 Team Analysis | Win %, toss insight, team deep-dive by season |
| 🏏 Batting | Top batsmen, strike rate scatter, boundaries, run distribution, **player comparison** |
| 🎳 Bowling | Top wicket-takers, dismissal breakdown, economy table |
| 🏟️ Venues & Seasons | Venue bar chart, area chart, team-season heatmap |
| ⚡ Powerplay & Death | PP vs Death runs, over-wise run rate |
| 🏅 Cap Leaderboards | Orange cap, Purple cap, Highest scores |
| 🔮 Match Prediction | Head-to-head predictor with H2H donut & season line chart |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| **Python 3.10+** | Core language |
| **Pandas** | Data loading, cleaning, groupby, merging |
| **NumPy** | Numerical operations |
| **Matplotlib** | Static publication-quality charts |
| **Plotly** | Interactive charts in the dashboard |
| **Streamlit** | Web dashboard framework |

---

## 📚 Key Concepts Demonstrated

- **Data cleaning** — handling missing values, filtering invalid rows
- **GroupBy aggregations** — team wins, player stats, season summaries
- **DataFrame merging** — joining deliveries with match metadata
- **Calculated metrics** — strike rate, economy rate, win percentage
- **Data visualization** — 7+ chart types with professional dark styling
- **Interactive dashboards** — Streamlit pages, filters, player comparison
- **Modular code** — separate `analysis.py` module with documented functions
- **Error handling** — file not found, assertion checks, null handling

---

## 🎓 About the Dataset

The project ships with a **synthetic dataset** that mirrors the structure of the real [Kaggle IPL dataset](https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020):

- `matches.csv` — One row per match: teams, venue, toss, winner, margin
- `deliveries.csv` — One row per ball: over, batsman, bowler, runs, dismissal

To use **real IPL data**, download from Kaggle and replace the files in `/data/`.

---

## 📝 License

MIT — free to use for academic, personal, and portfolio projects.

---

*Built with ❤️ for cricket fans and data science learners.*
