from sqlalchemy import create_engine
from urllib.parse import quote_plus

def get_engine():
   password = quote_plus("Letmelogintosql1@#")
   return  create_engine(f"mysql+pymysql://root:{password}@127.0.0.1:3306/cricbuzz_db")


