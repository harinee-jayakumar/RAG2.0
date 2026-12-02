from cache import embed

base = "How many moons does Saturn have?"
tests = [
    "How many moons does Jupiter have?",
    "How many moons does Uranus have?",
    "How many moons does Mars have?",
    "Saturn moon count",
    "Jupiter moon count",
]
b = embed(base)
for q in tests:
    print(f"{float(b @ embed(q)):.3f}  {q}")
