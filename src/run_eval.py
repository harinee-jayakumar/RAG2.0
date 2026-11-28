import json, re, sys, time
import litellm
from generate import rag_pipeline
from logging_db import log_request

litellm.suppress_debug_info = True

RUN_ID = sys.argv[1] if len(sys.argv) > 1 else "baseline-1"

def score(expected, answer):
    ans = answer.lower().replace(",", "")
    nums = re.findall(r"\d[\d.]*\d|\d", expected.replace(",", ""))
    if nums:
        terms = nums
    else:
        terms = [w for w in re.findall(r"[a-zA-Z]+", expected.lower()) if len(w) > 4]
    if not terms:
        return None
    found = sum(1 for t in terms if t in ans or t.rstrip("0").rstrip(".") in ans)
    return found / len(terms)

items = json.load(open("eval.json", encoding="utf-8"))
for i, item in enumerate(items, 1):
    r = None
    for attempt in range(3):
        try:
            r = rag_pipeline(item["question"])
            break
        except Exception as e:
            print(f"[{i}] {type(e).__name__}, waiting 60s (attempt {attempt + 1}/3)")
            time.sleep(60)
    if r is None:
        print(f"[{i}] FAILED: {item['question']}")
        continue
    q = score(item["answer"], r["answer"])
    log_request(r, quality=q, run_id=RUN_ID)
    print(f"[{i}] q={q:.2f} | {r['latency']:.1f}s | ${r['cost']:.6f} | {item['question']}")
    time.sleep(1)

