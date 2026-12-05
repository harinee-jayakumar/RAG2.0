import json, sqlite3, sys
import litellm
from generate import rag_pipeline
from config import SMALL_MODEL
from logging_db import log_request
from scoring import score

litellm.suppress_debug_info = True
run_id = sys.argv[1] if len(sys.argv) > 1 else "small-1"

db = sqlite3.connect("logs.db")
if db.execute("SELECT COUNT(*) FROM requests WHERE run_id = ?", (run_id,)).fetchone()[0]:
    sys.exit(f"Run '{run_id}' already exists. Pick a new name.")
big = dict(db.execute("SELECT query, quality FROM requests WHERE run_id = 'baseline-2'").fetchall())

items = json.load(open("eval.json", encoding="utf-8-sig"))
by_type = {"simple": [], "complex": []}
for i, it in enumerate(items, 1):
    try:
        r = rag_pipeline(it["question"], model=SMALL_MODEL)
    except Exception as e:
        print(f"[{i}] FAILED ({type(e).__name__}): {it['question']}")
        continue
    q = score(it["answer"], r["answer"])
    log_request(r, quality=q, run_id=run_id)
    b = big.get(it["question"])
    by_type[it["type"]].append((q, b, r["latency"], r["cost"]))
    qs = "n/a" if q is None else f"{q:.2f}"
    bs = "n/a" if b is None else f"{b:.2f}"
    print(f"[{i}] {it['type']:7s} small={qs} big={bs} | {r['latency']:.1f}s | {it['question']}")

def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")

print()
for t, rows in by_type.items():
    print(f"{t:7s} n={len(rows)}  quality small={avg([r[0] for r in rows]):.2f} "
          f"big={avg([r[1] for r in rows]):.2f}  "
          f"latency={avg([r[2] for r in rows]):.1f}s  cost=${avg([r[3] for r in rows]):.6f}")
