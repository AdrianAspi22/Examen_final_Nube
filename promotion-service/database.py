import psycopg2
from config import DB_HOST, DB_USER, DB_PASSWORD

def get_dojo_connection(db_name):
    return psycopg2.connect(
        host=DB_HOST,
        database=db_name,
        user=DB_USER,
        password=DB_PASSWORD
    )
