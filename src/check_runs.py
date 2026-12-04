import sqlite3
db = sqlite3.connect("logs.db")
for run, n, first, last in db.execute(
    "SELECT run_id, COUNT(*), MIN(id), MAX(id) FROM requests GROUP BY run_id ORDER BY MIN(id)"
):
    print(f"{run:12s} rows={n:3d}  ids {first}-{last}")
