
import streamlit as st
import pandas as pd
import sys
import os
import requests
import json
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
st.title("🏏 Live Matches")
headers = {
	"x-rapidapi-key": "8c38624685msh04cee3a8240474cp1fb304jsn3bd87d9de1a7",
	"x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com"
}
def get_live_matches():
    url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
    response = requests.get(url, headers=headers)
    print(response.json())
    return response.json()

data = get_live_matches()

matches = []
for match in data.get("typeMatches", []):
    for series in match.get("seriesMatches", []):
        for m in series.get("seriesAdWrapper", {}).get("matches", []):
            info = m.get("matchInfo", {})
            matches.append({
                "Match": info.get("matchDesc"),
                "Team 1": info.get("team1", {}).get("teamName"),
                "Team 2": info.get("team2", {}).get("teamName"),
                "Venue": info.get("venueInfo", {}).get("ground"),
                "Status": info.get("status")
            })

df = pd.DataFrame(matches)
st.dataframe(df)
