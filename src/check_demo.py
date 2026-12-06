from generate import rag_pipeline
from retrieve import build_index, retrieve

CHECKS = [
    ("How many moons does Saturn have?", "146"),
    ("What is the number of moons Saturn has?", "146"),
    ("How many moons does Jupiter have?", "95"),
    ("What makes Venus so hot?", "greenhouse"),
    ("When did Voyager 1 enter interstellar space?", "2012"),
    ("When did Voyager 2 enter interstellar space?", "2018"),
]
chunks, vectors = build_index()
for q, must in CHECKS:
    r = rag_pipeline(q)
    top = retrieve(q, chunks, vectors, 3)[0][1][:40].replace("\n", " ")
    ok = must in r["answer"].replace(",", "").lower()
    print(f"{'OK   ' if ok else 'WRONG'} | {q}\n        top chunk: {top!r}\n        answer: {' '.join(r['answer'].split())[:200]}")
