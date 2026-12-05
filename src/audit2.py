import json, sqlite3, sys

run = sys.argv[1] if len(sys.argv) > 1 else "cache-3"
items = json.load(open("eval_v2_full.json", encoding="utf-8-sig"))
n = len(items) // 2
orig_of = {items[n + i]["question"]: items[i]["question"] for i in range(n)}

rows = sqlite3.connect("logs.db").execute(
    "SELECT query, answer, COALESCE(cache_hit, 0) FROM requests WHERE run_id = ? ORDER BY id", (run,)).fetchall()
print(f"{run}: {len(rows)} rows (a clean run has {len(items)})")

model_answers = {}
for q, a, h in rows:
    if not h:
        model_answers.setdefault(q, set()).add(a.strip())

hit_qs, wrong = set(), []
for q, a, h in rows:
    if h:
        hit_qs.add(q)
        allowed = model_answers.get(orig_of.get(q), set())
        if allowed and a.strip() not in allowed:
            wrong.append(q)

print(f"distinct reworded questions that hit: {len(hit_qs)} of {n}")
print(f"wrong reuse (answer differs from the original question's answer): {len(set(wrong))}")
for q in sorted(set(wrong)):
    print("   WRONG:", q)
print("originals that hit (should be 0):", sum(1 for q, a, h in rows if h and q not in orig_of))
