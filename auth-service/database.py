import psycopg2
from config import DB_HOST, DB_USER, DB_PASSWORD, AUTH_DB

def get_auth_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=AUTH_DB,
        user=DB_USER,
        password=DB_PASSWORD
    )

def create_dojo_database(db_name):
    conn = psycopg2.connect(
        host=DB_HOST,
        database="postgres",
        user=DB_USER,
        password=DB_PASSWORD
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"CREATE DATABASE {db_name}")

    cur.close()
    conn.close()
