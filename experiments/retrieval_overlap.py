import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import json, sqlite3
from retrieve import build_index, retrieve

chunks, vectors = build_index()

def top(q):
    return [c for _, c in retrieve(q, chunks, vectors, 3)]

def load(path):
    return json.load(open(path, encoding="utf-8-sig"))

def overlap(label, pairs):
    n = same_set = same_top1 = 0
    for a, b in pairs:
        ta, tb = top(a), top(b)
        n += 1
        same_set += set(ta) == set(tb)
        same_top1 += ta[0] == tb[0]
    print(f"{label:34s} pairs={n:3d}  same top-3 chunks={same_set:3d} ({same_set / n:.0%})  same top-1 chunk={same_top1:3d} ({same_top1 / n:.0%})")

items = load("eval_v2_full.json")
half = len(items) // 2
overlap("paraphrases (same answer)", [(items[i]["question"], items[half + i]["question"]) for i in range(half)])
p1, p2 = load("pairs.json"), load("pairs_extra.json")
overlap("near-misses (different answers)", p1["near_miss"] + p2["near_miss"])
overlap("swapped planets", [("Is Venus hotter than Mercury?", "Is Mercury hotter than Venus?")])

r, t = sqlite3.connect("logs.db").execute(
    "SELECT AVG(retrieval_latency), AVG(latency) FROM requests WHERE run_id = 'baseline-4'").fetchone()
print(f"\nbaseline-4: retrieval takes {r:.3f} s of {t:.1f} s per request ({r / t:.2%}); embedding and search cost $0")
