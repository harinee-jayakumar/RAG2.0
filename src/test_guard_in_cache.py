from cache import SemanticCache, lookup, embed

def fake(answer, query):
    return {"answer": answer, "query": query, "model": "x", "input_tokens": 1,
            "output_tokens": 1, "cost": 0.0, "retrieval_latency": 0.0,
            "latency": 1.0, "top_score": 0.5}

cache = SemanticCache()
q = "Why is Venus hotter than Mercury?"
cache.store(embed(q), fake("Greenhouse effect.", q))

hit, _ = lookup("What makes Venus hotter than Mercury?", cache)
print("paraphrase     ->", "HIT (correct)" if hit else "MISS (wrong)")

hit, _ = lookup("Why is Mercury hotter than Venus?", cache)
print("swapped planets ->", "MISS (correct)" if not hit else "HIT (wrong)")
