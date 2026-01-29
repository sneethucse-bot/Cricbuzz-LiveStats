import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
MYSQL_USER = "root"
MYSQL_PASSWORD = "Letmelogintosql1@#"
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
DB_NAME = "cricbuzz_db"

password_encoded = quote_plus(MYSQL_PASSWORD)
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{password_encoded}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}")

st.title("🛠️ CRUD Operations")

operation = st.selectbox("Select Operation", ["View Players", "Insert Player", "Update Player", "Delete Player"])
if operation == "View Players":
    df = pd.read_sql("SELECT * FROM players", engine)
    st.dataframe(df)

elif operation == "Insert Player":
    st.subheader("Add New Player")
    with st.form(key="insert_form"):
        full_name = st.text_input("Full Name")
        country = st.text_input("Country")
        role = st.text_input("Role")
        batting_style = st.text_input("Batting Style")
        bowling_style = st.text_input("Bowling Style")
        submit = st.form_submit_button("Insert Player")
    
    if submit:
        query = text("""
            INSERT INTO players (full_name, country, role, batting_style, bowling_style)
            VALUES (:full_name, :country, :role, :batting_style, :bowling_style)
        """)
        with engine.begin() as conn:
            conn.execute(query, {
                "full_name": full_name,
                "country": country,
                "role": role,
                "batting_style": batting_style,
                "bowling_style": bowling_style
            })
        st.success(f"Player '{full_name}' added!")

elif operation == "Update Player":
    df = pd.read_sql("SELECT player_id, full_name FROM players", engine)
    player_dict = dict(zip(df['full_name'], df['player_id']))
    selected_player = st.selectbox("Select Player", list(player_dict.keys()))
    
    with st.form(key="update_form"):
        country = st.text_input("Country")
        role = st.text_input("Role")
        batting_style = st.text_input("Batting Style")
        bowling_style = st.text_input("Bowling Style")
        submit = st.form_submit_button("Update Player")
    
    if submit:
        query = text("""
            UPDATE players 
            SET country=:country, role=:role, batting_style=:batting_style, bowling_style=:bowling_style
            WHERE player_id=:player_id
        """)
        with engine.begin() as conn:
            conn.execute(query, {
                "country": country,
                "role": role,
                "batting_style": batting_style,
                "bowling_style": bowling_style,
                "player_id": player_dict[selected_player]
            })
        st.success(f"Player '{selected_player}' updated!")

elif operation == "Delete Player":
    df = pd.read_sql("SELECT player_id, full_name FROM players", engine)
    player_dict = dict(zip(df['full_name'], df['player_id']))
    selected_player = st.selectbox("Select Player to Delete", list(player_dict.keys()))
    
    if st.button("Delete Player"):
        query = text("DELETE FROM players WHERE player_id=:player_id")
        with engine.begin() as conn:
            conn.execute(query, {"player_id": player_dict[selected_player]})
        st.success(f"Player '{selected_player}' deleted!")
