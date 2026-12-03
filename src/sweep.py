import json
from cache import embed

pairs = json.load(open("pairs.json", encoding="utf-8-sig"))

def scores(kind):
    return [(float(embed(a) @ embed(b)), a, b) for a, b in pairs[kind]]

para = scores("paraphrase")
near = scores("near_miss")

print("Lowest paraphrase scores (should hit):")
for s, a, b in sorted(para)[:3]:
    print(f"  {s:.3f}  {a}  |  {b}")
print("\nHighest near-miss scores (must NOT hit):")
for s, a, b in sorted(near, reverse=True)[:3]:
    print(f"  {s:.3f}  {a}  |  {b}")

print("\nthreshold | paraphrase hits | near-miss false hits")
safe = None
for i in range(70, 98):
    t = i / 100
    hits = sum(s >= t for s, _, _ in para)
    false = sum(s >= t for s, _, _ in near)
    print(f"  {t:.2f}    |   {hits:2d}/{len(para)}        |   {false}")
    if safe is None and false == 0:
        safe = t
print(f"\nLowest threshold with zero false hits: {safe}")

