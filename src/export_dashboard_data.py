import sqlite3
import pandas as pd

db = sqlite3.connect("logs.db")
df = pd.read_sql(
    "SELECT id, run_id, query, model, cost, latency, quality, cache_hit, timestamp "
    "FROM requests WHERE run_id IN ('baseline-2','baseline-3','cache-1','cache-2','small-1') "
    "ORDER BY id", db)
df["cache_hit"] = df["cache_hit"].fillna(0).astype(int)
df.to_csv("dashboard/data.csv", index=False)
print(f"Exported {len(df)} rows from {df['run_id'].nunique()} runs")
