import sqlite3
db = sqlite3.connect("logs.db")
for run, model, n in db.execute(
    "SELECT run_id, model, COUNT(*) FROM requests GROUP BY run_id, model ORDER BY MIN(id)"):
    print(f"{run:12s} {model:28s} rows={n}")
