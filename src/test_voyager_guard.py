from cache import SemanticCache, lookup, embed

def fake(a, q):
    return {"answer": a, "query": q, "model": "x", "input_tokens": 1, "output_tokens": 1,
            "cost": 0.0, "retrieval_latency": 0.0, "latency": 1.0, "top_score": 0.5}

cache = SemanticCache()
q1 = "When did Voyager 1 enter interstellar space?"
cache.store(embed(q1), fake("August 2012.", q1), query=q1)
for q, want in [("In what year did Voyager 1 reach interstellar space?", "HIT"),
                ("When did Voyager 2 enter interstellar space?", "MISS"),
                ("When did Apollo 11 land on the Moon?", "MISS")]:
    hit, _ = lookup(q, cache)
    score = float(embed(q1) @ embed(q))
    got = "HIT" if hit else "MISS"
    print(f"{'ok   ' if got == want else 'WRONG'} | {got} (want {want}) | similarity {score:.3f} | {q}")
