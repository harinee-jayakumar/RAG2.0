import sqlite3
db = sqlite3.connect("logs.db")
print("HITS in cache-1:")
for q, qual in db.execute(
    "SELECT query, quality FROM requests WHERE run_id = ? AND cache_hit = 1 ORDER BY id", ("cache-1",)):
    print(f"  q={qual if qual is None else round(qual, 2)} | {q}")
print("\nPARAPHRASES THAT MISSED:")
rows = db.execute(
    "SELECT query FROM requests WHERE run_id = ? AND cache_hit = 0 ORDER BY id", ("cache-1",)).fetchall()
for (q,) in rows[15:]:
    print("  ", q)
