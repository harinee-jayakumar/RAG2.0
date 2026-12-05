import json, sys
from cache import embed, THRESHOLD
from guard import same_entities

path = sys.argv[1] if len(sys.argv) > 1 else "eval_v2_full.json"
items = json.load(open(path, encoding="utf-8-sig"))
n = len(items) // 2
hits = 0
print(f"threshold {THRESHOLD}\nscore | guard | result | rewording")
for o, r in zip(items[:n], items[n:]):
    s = float(embed(o["question"]) @ embed(r["question"]))
    ok = same_entities(o["question"], r["question"])
    hit = s >= THRESHOLD and ok
    hits += hit
    print(f"{s:.3f} | {'ok   ' if ok else 'BLOCK'} | {'HIT ' if hit else 'MISS'} | {r['question']}")
print(f"\nexpected hits: {hits} of {n}")
