import os, sqlite3
import pandas as pd

RUNS = ("baseline-2", "baseline-3", "cache-1", "cache-2", "small-1", "baseline-4", "cache-3")

db = sqlite3.connect("logs.db")
marks = ",".join("?" * len(RUNS))
df = pd.read_sql(
    "SELECT id, run_id, query, model, cost, latency, quality, cache_hit, timestamp "
    f"FROM requests WHERE run_id IN ({marks}) ORDER BY id", db, params=RUNS)
df["cache_hit"] = df["cache_hit"].fillna(0).astype(int)
os.makedirs("dashboard", exist_ok=True)
df.to_csv("dashboard/data.csv", index=False)
print(f"Exported {len(df)} rows from {df['run_id'].nunique()} runs")
print(df.groupby("run_id").size().to_string())
