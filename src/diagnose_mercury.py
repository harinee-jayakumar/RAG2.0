import json, os, sqlite3
from guard import same_entities, signature
from retrieve import build_index, retrieve

Q = "Is Mercury hotter than Venus?"
SAVED = "Why is Venus hotter than Mercury?"

print("1. Guard")
print("   asked:", signature(Q), "| saved question:", signature(SAVED), "->",
      "same, a hit would be allowed" if same_entities(Q, SAVED) else "different, a hit is blocked")

print("\n2. Live log rows that mention Mercury")
db = sqlite3.connect("logs.db")
rows = db.execute("SELECT id, COALESCE(cache_hit, 0), query, answer FROM requests "
                  "WHERE run_id = 'live' AND LOWER(query) LIKE '%mercury%' ORDER BY id").fetchall()
for i, hit, q, a in rows:
    print(f"   {i} | {'HIT ' if hit else 'MISS'} | {q}\n        -> {' '.join(a.split())[:160]}")
if not rows:
    print("   none")

print("\n3. Saved cache file")
if os.path.exists("cache_store.json"):
    ents = json.load(open("cache_store.json", encoding="utf-8-sig"))["entries"]
    print(f"   {len(ents)} entries, {sum(1 for e in ents if not e.get('query'))} with no stored question (the guard cannot check these)")
    for e in ents:
        q = e.get("query") or ""
        if "mercury" in q.lower() or "venus" in q.lower():
            print(f"   saved: {q} -> {' '.join(e['result']['answer'].split())[:120]}")
else:
    print("   no cache_store.json")

print("\n4. Retrieval for the question")
chunks, vectors = build_index()
for s, c in retrieve(Q, chunks, vectors, 3):
    print(f"   {s:.3f}  {c[:70]!r}")

print("\n5. What the model answers now (takes about 10 s)")
from generate import rag_pipeline
print("  ", " ".join(rag_pipeline(Q)["answer"].split()))
