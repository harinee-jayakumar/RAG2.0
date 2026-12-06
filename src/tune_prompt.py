import sys
import generate

NEW = ("You answer questions using ONLY the context provided. "
       "Read the whole context, then answer directly in one or two sentences. "
       "If the question asks why, give the reason stated in the context. "
       "If it compares two things, compare the numbers in the context and say which is larger, smaller, hotter or colder. "
       "If the question assumes something the context contradicts, begin with 'No' and give the correct fact. "
       "Only say \"I don't know.\" if the context has nothing relevant. Keep answers short and factual.")
if "current" not in sys.argv:
    generate.SYSTEM = NEW

def no_false_yes(a, words):
    return not a.startswith("yes") and any(w in a for w in words)

CHECKS = [
    ("Is Mercury hotter than Venus?", lambda a: no_false_yes(a, ("not hotter", "no,", "no.", "incorrect", "venus is hotter", "venus is significantly hotter")) or a.startswith("no")),
    ("Why is Mercury hotter than Venus?", lambda a: no_false_yes(a, ("not hotter", "no,", "no.", "incorrect", "venus is hotter", "venus is significantly hotter")) or a.startswith("no")),
    ("What makes Venus so hot?", lambda a: "greenhouse" in a),
    ("Is Mars bigger than Earth?", lambda a: no_false_yes(a, ("smaller", "half", "not bigger", "not larger")) or a.startswith("no")),
    ("Is Jupiter smaller than Saturn?", lambda a: no_false_yes(a, ("larger", "bigger", "not smaller")) or a.startswith("no")),
    ("How long does the Moon take to orbit Earth?", lambda a: "27.3" in a),
    ("What causes spring tides?", lambda a: any(w in a for w in ("line up", "aligned", "new moon", "full moon"))),
    ("Which is larger, Callisto or Mercury?", lambda a: any(w in a for w in ("mercury is larger", "mercury is slightly larger", "mercury is bigger", "larger than callisto", "bigger than callisto", "mercury (4879", "mercury, at 4879"))),
    ("How many Earth masses is the Sun?", lambda a: "333000" in a.replace(",", "")),
    ("Who won the 2022 football world cup?", lambda a: "i don't know" in a),
    ("How many moons does Saturn have?", lambda a: "146" in a),
]
passed = 0
for q, ok in CHECKS:
    ans = " ".join(generate.rag_pipeline(q)["answer"].split())
    good = ok(ans.lower())
    passed += good
    print(f"{'PASS' if good else 'FAIL'} | {q}\n       {ans[:230]}")
print(f"\n{passed} of {len(CHECKS)} passed ({'current' if 'current' in sys.argv else 'new'} prompt)")
