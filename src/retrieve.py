import numpy as np
from sentence_transformers import SentenceTransformer
from ingest import all_chunks

model = SentenceTransformer("all-MiniLM-L6-v2")

def build_index():
    chunks = [c for _, c in all_chunks()]
    vectors = model.encode(chunks, normalize_embeddings=True)
    return chunks, vectors

def retrieve(query, chunks, vectors, k=3):
    q = model.encode([query], normalize_embeddings=True)[0]
    scores = vectors @ q          # cosine similarity, since vectors are normalized
    top = np.argsort(scores)[::-1][:k]
    return [(float(scores[i]), chunks[i]) for i in top]

if __name__ == "__main__":
    chunks, vectors = build_index()
    print(f"Indexed {len(chunks)} chunks, vector size {vectors.shape[1]}")
    for q in ["How many moons does Saturn have?", "What is the surface temperature of Titan?"]:
        print(f"\nQ: {q}")
        for score, chunk in retrieve(q, chunks, vectors):
            print(f"  {score:.3f}  {chunk[:60]!r}")
