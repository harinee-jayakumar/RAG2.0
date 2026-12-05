import os
from cache import SemanticCache, lookup, embed

PATH = "test_cache_store.json"
if os.path.exists(PATH):
    os.remove(PATH)

def fake(answer, query):
    return {"answer": answer, "query": query, "model": "x", "input_tokens": 1,
            "output_tokens": 1, "cost": 0.0, "retrieval_latency": 0.0,
            "latency": 1.0, "top_score": 0.5}

q = "How many moons does Saturn have?"
c1 = SemanticCache(PATH)
c1.store(embed(q), fake("Saturn has 146 moons.", q), query=q)
print("1. file written              ->", os.path.exists(PATH))

c2 = SemanticCache(PATH)        # simulates a restart
print("2. entries after restart     ->", len(c2.entries), "(1 is correct)")

hit, _ = lookup("What is the number of moons Saturn has?", c2)
print("3. paraphrase after restart  ->", "HIT (correct)" if hit else "MISS (wrong)")

hit, _ = lookup("How many moons does Jupiter have?", c2)
print("4. near-miss after restart   ->", "MISS (correct)" if not hit else "HIT (wrong)")

hit, _ = lookup("What is the number of moons Saturn has?", c2, version="v3")
print("5. version bump after restart->", "MISS (correct)" if not hit else "HIT (wrong)")

with open(PATH, "w") as f:
    f.write("not valid json")
c3 = SemanticCache(PATH)
print("6. corrupted file            ->", len(c3.entries), "entries, no crash (0 is correct)")

os.remove(PATH)


