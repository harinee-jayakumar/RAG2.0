import sqlite3

db = sqlite3.connect("logs.db")
rows = db.execute(
    "SELECT query, cache_hit, cost, latency FROM requests WHERE run_id = ?",
    ("cache-test",),
).fetchall()
for r in rows:
    print(r)
