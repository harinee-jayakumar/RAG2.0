import generate

QS = [
    "Is Mercury hotter than Venus?",
    "Why is Mercury hotter than Venus?",
    "Why is Venus hotter than Mercury?",
    "How many moons does Saturn have?",
    "Who won the 2022 football world cup?",
]
NEW = ("You answer questions using ONLY the context provided. Before answering a comparison, "
       "compare the numbers in the context. If the question assumes something the context contradicts, "
       "say so plainly and give the correct fact. If the context does not contain the answer, "
       "say \"I don't know.\" Keep answers short and factual.")
OLD = generate.SYSTEM
for name, prompt in (("current", OLD), ("candidate", NEW)):
    generate.SYSTEM = prompt
    print(f"\n== {name} prompt ==")
    for q in QS:
        print(f"Q: {q}\n   {' '.join(generate.rag_pipeline(q)['answer'].split())}")
