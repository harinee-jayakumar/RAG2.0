import json, sys
from retrieve import build_index, retrieve
from scoring import score

path = sys.argv[1] if len(sys.argv) > 1 else "eval_v2.json"
chunks, vectors = build_index()
print(f"indexed {len(chunks)} chunks\n")

items = json.load(open(path, encoding="utf-8-sig"))
by_type = {"simple": [], "complex": []}
for it in items:
    hits = retrieve(it["question"], chunks, vectors, 3)
    context = " ".join(c for _, c in hits)
    s = score(it["answer"], context)
    by_type[it["type"]].append(s)
    if s is not None and s < 1:
        print(f"coverage {s:.2f} | {it['question']}\n      top chunk: {hits[0][1][:60]!r}")

def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")

print()
for t, xs in by_type.items():
    print(f"{t:7s} n={len(xs):2d}  avg coverage of the expected facts in the top 3 chunks = {avg(xs):.2f}")
