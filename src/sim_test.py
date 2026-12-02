from cache import embed

base = "How many moons does Saturn have?"
tests = [
    ("paraphrase", "Saturn's moon count?"),
    ("paraphrase", "What is the number of moons Saturn has?"),
    ("paraphrase", "how many moons does saturn have"),
    ("near-miss", "How many known moons does Jupiter have?"),
    ("near-miss", "How many moons does Neptune have?"),
    ("near-miss", "What are Saturn's rings made of?"),
    ("unrelated", "Who won the 2022 football world cup?"),
]
b = embed(base)
print(f"Base: {base}\n")
for kind, q in tests:
    print(f"{float(b @ embed(q)):.3f}  {kind:10s} {q}")
