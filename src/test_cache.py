from cache import SemanticCache, cached_answer
from logging_db import log_request

cache = SemanticCache()
qs = [
    "How many moons does Saturn have?",
    "What is the number of moons Saturn has?",
    "How many moons does Jupiter have?",
]
for q in qs:
    r = cached_answer(q, cache)
    log_request(r, run_id="cache-test", route=None)
    status = "HIT " if r["cache_hit"] else "MISS"
    print(f"{status} | {r['latency']:.2f}s | ${r['cost']:.6f} | {q}\n     -> {r['answer']}\n")
