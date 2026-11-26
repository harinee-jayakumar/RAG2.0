import numpy as np
from sentence_transformers import SentenceTransformer
from ingest import load_text, heading_chunks

model = SentenceTransformer("all-MiniLM-L6-v2")

def build_index():
    text = load_text()["solar_system.txt"]
    chunks = heading_chunks(text)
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
    for q in [
        "How many moons does Saturn have?",
        "How many known moons does Jupiter have?",
        "Why is Venus hotter than Mercury?",
    ]:
        print(f"\nQ: {q}")
        for score, chunk in retrieve(q, chunks, vectors):
            print(f"  {score:.3f}  {chunk[:60]!r}")
