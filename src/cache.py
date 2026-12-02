import re, time
import numpy as np
from retrieve import model

CORPUS_VERSION = "v1"   # bump this whenever documents are re-ingested
THRESHOLD = 0.80        # starting guess, we tune it properly later

def normalize(q):
    q = re.sub(r"[^\w\s]", "", q.lower())
    return re.sub(r"\s+", " ", q).strip()

def embed(q):
    return model.encode([normalize(q)], normalize_embeddings=True)[0]

class SemanticCache:
    def __init__(self):
        self.vectors = []
        self.entries = []

    def nearest(self, q_vec):
        if not self.vectors:
            return None, 0.0
        scores = np.array(self.vectors) @ q_vec
        i = int(np.argmax(scores))
        return self.entries[i], float(scores[i])

    def store(self, q_vec, result, version=CORPUS_VERSION):
        ans = result["answer"].strip()
        if not ans or "i don't know" in ans.lower():
            return False        # never cache refusals or empty answers
        self.vectors.append(q_vec)
        self.entries.append({"result": result, "version": version, "time": time.time()})
        return True

def cached_answer(query, cache, threshold=THRESHOLD):
    start = time.time()
    q_vec = embed(query)
    entry, score = cache.nearest(q_vec)
    if entry and score >= threshold and entry["version"] == CORPUS_VERSION:
        r = dict(entry["result"])
        r.update(query=query, model="cache", input_tokens=0, output_tokens=0,
                 cost=0.0, retrieval_latency=0.0, latency=time.time() - start,
                 cache_hit=1, cache_score=score)
        return r
    from generate import rag_pipeline
    r = rag_pipeline(query)
    r["cache_hit"] = 0
    cache.store(q_vec, r)
    return r

