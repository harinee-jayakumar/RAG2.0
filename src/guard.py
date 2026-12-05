import re

PLANETS = {"mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"}
MOONS = {"io", "europa", "ganymede", "callisto", "titan", "enceladus", "triton",
         "phobos", "deimos", "ceres", "pluto", "eris", "haumea", "makemake"}
ENTITIES = PLANETS | MOONS

def signature(q):
    q = re.sub(r"earth\s+(years?|days?)", "", q.lower())
    return [w for w in re.findall(r"[a-z]+", q) if w in ENTITIES]

def same_entities(a, b):
    sa, sb = signature(a), signature(b)
    if not sa or not sb:
        return True          # one question names nothing, so let the score decide
    return sa == sb
