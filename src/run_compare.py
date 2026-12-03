import json, sys, time
import litellm
from generate import rag_pipeline
from cache import SemanticCache, cached_answer
from logging_db import log_request
from scoring import score

litellm.suppress_debug_info = True

mode, run_id = sys.argv[1], sys.argv[2]          # mode: baseline or cache
path = sys.argv[3] if len(sys.argv) > 3 else "eval_full.json"
cache = SemanticCache()

items = json.load(open(path, encoding="utf-8-sig"))
for i, item in enumerate(items, 1):
    r = None
    for attempt in range(3):
        try:
            if mode == "cache":
                r = cached_answer(item["question"], cache)
            else:
                r = rag_pipeline(item["question"])
                r["cache_hit"] = 0
            break
        except Exception as e:
            print(f"[{i}] {type(e).__name__}, retrying ({attempt + 1}/3)")
            time.sleep(10)
    if r is None:
        print(f"[{i}] FAILED: {item['question']}")
        continue
    q = score(item["answer"], r["answer"])
    log_request(r, quality=q, run_id=run_id)
    tag = "HIT " if r.get("cache_hit") else "MISS"
    qs = "n/a" if q is None else f"{q:.2f}"
    print(f"[{i}] {tag} q={qs} | {r['latency']:.2f}s | ${r['cost']:.6f} | {item['question']}")
