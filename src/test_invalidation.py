import time
from cache import SemanticCache, lookup, embed

def fake(answer):
    return {"answer": answer, "model": "x", "input_tokens": 1, "output_tokens": 1,
            "cost": 0.0, "retrieval_latency": 0.0, "latency": 1.0, "top_score": 0.5}

cache = SemanticCache()
q = "How many moons does Saturn have?"
para = "What is the number of moons Saturn has?"

cache.store(embed(q), fake("Saturn has 146 moons."))
hit, _ = lookup(para, cache)
print("1. fresh entry, same version  ->", "HIT (correct)" if hit else "MISS (wrong)")
hit, _ = lookup(para, cache, version="v3")
print("2. corpus bumped to v3        ->", "MISS (correct)" if not hit else "HIT (wrong)")
cache.store(embed(q), fake("Saturn has 150 moons."), version="v3")
hit, _ = lookup(para, cache, version="v3")
print("3. new v3 entry served        ->", hit["answer"] if hit else "MISS (wrong)")
time.sleep(0.1)
hit, _ = lookup(para, cache, ttl=0.05)
print("4. entry older than the TTL   ->", "MISS (correct)" if not hit else "HIT (wrong)")
print("5. refusal stored?            ->", cache.store(embed("x?"), fake("I don't know.")), "(False is correct)")
print("6. empty answer stored?       ->", cache.store(embed("y?"), fake("  ")), "(False is correct)")
print("7. 'does not mention' stored? ->", cache.store(embed("z?"), fake("The context does not mention it.")), "(False is correct)")
