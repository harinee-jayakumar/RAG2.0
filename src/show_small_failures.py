import sqlite3
db = sqlite3.connect("logs.db")
rows = db.execute(
    "SELECT query, answer FROM requests WHERE run_id = ? AND quality < 1 ORDER BY id",
    ("small-1",)).fetchall()
for q, a in rows:
    print(f"Q: {q}\nA: {a.strip()}\n")
