import sqlite3
db = sqlite3.connect("logs.db")
ids = [r[0] for r in db.execute(
    "SELECT id FROM requests WHERE run_id = ? ORDER BY id DESC LIMIT 30", ("baseline-3",))]
db.execute(
    "DELETE FROM requests WHERE run_id = ? AND id NOT IN (%s)" % ",".join("?" * len(ids)),
    ["baseline-3"] + ids)
db.commit()
print("baseline-3 rows now:", db.execute(
    "SELECT COUNT(*) FROM requests WHERE run_id = ?", ("baseline-3",)).fetchone()[0])
