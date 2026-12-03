import sqlite3, sys
import pandas as pd

db = sqlite3.connect("logs.db")
df = pd.read_sql("SELECT run_id, cost, latency, quality, cache_hit FROM requests", db)
runs = sys.argv[1:] or sorted(df["run_id"].unique())

rows = []
for run in runs:
    d = df[df["run_id"] == run]
    if d.empty:
        continue
    rows.append({
        "run": run, "n": len(d),
        "hit_rate": d["cache_hit"].fillna(0).mean(),
        "avg_cost": d["cost"].mean(),
        "p50_s": d["latency"].quantile(0.5),
        "p95_s": d["latency"].quantile(0.95),
        "avg_quality": d["quality"].mean(),
    })
out = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(out.to_string(index=False, float_format=lambda x: f"{x:.6g}"))

if len(out) == 2:
    a, b = out.iloc[0], out.iloc[1]
    print(f"\n{b['run']} vs {a['run']}:")
    print(f"  cost per request:  {100 * (1 - b['avg_cost'] / a['avg_cost']):.1f}% lower")
    print(f"  p50 latency:       {100 * (1 - b['p50_s'] / a['p50_s']):.1f}% lower")
    print(f"  p95 latency:       {100 * (1 - b['p95_s'] / a['p95_s']):.1f}% lower")
    print(f"  quality change:    {b['avg_quality'] - a['avg_quality']:+.3f}")
