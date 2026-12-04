import json, sys
from router import classify

path = sys.argv[1] if len(sys.argv) > 1 else "eval_full.json"
items = json.load(open(path, encoding="utf-8-sig"))
wrong = 0
for it in items:
    label, reasons = classify(it["question"])
    if label != it["type"]:
        wrong += 1
        print(f"WRONG: router={label}, expected={it['type']} | {it['question']}")
print(f"\nAccuracy: {len(items) - wrong}/{len(items)}")
