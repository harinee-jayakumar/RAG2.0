import re

PLANETS = {"mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"}
COMPLEX_PHRASES = ["why", "compare", "explain", "differ", "difference",
                   "how can", "what makes", "because", "cause"]
MAX_SIMPLE_WORDS = 12

def classify(query):
    """Returns (label, reasons)."""
    q = query.lower()
    words = re.findall(r"[a-z']+", q)
    reasons = []
    for p in COMPLEX_PHRASES:
        if p in q:
            reasons.append(f"has '{p}'")
            break
    if len(words) > MAX_SIMPLE_WORDS:
        reasons.append(f"long ({len(words)} words)")
    named = {w for w in words if w in PLANETS}
    if len(named) >= 2:
        reasons.append(f"names {len(named)} planets")
    return ("complex" if reasons else "simple"), reasons
