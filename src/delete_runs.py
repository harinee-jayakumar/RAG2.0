import sqlite3
db = sqlite3.connect("logs.db")
for run in ("baseline-4", "cache-3"):
    print(run, "deleted", db.execute("DELETE FROM requests WHERE run_id = ?", (run,)).rowcount, "rows")
db.commit()
