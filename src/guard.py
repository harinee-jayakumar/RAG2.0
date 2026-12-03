import re

PLANETS = {"mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"}

def signature(q):
    return [w for w in re.findall(r"[a-z]+", q.lower()) if w in PLANETS]

def same_entities(a, b):
    return signature(a) == signature(b)
