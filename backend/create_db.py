import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "database.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_name TEXT NOT NULL,
    product TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    purchase_date TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("Database and table created successfully 🎉")
