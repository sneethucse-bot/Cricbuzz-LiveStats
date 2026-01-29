import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import requests

st.set_page_config(page_title="Cricket SQL Analytics", layout="wide")
st.title("🧮 Cricket SQL Analytics & Practice Queries")
st.caption("Execute 25 real-world cricket analytics queries from Beginner → Advanced levels")

# -------------------------------
# MySQL Connection
# -------------------------------
MYSQL_USER = "root"
MYSQL_PASSWORD = "Letmelogintosql1@#"
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
DB_NAME = "cricbuzz_db"

password_encoded = quote_plus(MYSQL_PASSWORD)
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{password_encoded}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}")

# -------------------------------
# Optional: Refresh Live Players
# -------------------------------
CRICBUZZ_API_KEY = "8c38624685msh04cee3a8240474cp1fb304jsn3bd87d9de1a7"
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"
HEADERS = {"X-RapidAPI-Key": CRICBUZZ_API_KEY, "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"}

def get_live_players():
    try:
        res = requests.get(f"{BASE_URL}/matches/v1/live", headers=HEADERS, timeout=10)
        res.raise_for_status()
        data = res.json()
    except:
        return []

    players = []
    for match_type in data.get("typeMatches", []):
        for series in match_type.get("seriesMatches", []):
            for m in series.get("seriesAdWrapper", {}).get("matches", []):
                for team in m.get("matchInfo", {}).get("teamInfo", []):
                    team_name = team.get("teamName")
                    for p in team.get("playerDetails", []):
                        players.append({
                            "full_name": p.get("fullName"),
                            "country": team_name,
                            "role": p.get("role", "Unknown"),
                            "batting_style": p.get("battingStyle"),
                            "bowling_style": p.get("bowlingStyle")
                        })
    return players

def insert_players(players):
    if not players:
        return
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT IGNORE INTO players
                (full_name, country, role, batting_style, bowling_style)
                VALUES (:full_name, :country, :role, :batting_style, :bowling_style)
            """), players
        )

if st.button("🔄 Refresh Live Players"):
    live_players = get_live_players()
    insert_players(live_players)
    #st.success(f"Inserted/updated {len(live_players)} live players.")

# -------------------------------
# SQL Queries Dictionary (All 25)
# -------------------------------
SQL_QUERIES = {
    # Beginner
    "Q1 | Indian Players": """
     SELECT
    full_name,
    role,
    MAX(batting_style) AS batting_style,
    MAX(bowling_style) AS bowling_style
    FROM players
    WHERE country = 'India'
    GROUP BY full_name, role
    ORDER BY full_name;

    """,
    "Q2 | Matches in Last 7 Days": """
        SELECT description, team1, team2, venue, match_date
        FROM matches
        WHERE match_date >= CURRENT_DATE - INTERVAL 7 DAY
        ORDER BY match_date DESC;
    """,
    "Q3 | Top 10 ODI Run Scorers": """
        SELECT p.full_name,
               SUM(ps.runs) AS total_runs,
               AVG(ps.batting_avg) AS batting_avg,
               COUNT(CASE WHEN ps.runs >= 100 THEN 1 END) AS centuries
        FROM player_stats ps
        JOIN players p ON p.player_id = ps.player_id
        WHERE ps.format = 'ODI'
        GROUP BY p.full_name
        ORDER BY total_runs DESC
        LIMIT 10;
    """,
    "Q4 | Venues with Capacity > 25k": """
        SELECT venue_name, city, country, capacity
        FROM venues
        WHERE capacity > 25000
        ORDER BY capacity DESC;
    """,
    "Q5 | Matches Won by Team": """
        SELECT winner AS team, COUNT(*) AS wins
        FROM matches
        GROUP BY winner
        ORDER BY wins DESC;
    """,
    "Q6 | Players by Role": """
        SELECT role, COUNT(*) AS player_count
        FROM players
        GROUP BY role;
    """,
    "Q7 | Highest Score per Format": """
        SELECT format, MAX(runs) AS highest_score
        FROM player_stats
        GROUP BY format;
    """,
    "Q8 | Series Started in 2024": """
        SELECT series_name,host_country,match_type,start_date,total_matches
        FROM series
        WHERE start_date BETWEEN '2024-01-01' AND '2024-12-31'
        ORDER BY start_date;
    """,

    # Intermediate
    "Q9 | Elite All-Rounders": """
      SELECT 
    p.full_name AS player_name,
    ps.format AS cricket_format,
    ps.runs AS total_runs,
    ps.wickets AS total_wickets
    FROM players p
    JOIN performance_summary ps
    ON p.player_id = ps.player_id
    WHERE p.role = 'All-Rounder'
    AND ps.runs > 1000
    AND ps.wickets > 50
    GROUP BY p.full_name, ps.format, ps.runs, ps.wickets
    ORDER BY ps.format, ps.runs DESC;
    """,
    "Q10 | Last 20 Completed Matches": """
   SELECT 
    m.description AS match_description,
    m.team1,
    m.team2,
    m.winner AS winning_team,
    'N/A' AS victory_margin,  -- placeholder
    'N/A' AS victory_type,    -- placeholder
    m.venue AS venue_name,
    m.match_date
    FROM matches m
    WHERE m.winner IS NOT NULL
    ORDER BY m.match_date DESC
    LIMIT 20;
    """,
    "Q11 | Player Performance Across Formats": """
        SELECT
    p.full_name AS player_name,
    SUM(CASE WHEN s.format = 'Test' THEN s.runs ELSE 0 END) AS test_runs,
    SUM(CASE WHEN s.format = 'ODI' THEN s.runs ELSE 0 END) AS odi_runs,
    SUM(CASE WHEN s.format = 'T20' THEN s.runs ELSE 0 END) AS t20_runs,
    ROUND(AVG(s.batting_avg), 2) AS overall_batting_avg
    FROM players p
    JOIN player_stats s ON p.player_id = s.player_id
    GROUP BY p.player_id, p.full_name
    HAVING COUNT(DISTINCT s.format) >= 2
    ORDER BY overall_batting_avg DESC;
    """,
    "Q12 | Home vs Away Wins": """
       SELECT
    team,
    SUM(CASE WHEN home_away = 'home' THEN wins ELSE 0 END) AS home_wins,
    SUM(CASE WHEN home_away = 'away' THEN wins ELSE 0 END) AS away_wins
    FROM team_performance
    GROUP BY team
    ORDER BY (home_wins + away_wins) DESC;
    """,
    "Q13 | 100+ Run Partnerships": """
        SELECT batsman1, batsman2, SUM(runs_scored) AS total_runs
        FROM partnerships
        WHERE runs_scored >= 100
       GROUP BY batsman1, batsman2
       ORDER BY total_runs DESC;

    """,
    "Q14 | Bowler Performance by Venue": """
        SELECT
    p.full_name AS bowler_name,
    m.venue AS venue_name,
    COUNT(*) AS matches_played,
    SUM(s.wickets) AS total_wickets,
    ROUND(AVG(s.economy_rate), 2) AS avg_economy_rate
    FROM player_stats s
    JOIN players p ON s.player_id = p.player_id
    JOIN matches m ON s.match_id = m.match_id
    WHERE s.overs >= 4
    GROUP BY s.player_id, m.venue
    HAVING COUNT(*) >= 3
    ORDER BY avg_economy_rate ASC, total_wickets DESC;
    """,
    "Q15 | Performance in Close Matches": """
       SELECT
    p.full_name AS player_name,
    ROUND(AVG(ps.runs), 2) AS avg_runs_in_close_matches,
    COUNT(*) AS total_close_matches_played,
    SUM(
        CASE 
            WHEN (m.team1 = p.country AND m.winner = m.team1)
              OR (m.team2 = p.country AND m.winner = m.team2)
            THEN 1 ELSE 0
        END
    ) AS close_matches_won
    FROM player_stats ps
    JOIN players p ON ps.player_id = p.player_id
    JOIN matches m ON ps.match_id = m.match_id
    WHERE 
    (m.victory_type = 'runs' AND m.victory_margin < 50)
    OR (m.victory_type = 'wickets' AND m.victory_margin < 5)
    GROUP BY ps.player_id, p.full_name
    ORDER BY avg_runs_in_close_matches DESC;
    """,
    "Q16 | Year-wise Batting Trend": """
        SELECT
    p.full_name AS player_name,
    YEAR(ps.match_date) AS year,
    COUNT(*) AS matches_played,
    ROUND(AVG(ps.runs), 2) AS avg_runs_per_match,
    ROUND(AVG(ps.strike_rate), 2) AS avg_strike_rate
    FROM player_stats ps
    JOIN players p ON ps.player_id = p.player_id
    WHERE ps.match_date >= '2020-01-01'
    GROUP BY ps.player_id, YEAR(ps.match_date), p.full_name
    HAVING COUNT(*) >= 5
    ORDER BY year;
    """,

    # Advanced
    "Q17 | Toss Impact on Results": """
      SELECT
    toss_winner AS country,
    toss_decision,
    COUNT(*) AS total_matches,
    SUM(CASE WHEN winner = toss_winner THEN 1 ELSE 0 END) AS wins_by_toss_winner,
    ROUND(
        SUM(CASE WHEN winner = toss_winner THEN 1 ELSE 0 END) / COUNT(*) * 100,
        2
    ) AS win_percentage
    FROM matches
    WHERE toss_winner IS NOT NULL
    GROUP BY toss_winner, toss_decision
    ORDER BY country, toss_decision;

    """,
    "Q18 | Most Economical Bowlers": """
       SELECT
    p.full_name AS bowler_name,
    s.format AS cricket_format,
    COUNT(s.match_id) AS matches_played,
    SUM(s.wickets) AS total_wickets,
    ROUND(SUM(s.overs * s.economy_rate) / SUM(s.overs), 2) AS overall_economy_rate,
    ROUND(SUM(s.overs) / COUNT(s.match_id), 2) AS avg_overs_per_match
    FROM player_stats s
    JOIN players p ON s.player_id = p.player_id
    WHERE s.format IN ('ODI', 'T20')
    GROUP BY s.player_id, s.format
    HAVING COUNT(s.match_id) >= 10
    AND (SUM(s.overs) / COUNT(s.match_id)) >= 2
    ORDER BY overall_economy_rate ASC, total_wickets DESC;
    """,
    "Q19 | Most Consistent Batsmen": """
        SELECT
    p.full_name AS player_name,
    COUNT(s.match_id) AS matches_played,
    ROUND(AVG(s.runs), 2) AS avg_runs,
    ROUND(STDDEV_POP(s.runs), 2) AS runs_stddev
    FROM player_stats s
    JOIN players p ON s.player_id = p.player_id
    WHERE s.match_date >= '2022-01-01'
    AND (s.runs * 100 / s.strike_rate) >= 10  -- at least 10 balls faced
    GROUP BY s.player_id, p.full_name
    HAVING COUNT(s.match_id) >= 5  -- include players with at least 5 innings
    ORDER BY runs_stddev ASC, avg_runs DESC;
    """,
    "Q20 | Matches & Averages by Format": """
        SELECT
    p.full_name AS player_name,
    SUM(CASE WHEN s.format = 'Test' THEN 1 ELSE 0 END) AS test_matches,
    ROUND(AVG(CASE WHEN s.format = 'Test' THEN s.batting_avg ELSE NULL END), 2) AS test_batting_avg,
    SUM(CASE WHEN s.format = 'ODI' THEN 1 ELSE 0 END) AS odi_matches,
    ROUND(AVG(CASE WHEN s.format = 'ODI' THEN s.batting_avg ELSE NULL END), 2) AS odi_batting_avg,
    SUM(CASE WHEN s.format = 'T20' THEN 1 ELSE 0 END) AS t20_matches,
    ROUND(AVG(CASE WHEN s.format = 'T20' THEN s.batting_avg ELSE NULL END), 2) AS t20_batting_avg,
    COUNT(s.match_id) AS total_matches
    FROM player_stats s
    JOIN players p ON s.player_id = p.player_id
    GROUP BY s.player_id, p.full_name
    HAVING COUNT(s.match_id) >= 5
    ORDER BY total_matches DESC, player_name;
    """,
    "Q21 | Player Performance Ranking": """
      SELECT
    player_name,
    country,
    cricket_format,
    ROUND(batting_points, 2) AS batting_points,
    ROUND(bowling_points, 2) AS bowling_points,
    ROUND(total_score, 2) AS total_score,
    RANK() OVER (PARTITION BY cricket_format ORDER BY total_score DESC) AS format_rank
FROM (
    SELECT
        p.full_name AS player_name,
        p.country,
        stats.format AS cricket_format,
        
        -- Batting points
        (stats.total_runs * 0.01) +
        (stats.batting_avg * 0.5) +
        (stats.strike_rate * 0.3) AS batting_points,
        
        -- Bowling points
        (stats.total_wickets * 2) +
        GREATEST((50 - stats.bowling_avg) * 0.5, 0) +
        GREATEST((6 - stats.economy_rate) * 2, 0) AS bowling_points,
        
        -- Total score
        ((stats.total_runs * 0.01) + (stats.batting_avg * 0.5) + (stats.strike_rate * 0.3)) +
        ((stats.total_wickets * 2) + GREATEST((50 - stats.bowling_avg) * 0.5, 0) + GREATEST((6 - stats.economy_rate) * 2, 0)) AS total_score

    FROM players p
    INNER JOIN (
        -- Aggregate stats per format, exclude NULL formats
        SELECT
            player_id,
            format,
            SUM(runs) AS total_runs,
            AVG(batting_avg) AS batting_avg,
            AVG(strike_rate) AS strike_rate,
            SUM(wickets) AS total_wickets,
            CASE WHEN SUM(wickets) > 0 THEN SUM(runs)/SUM(wickets) ELSE 0 END AS bowling_avg,
            AVG(economy_rate) AS economy_rate
        FROM player_stats
        WHERE format IS NOT NULL  -- <-- important
        GROUP BY player_id, format
        ) AS stats ON p.player_id = stats.player_id
       ) AS final_stats
      ORDER BY cricket_format, total_score DESC;

    """,
    "Q22 | Head-to-Head Analysis": """
        SELECT team1, team2,
               COUNT(*) AS matches,
               SUM(CASE WHEN winner=team1 THEN 1 ELSE 0 END) AS team1_wins,
               SUM(CASE WHEN winner=team2 THEN 1 ELSE 0 END) AS team2_wins
        FROM matches
        WHERE match_date >= CURRENT_DATE - INTERVAL 3 YEAR
        GROUP BY team1, team2
        HAVING COUNT(*) >= 5;
    """,
    "Q23 | Recent Player Form": """
        WITH ranked_batting AS (
    SELECT
        player_id,
        format,
        runs,
        strike_rate,
        match_date,
        ROW_NUMBER() OVER (
            PARTITION BY player_id, format
            ORDER BY match_date DESC
        ) AS rn
    FROM player_stats
    WHERE runs IS NOT NULL
    ),

    last_10 AS (
    SELECT *
    FROM ranked_batting
    WHERE rn <= 10
   ),

   aggregates AS (
    SELECT
        player_id,
        format,

        -- Averages
        AVG(CASE WHEN rn <= 5 THEN runs END) AS avg_runs_last_5,
        AVG(runs)                            AS avg_runs_last_10,

        -- Strike rate trend
        AVG(CASE WHEN rn <= 5 THEN strike_rate END) AS sr_last_5,
        AVG(CASE WHEN rn BETWEEN 6 AND 10 THEN strike_rate END) AS sr_prev_5,

        -- Big scores
        SUM(CASE WHEN runs >= 50 THEN 1 ELSE 0 END) AS fifties_last_10,

        -- Consistency
        STDDEV_SAMP(runs) AS run_stddev

    FROM last_10
    GROUP BY player_id, format
    )

    SELECT
    p.player_id,
    p.full_name,
    a.format,
    ROUND(avg_runs_last_5, 2)  AS avg_runs_last_5,
    ROUND(avg_runs_last_10, 2) AS avg_runs_last_10,
    ROUND(sr_last_5, 2)        AS sr_last_5,
    ROUND(sr_prev_5, 2)        AS sr_prev_5,
    fifties_last_10,
    ROUND(run_stddev, 2)       AS consistency_score,

    CASE
        WHEN avg_runs_last_5 >= avg_runs_last_10 * 1.20
             AND sr_last_5 >= sr_prev_5
             AND fifties_last_10 >= 3
             AND run_stddev <= avg_runs_last_10 * 0.50
        THEN 'Excellent Form'

        WHEN avg_runs_last_5 >= avg_runs_last_10
             AND fifties_last_10 >= 2
             AND run_stddev <= avg_runs_last_10 * 0.70
        THEN 'Good Form'

        WHEN avg_runs_last_5 >= avg_runs_last_10 * 0.80
        THEN 'Average Form'

        ELSE 'Poor Form'
    END AS form_category

    FROM aggregates a
     JOIN players p
    ON a.player_id = p.player_id
    ORDER BY avg_runs_last_5 DESC;
    """,
    "Q24 | Best Batting Partnerships": """
       WITH cleaned_partnerships AS (
    SELECT
        LEAST(
            CASE WHEN batsman1 = 'Steven Smith' THEN 'Steve Smith' ELSE batsman1 END,
            CASE WHEN batsman2 = 'Steven Smith' THEN 'Steve Smith' ELSE batsman2 END
        ) AS player_1,
        GREATEST(
            CASE WHEN batsman1 = 'Steven Smith' THEN 'Steve Smith' ELSE batsman1 END,
            CASE WHEN batsman2 = 'Steven Smith' THEN 'Steve Smith' ELSE batsman2 END
        ) AS player_2,
        runs_scored
    FROM partnerships
    ),

    partnership_metrics AS (
    SELECT
        player_1,
        player_2,
        COUNT(*) AS total_partnerships,
        AVG(runs_scored) AS avg_partnership_runs,
        MAX(runs_scored) AS highest_partnership,
        SUM(CASE WHEN runs_scored >= 50 THEN 1 ELSE 0 END) AS partnerships_50_plus
    FROM cleaned_partnerships
    GROUP BY player_1, player_2
    HAVING COUNT(*) >= 1
    )

    SELECT
    player_1 AS batsman_1,
    player_2 AS batsman_2,
    total_partnerships,
    ROUND(avg_partnership_runs, 2) AS avg_partnership_runs,
    partnerships_50_plus,
    highest_partnership,
    ROUND((partnerships_50_plus * 100.0) / total_partnerships, 2) AS success_rate_percent
    FROM partnership_metrics
    ORDER BY
    success_rate_percent DESC,
    avg_partnership_runs DESC,
    highest_partnership DESC;

    """,
    "Q25 | Performance Time-Series": """
        WITH quarterly_stats AS (
    -- Step 1: Aggregate batting stats per player per quarter
    SELECT
        ps.player_id,
        p.full_name AS player_name,
        p.country,
        YEAR(ps.match_date) AS year,
        QUARTER(ps.match_date) AS quarter,
        COUNT(*) AS matches_in_quarter,
        ROUND(AVG(ps.runs), 2) AS avg_runs,
        ROUND(AVG(ps.strike_rate), 2) AS avg_sr
    FROM player_stats ps
    JOIN players p ON ps.player_id = p.player_id
    WHERE ps.match_date >= '2020-01-01'
    GROUP BY ps.player_id, YEAR(ps.match_date), QUARTER(ps.match_date), p.full_name, p.country
    HAVING COUNT(*) >= 3  -- Only include quarters with at least 3 matches
),

quarterly_diff AS (
    -- Step 2: Compare current quarter with previous quarter
    SELECT
        qs.*,
        LAG(avg_runs) OVER (PARTITION BY player_id ORDER BY year, quarter) AS prev_avg_runs,
        LAG(avg_sr) OVER (PARTITION BY player_id ORDER BY year, quarter) AS prev_avg_sr
    FROM quarterly_stats qs
),

performance_trend AS (
    -- Step 3: Determine trend per quarter
    SELECT
        player_id,
        player_name,
        country,
        year,
        quarter,
        matches_in_quarter,
        avg_runs,
        avg_sr,
        CASE
            WHEN prev_avg_runs IS NULL THEN 'N/A'
            WHEN avg_runs > prev_avg_runs + 5 THEN 'Improving'
            WHEN avg_runs < prev_avg_runs - 5 THEN 'Declining'
            ELSE 'Stable'
        END AS runs_trend,
        CASE
            WHEN prev_avg_sr IS NULL THEN 'N/A'
            WHEN avg_sr > prev_avg_sr + 5 THEN 'Improving'
            WHEN avg_sr < prev_avg_sr - 5 THEN 'Declining'
            ELSE 'Stable'
        END AS sr_trend
    FROM quarterly_diff
),

career_summary AS (
    -- Step 4: Summarize career trajectory for players meeting minimum quarters
    SELECT
        player_id,
        player_name,
        country,
        COUNT(*) AS total_quarters,
        SUM(CASE WHEN runs_trend = 'Improving' THEN 1 ELSE 0 END) AS improving_quarters,
        SUM(CASE WHEN runs_trend = 'Declining' THEN 1 ELSE 0 END) AS declining_quarters,
        SUM(CASE WHEN runs_trend = 'Stable' THEN 1 ELSE 0 END) AS stable_quarters
    FROM performance_trend
    GROUP BY player_id, player_name, country
    HAVING COUNT(*) >= 6  -- Only include players with at least 6 quarters
)

-- Step 5: Determine overall career phase
SELECT
    cs.player_name,
    cs.country,
    cs.total_quarters,
    cs.improving_quarters,
    cs.declining_quarters,
    cs.stable_quarters,
    CASE
        WHEN cs.improving_quarters > cs.declining_quarters THEN 'Career Ascending'
        WHEN cs.declining_quarters > cs.improving_quarters THEN 'Career Declining'
        ELSE 'Career Stable'
    END AS career_phase
FROM career_summary cs
ORDER BY cs.player_name;

    """
}

# -------------------------------
# Streamlit UI
# -------------------------------
query_name = st.selectbox("Select SQL Practice Question", list(SQL_QUERIES.keys()))

if st.button("▶ Execute Query"):
    try:
        df = pd.read_sql(SQL_QUERIES[query_name], engine)
        st.success(f"Query executed successfully – {len(df)} rows returned")
        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error(f"Error executing query:\n{e}")

with st.expander("🔍 View SQL Query"):
    st.code(SQL_QUERIES[query_name], language="sql")
