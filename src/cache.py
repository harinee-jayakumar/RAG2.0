import json, os, re, time
import numpy as np
from retrieve import model
from guard import same_entities
from comparison import check_comparison

CORPUS_VERSION = "v2"        # bump this whenever documents are re-ingested
THRESHOLD = 0.86             # chosen from the pair sweep (with the entity guard)
TTL_SECONDS = 24 * 3600      # entries expire after 24 hours

def normalize(q):
    q = re.sub(r"[^\w\s]", "", q.lower())
    return re.sub(r"\s+", " ", q).strip()

def embed(q):
    return model.encode([normalize(q)], normalize_embeddings=True)[0]

REFUSAL_PHRASES = ("i don't know", "i do not know", "does not provide", "doesn't provide",
                   "does not contain", "doesn't contain", "not mentioned", "no information",
                   "cannot answer", "can't answer", "unable to answer", "not enough information",
                   "does not mention", "doesn't mention", "no mention")

def is_refusal(ans):
    a = ans.strip().lower()
    return (not a) or any(p in a for p in REFUSAL_PHRASES)

class SemanticCache:
    def __init__(self, path=None):
        self.path = path            # None = in-memory only
        self.vectors = []
        self.entries = []
        if path and os.path.exists(path):
            self._load()

    def _load(self):
        try:
            with open(self.path, encoding="utf-8-sig") as f:
                data = json.load(f)
            self.vectors = [np.array(v, dtype=np.float32) for v in data["vectors"]]
            self.entries = data["entries"]
        except Exception:
            self.vectors, self.entries = [], []   # unreadable file: start empty

    def _save(self):
        if not self.path:
            return
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"vectors": [v.tolist() for v in self.vectors],
                       "entries": self.entries}, f, default=str)
        os.replace(tmp, self.path)

    def nearest(self, q_vec, version, ttl, query=None):
        """Closest entry that is valid: right version, not expired, same planets."""
        if not self.vectors:
            return None, 0.0
        scores = np.array(self.vectors) @ q_vec
        now = time.time()
        for i, e in enumerate(self.entries):
            if e["version"] != version or now - e["time"] > ttl:
                scores[i] = -1.0
            elif query is not None and e.get("query") is not None and not same_entities(query, e["query"]):
                scores[i] = -1.0
        i = int(np.argmax(scores))
        return self.entries[i], float(scores[i])

    def store(self, q_vec, result, version=None, query=None):
        ans = result["answer"].strip()
        if is_refusal(ans):
            return False        # never cache refusals or empty answers
        if result.get("verification") in ("corrected", "unverifiable"):
            return False        # never cache a comparison answer that could not be verified
        self.vectors.append(np.asarray(q_vec, dtype=np.float32))
        self.entries.append({"result": result,
                             "query": query or result.get("query"),
                             "version": version or CORPUS_VERSION,
                             "time": time.time()})
        self._save()
        return True

def lookup(query, cache, threshold=THRESHOLD, version=None, ttl=TTL_SECONDS):
    """Returns (hit_result or None, query_vector). Never calls the LLM."""
    version = version or CORPUS_VERSION
    start = time.time()
    q_vec = embed(query)
    entry, score = cache.nearest(q_vec, version, ttl, query)
    if entry is not None and score >= threshold:
        _, status = check_comparison(query, entry["result"]["answer"])
        if status in ("corrected", "unverifiable"):
            return None, q_vec
        r = dict(entry["result"])
        r.update(query=query, model="cache", input_tokens=0, output_tokens=0,
                 cost=0.0, retrieval_latency=0.0, latency=time.time() - start,
                 cache_hit=1, cache_score=score)
        return r, q_vec
    return None, q_vec

def cached_answer(query, cache, threshold=THRESHOLD):
    hit, q_vec = lookup(query, cache, threshold)
    if hit:
        return hit
    from generate import rag_pipeline
    r = rag_pipeline(query)      # if this raises, nothing is cached
    r["cache_hit"] = 0
    cache.store(q_vec, r, query=query)
    return r



