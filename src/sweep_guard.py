import json
from cache import embed
from guard import same_entities

pairs = json.load(open("pairs.json", encoding="utf-8-sig"))

def scored(kind):
    return [(float(embed(a) @ embed(b)), same_entities(a, b), a, b) for a, b in pairs[kind]]

para, near = scored("paraphrase"), scored("near_miss")

print("Paraphrases blocked by the guard:")
for s, ok, a, b in para:
    if not ok:
        print(f"  {s:.3f}  {a}  |  {b}")

print("\nthreshold | paraphrase hits | near-miss false hits")
safe = None
for i in range(70, 98):
    t = i / 100
    hits = sum(s >= t and ok for s, ok, _, _ in para)
    false = sum(s >= t and ok for s, ok, _, _ in near)
    print(f"  {t:.2f}    |   {hits:2d}/{len(para)}        |   {false}")
    if safe is None and false == 0:
        safe = t
print(f"\nLowest threshold with zero false hits: {safe}")
