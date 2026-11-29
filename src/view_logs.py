import sqlite3
import pandas as pd

db = sqlite3.connect("logs.db")
df = pd.read_sql("SELECT id, run_id, query, output_tokens, cost, latency, quality FROM requests", db)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 45)
print(df.to_string(index=False))
print("\nPer run:")
print(df.groupby("run_id")[["cost", "latency", "quality"]].mean())
