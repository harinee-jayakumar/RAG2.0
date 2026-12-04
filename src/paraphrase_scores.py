import json
from cache import embed
from guard import same_entities

items = json.load(open("eval_full.json", encoding="utf-8-sig"))
orig, para = items[:15], items[15:]
print("score | guard | result | rewording")
for o, p in zip(orig, para):
    s = float(embed(o["question"]) @ embed(p["question"]))
    ok = same_entities(o["question"], p["question"])
    hit = s >= 0.80 and ok
    print(f"{s:.3f} | {'ok   ' if ok else 'BLOCK'} | {'HIT ' if hit else 'MISS'} | {p['question']}")
