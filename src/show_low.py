import sqlite3
rows = sqlite3.connect("logs.db").execute(
    "SELECT query, quality, answer FROM requests WHERE run_id = ? AND quality < 0.5 ORDER BY id",
    ("baseline-4",)).fetchall()
for q, s, a in rows:
    print(f"[{s:.2f}] {q}\n   -> {a.strip()[:200]}\n")
