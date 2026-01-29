import streamlit as st
import pandas as pd
import requests
import sys
import os
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# =========================
# DB CONFIG
# =========================
MYSQL_USER = "root"
MYSQL_PASSWORD = "Letmelogintosql1@#"
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
DB_NAME = "cricbuzz_db"

password_encoded = quote_plus(MYSQL_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{password_encoded}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}"
)

# =========================
# API CONFIG
# =========================
CRICBUZZ_API_KEY = "YOUR_API_KEY"
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"
HEADERS = {
    "X-RapidAPI-Key": CRICBUZZ_API_KEY,
    "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
}

# =========================
# FETCH LIVE PLAYERS
# =========================
def get_live_players():
    try:
        res = requests.get(f"{BASE_URL}/matches/v1/live", headers=HEADERS, timeout=10)
        res.raise_for_status()
        data = res.json()
    except Exception:
        return []

    players = []

    for t in data.get("typeMatches", []):
        for s in t.get("seriesMatches", []):
            for m in s.get("seriesAdWrapper", {}).get("matches", []):
                for team in m.get("matchInfo", {}).get("teamInfo", []):
                    for p in team.get("playerDetails", []):
                        players.append({
                            "full_name": p.get("fullName"),
                            "country": team.get("teamName"),
                            "role": p.get("role", "Unknown"),
                            "batting_style": p.get("battingStyle"),
                            "bowling_style": p.get("bowlingStyle")
                        })
    return players

# =========================
# INSERT / UPDATE PLAYERS
# =========================
def insert_players(players):
    if not players:
        return

    query = text("""
        INSERT INTO players (full_name, country, role, batting_style, bowling_style)
        VALUES (:full_name, :country, :role, :batting_style, :bowling_style)
        ON DUPLICATE KEY UPDATE
            role = VALUES(role),
            batting_style = COALESCE(players.batting_style, VALUES(batting_style)),
            bowling_style = COALESCE(players.bowling_style, VALUES(bowling_style))
    """)

    with engine.begin() as conn:
        conn.execute(query, players)

    # Auto-fix NULL bowling styles for batsmen
    with engine.begin() as conn:
        conn.execute(text("""
            UPDATE players
            SET bowling_style = 'None'
            WHERE bowling_style IS NULL
              AND role = 'Batsman'
        """))

# =========================
# READ PLAYERS
# =========================
def get_players():
    query = text("""
        SELECT
            full_name,
            MAX(country) AS country,
            MAX(role) AS role,
            MAX(batting_style) AS batting_style,
            MAX(bowling_style) AS bowling_style
        FROM players
        GROUP BY full_name
        ORDER BY full_name
    """)
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

# =========================
# STREAMLIT UI
# =========================
st.title("🏏 Cricbuzz Players Dashboard")

if st.button("🔄 Fetch Live Players"):
    with st.spinner("Fetching & updating players..."):
        data = get_live_players()
        insert_players(data)
    st.success("Players updated successfully!")

df = get_players()

if not df.empty:
    #st.subheader("🇮🇳 Players")
    st.dataframe(df)
else:
    st.warning("No player data found.")
