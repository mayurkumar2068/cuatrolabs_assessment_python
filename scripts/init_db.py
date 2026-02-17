"""Initialize database schema."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import psycopg2
from dotenv import load_dotenv

load_dotenv()
user = os.getenv("PGUSER") or os.getenv("USER") or "postgres"
db_url = os.getenv(
    "DATABASE_URL",
    f"postgresql://{user}@localhost:5432/cuatrolabs_booking"
)

schema_path = os.path.join(os.path.dirname(__file__), "..", "db", "init.sql")
with open(schema_path) as f:
    schema = f.read()

conn = psycopg2.connect(db_url)
conn.autocommit = True
cur = conn.cursor()
cur.execute(schema)
conn.close()
print("Database schema initialized.")
