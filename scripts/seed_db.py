"""Seed database with test data."""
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

conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("DELETE FROM refunds")
cur.execute("DELETE FROM payments")
cur.execute("DELETE FROM bookings")
cur.execute("DELETE FROM customers")
cur.execute("DELETE FROM partners")
cur.execute("SELECT setval(pg_get_serial_sequence('partners', 'id'), 1, false)")
cur.execute("SELECT setval(pg_get_serial_sequence('customers', 'id'), 1, false)")
cur.execute("""
    INSERT INTO partners (name, city, is_active) VALUES
    ('Partner Mumbai 1', 'Mumbai', true),
    ('Partner Mumbai 2', 'Mumbai', true),
    ('Partner Mumbai 3', 'Mumbai', true),
    ('Partner Delhi 1', 'Delhi', true),
    ('Partner Delhi 2', 'Delhi', true),
    ('Partner Bangalore 1', 'Bangalore', true)
""")
cur.execute("""
    INSERT INTO customers (name, email, city) VALUES
    ('Customer A', 'a@test.com', 'Mumbai'),
    ('Customer B', 'b@test.com', 'Mumbai'),
    ('Customer C', 'c@test.com', 'Delhi')
""")
conn.commit()
conn.close()
print("Seed data inserted.")
