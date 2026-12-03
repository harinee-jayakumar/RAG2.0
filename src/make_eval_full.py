import json

PARAPHRASES = [
    "What is the length of Mercury's orbital period?",
    "What share of the Solar System's mass is the Sun?",
    "How hot is the surface of Venus on average?",
    "What is Saturn's moon count?",
    "What is the number of known moons Jupiter has?",
    "Which moon is the biggest in the Solar System?",
    "What is the height of Olympus Mons?",
    "By how many degrees is Uranus tilted on its axis?",
    "How long is Neptune's orbital period?",
    "What makes Venus hotter than Mercury?",
    "Why do Uranus and Neptune differ in colour?",
    "Why didn't the asteroid belt become a planet?",
    "What explains the rocky inner planets and the gas-rich outer planets?",
    "What gives Earth regular seasons?",
    "How can Neptune have such fast winds with so little sunlight?",
]

items = json.load(open("eval.json", encoding="utf-8-sig"))
assert len(items) == len(PARAPHRASES), "eval.json and PARAPHRASES must match"
full = items + [
    {"question": p, "answer": it["answer"], "type": it["type"]}
    for p, it in zip(PARAPHRASES, items)
]
json.dump(full, open("eval_full.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"Wrote eval_full.json with {len(full)} questions")
