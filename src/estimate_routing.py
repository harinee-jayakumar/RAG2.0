import sqlite3
db = sqlite3.connect("logs.db")

def rows(run):
    return {q: (a, c, l, qual) for q, a, c, l, qual in db.execute(
        "SELECT query, answer, cost, latency, quality FROM requests WHERE run_id = ?", (run,))}

small, big = rows("small-1"), rows("baseline-2")
n = esc = 0
tot = {"cost": 0.0, "lat": 0.0, "qual": 0.0}
base = {"cost": 0.0, "lat": 0.0, "qual": 0.0}
for q, (a, c, l, qual) in small.items():
    if q not in big:
        continue
    _, bc, bl, bq = big[q]
    n += 1
    if "i don't know" in a.lower():
        esc += 1
        c, l, qual = c + bc, l + bl, bq
    tot["cost"] += c; tot["lat"] += l; tot["qual"] += (qual or 0)
    base["cost"] += bc; base["lat"] += bl; base["qual"] += (bq or 0)

print(f"questions: {n}, escalated: {esc}")
for name, d in (("large only (baseline-2)", base), ("small + escalation", tot)):
    print(f"{name:26s} cost=${d['cost']/n:.6f}  latency={d['lat']/n:.1f}s  quality={d['qual']/n:.2f}")
