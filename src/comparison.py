import re

HIGHER = {"hotter", "bigger", "larger", "heavier", "older", "farther", "further", "longer",
          "taller", "faster", "brighter", "denser", "wider", "greater", "higher", "deeper", "stronger"}
LOWER = {"colder", "cooler", "smaller", "lighter", "younger", "closer", "shorter", "slower",
         "dimmer", "thinner", "narrower", "lower", "weaker", "shallower"}
_ADJ = "|".join(sorted(HIGHER | LOWER, key=len, reverse=True))
PATTERN = re.compile(
    r"^\s*(?:is|are|was|were)\s+(?:the\s+)?(.+?)\s+(" + _ADJ + r")\s+than\s+(?:the\s+)?(.+?)\s*\??\s*$", re.I)
NUM = re.compile(r"(-?\d[\d,]*(?:\.\d+)?)\s*(\u00b0\s?[CF]|%|kilometres|kilometers|km|years|days|hours|minutes|AU)?", re.I)

def _fmt(v, unit):
    s = f"{v:,.0f}" if float(v).is_integer() else f"{v:g}"
    if not unit:
        return s
    return s + unit if unit.startswith("\u00b0") or unit == "%" else f"{s} {unit}"

def check_comparison(query, answer):
    """For 'Is A hotter than B?' questions answered Yes or No, check the verdict against the
    numbers the answer itself cites. Returns (answer, status): na, consistent, corrected, unverifiable."""
    m = PATTERN.match(query)
    if not m or re.search(r"\bor\b", query, re.I):
        return answer, "na"
    said = re.match(r"\s*(yes|no)\b", answer, re.I)
    if not said:
        return answer, "na"
    says_yes = said.group(1).lower() == "yes"
    a, adj, b = m.group(1).strip(), m.group(2).lower(), m.group(3).strip()

    spans = []
    for name, key in ((a, "a"), (b, "b")):
        for mm in re.finditer(re.escape(name), answer, re.I):
            spans.append((mm.start(), mm.end(), key))
    spans.sort()
    if {k for _, _, k in spans} != {"a", "b"}:
        return answer, "unverifiable"

    vals = {"a": [], "b": []}
    for i, (s, e, key) in enumerate(spans):
        end = spans[i + 1][0] if i + 1 < len(spans) else len(answer)
        for nm in NUM.finditer(answer[e:end]):
            vals[key].append((float(nm.group(1).replace(",", "")), (nm.group(2) or "").replace(" ", "")))
    if not vals["a"] or not vals["b"]:
        return answer, "unverifiable"
    if len({v for v, _ in vals["a"]}) > 1 or len({v for v, _ in vals["b"]}) > 1:
        return answer, "unverifiable"
    (va, ua), (vb, ub) = vals["a"][0], vals["b"][0]
    if ua and ub and ua.lower() != ub.lower():
        return answer, "unverifiable"
    if va == vb:
        return answer, "unverifiable"
    unit = ua or ub
    true_claim = (va > vb) if adj in HIGHER else (va < vb)
    if says_yes == true_claim:
        return answer, "consistent"
    A, B = a[:1].upper() + a[1:], b[:1].upper() + b[1:]
    verdict = "Yes." if true_claim else "No."
    neg = "" if true_claim else "not "
    return (f"{verdict} {A} ({_fmt(va, unit)}) is {neg}{adj} than {B} ({_fmt(vb, unit)}), "
            f"going by the figures in the context."), "corrected"
