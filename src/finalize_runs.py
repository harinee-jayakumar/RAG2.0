import json, sqlite3, sys
import pandas as pd

db = sqlite3.connect("logs.db")
items = json.load(open("eval_v2_full.json", encoding="utf-8-sig"))
questions = [i["question"] for i in items]
n_total = len(questions)
half = n_total // 2
orig_of = {questions[half + i]: questions[i] for i in range(half)}

def load(run):
    return pd.read_sql(
        "SELECT id, query, answer, cost, latency, quality, COALESCE(cache_hit, 0) AS hit "
        "FROM requests WHERE run_id = ? ORDER BY id", db, params=(run,))

c = load("cache-3")
if len(c) == 2 * n_total:
    first, second = c.iloc[:n_total], c.iloc[n_total:]
    if list(first["query"]) != questions:
        sys.exit("The first 60 cache-3 rows are not in eval order. Stop and tell me.")
    db.executemany("DELETE FROM requests WHERE id = ?", [(int(i),) for i in second["id"]])
    db.commit()
    print(f"cache-3: removed {len(second)} rows from a duplicate run, kept the first {n_total}")
elif len(c) != n_total:
    sys.exit(f"cache-3 has {len(c)} rows, expected {n_total} or {2 * n_total}. Stop and tell me.")

b, c = load("baseline-4"), load("cache-3")
if len(b) != n_total or list(b["query"]) != questions:
    sys.exit(f"baseline-4 has {len(b)} rows or is out of order. Stop and tell me.")
print(f"baseline-4: {len(b)} rows | cache-3: {len(c)} rows\n")

# Safety: every hit must return exactly the answer the model gave to the original question
model_answer = {r.query: r.answer.strip() for r in c.itertuples() if not r.hit}
wrong = [r.query for r in c.itertuples()
         if r.hit and model_answer.get(orig_of.get(r.query)) != r.answer.strip()]
print(f"hits: {int(c['hit'].sum())} of {n_total} | hits among the {half} originals (should be 0): {int(c.iloc[:half]['hit'].sum())}")
print(f"wrong reuse (hit answer differs from the original question's answer): {len(wrong)}")
for q in wrong:
    print("   WRONG:", q)

def summ(name, d):
    return {"run": name, "n": len(d), "hit_rate": d["hit"].mean(), "avg_cost": d["cost"].mean(),
            "p50_s": d["latency"].quantile(0.5), "p95_s": d["latency"].quantile(0.95),
            "avg_quality": d["quality"].mean()}

t = pd.DataFrame([summ("baseline-4", b), summ("cache-3", c)])
pd.set_option("display.width", 200)
print()
print(t.to_string(index=False, float_format=lambda x: f"{x:.6g}"))
print(f"\ncost per request: {100 * (1 - t['avg_cost'].iloc[1] / t['avg_cost'].iloc[0]):.1f}% lower")

print("\nLike-for-like checks")
print(f"  model-call latency: baseline-4 avg {b['latency'].mean():.1f} s | cache-3 misses only avg {c[c.hit == 0]['latency'].mean():.1f} s")
print(f"  cache-3 hits avg latency: {c[c.hit == 1]['latency'].mean():.3f} s")
print(f"  quality on the {half} originals (model calls in both runs): baseline-4 {b.iloc[:half]['quality'].mean():.3f} | cache-3 {c.iloc[:half]['quality'].mean():.3f}")
hit_q = set(c[c.hit == 1]["query"])
print(f"  quality on the {len(hit_q)} reworded questions that hit: baseline-4 {b[b['query'].isin(hit_q)]['quality'].mean():.3f} | cache-3 {c[c.hit == 1]['quality'].mean():.3f}")
