import json
from router import classify

items = json.load(open("eval_full.json", encoding="utf-8-sig"))
wrong = 0
for it in items:
    label, reasons = classify(it["question"])
    if label != it["type"]:
        wrong += 1
        print(f"WRONG: router={label}, expected={it['type']} | {it['question']}")
print(f"\nAccuracy: {len(items) - wrong}/{len(items)}")
