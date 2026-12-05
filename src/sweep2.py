import json
from cache import embed
from guard import same_entities

def load(path):
    return json.load(open(path, encoding="utf-8-sig"))

a, b = load("pairs.json"), load("pairs_extra.json")
pairs = {k: a[k] + b[k] for k in ("paraphrase", "near_miss")}

def scored(kind):
    return [(float(embed(x) @ embed(y)), same_entities(x, y), x, y) for x, y in pairs[kind]]

para, near = scored("paraphrase"), scored("near_miss")
print(f"pairs: {len(para)} paraphrase, {len(near)} near-miss\n")

print("Near-misses that score highest and pass the guard (dangerous):")
danger = sorted([n for n in near if n[1]], reverse=True)[:6]
for s, ok, x, y in danger:
    print(f"  {s:.3f}  {x}  |  {y}")

print("\nParaphrases blocked by the guard:")
for s, ok, x, y in para:
    if not ok:
        print(f"  {s:.3f}  {x}  |  {y}")

print("\nthreshold | paraphrase hits | near-miss false hits")
safe = None
for i in range(70, 96):
    t = i / 100
    hits = sum(s >= t and ok for s, ok, _, _ in para)
    false = sum(s >= t and ok for s, ok, _, _ in near)
    print(f"  {t:.2f}    |   {hits:2d}/{len(para)}        |   {false}")
    if safe is None and false == 0:
        safe = t
print(f"\nLowest threshold with zero false hits: {safe}")
