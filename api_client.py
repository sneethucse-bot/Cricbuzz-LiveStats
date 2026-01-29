import requests
import json

headers = {
	"x-rapidapi-key": "8c38624685msh04cee3a8240474cp1fb304jsn3bd87d9de1a7",
	"x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com"
}
def get_live_matches():
    url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
    response = requests.get(url, headers=headers)
    print(response.json())
    return response.json()

def get_player_details(player_id):
    url = f"https://cricbuzz-cricket.p.rapidapi.com/stats/v1/player/{player_id}"
    response = requests.get(url, headers=headers)
    
    return response.json()


def parse_player_stats(json_data):
    players = []
    for match in json_data.get('matches', []):
        for player in match.get('players', []):
            players.append({
                'full_name': player.get('name'),
                'country': player.get('country'),
                'role': player.get('role')
            })
    return players

def get_match_scorecard(match_id):
    url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/scard"
    response = requests.get(url, headers=hEADERS, timeout=10)
    response.raise_for_status()
    return response.json()


def get_live_players():
    url = f"https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
    res = requests.get(url, headers=HEADERS)
    data = res.json()

    players = []

    for match in data.get("typeMatches", []):
        for series in match.get("seriesMatches", []):
            for m in series.get("seriesAdWrapper", {}).get("matches", []):
                for team in m.get("matchInfo", {}).get("teamInfo", []):
                    for p in team.get("playerDetails", []):
                        players.append({
                            "full_name": p.get("fullName"),
                            "country": team.get("teamName"),
                            "role": p.get("role", "Unknown")
                        })

    return players

