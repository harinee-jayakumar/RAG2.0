import numpy as np
from sentence_transformers import SentenceTransformer
from ingest import load_text, fixed_chunks, heading_chunks

model = SentenceTransformer("all-MiniLM-L6-v2")

# question -> fact that must appear in a retrieved chunk
TESTS = {
    "How long does Mercury take to orbit the Sun?": "88 Earth days",
    "What percentage of the Solar System's mass does the Sun hold?": "99.86%",
    "What is the average surface temperature of Venus?": "465°C",
    "How many moons does Saturn have?": "146 moons",
    "How many known moons does Jupiter have?": "95 known moons",
    "What is the largest moon in the Solar System?": "Ganymede",
    "How tall is Olympus Mons on Mars?": "22 kilometres",
    "What is the axial tilt of Uranus?": "97.77",
    "How long does Neptune take to orbit the Sun?": "164.80 Earth years",
}

def evaluate(name, chunks, k=3):
    vecs = model.encode(chunks, normalize_embeddings=True)
    top1 = topk = 0
    for q, fact in TESTS.items():
        qv = model.encode([q], normalize_embeddings=True)[0]
        order = np.argsort(vecs @ qv)[::-1][:k]
        hits = [fact.lower() in chunks[i].lower() for i in order]
        top1 += hits[0]
        topk += any(hits)
        if not any(hits):
            print(f"  MISS ({name}): {q}")
    n = len(TESTS)
    sizes = [len(c) for c in chunks]
    print(f"{name}: {len(chunks)} chunks, avg {sum(sizes)//len(sizes)} chars | "
          f"top-1 hit {top1}/{n} | top-{k} hit {topk}/{n}\n")

text = load_text()["solar_system.txt"]
evaluate("fixed", fixed_chunks(text))
evaluate("heading", heading_chunks(text))
