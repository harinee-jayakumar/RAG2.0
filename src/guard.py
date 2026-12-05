import re

PLANETS = {"mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"}
MOONS = {"io", "europa", "ganymede", "callisto", "titan", "enceladus", "mimas", "triton",
         "phobos", "deimos", "charon", "dysnomia"}
BODIES = {"ceres", "pluto", "eris", "haumea", "makemake", "vesta", "bennu", "ryugu", "eros",
          "dimorphos", "arrokoth", "sedna", "halley"}
MISSIONS = {"curiosity", "perseverance", "opportunity", "spirit", "ingenuity", "sojourner",
            "juno", "cassini", "huygens", "messenger", "magellan", "galileo", "dart"}
ENTITIES = PLANETS | MOONS | BODIES | MISSIONS

# Names that come with numbers: "Voyager 1" and "Voyager 2" are different spacecraft.
NUMBERED = r"(voyager|apollo|viking|mariner|pioneer|luna|venera|sputnik)\s*(\d+)?"

def signature(q):
    q = re.sub(r"earth\s+(years?|days?)", "", q.lower())
    sig = []
    for m in re.finditer(NUMBERED + r"|[a-z]+", q):
        if m.group(1):
            sig.append(m.group(1) + (m.group(2) or ""))
        elif m.group(0) in ENTITIES:
            sig.append(m.group(0))
    return sig

def same_entities(a, b):
    sa, sb = signature(a), signature(b)
    if not sa or not sb:
        return True          # one question names nothing, so let the score decide
    return sa == sb
