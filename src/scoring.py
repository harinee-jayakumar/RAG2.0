import re

def score(expected, answer):
    ans = answer.lower().replace(",", "")
    nums = re.findall(r"\d[\d.]*\d|\d", expected.replace(",", ""))
    if nums:
        terms = nums
    else:
        terms = [w for w in re.findall(r"[a-zA-Z]+", expected.lower()) if len(w) > 4]
    if not terms:
        return None
    found = sum(1 for t in terms if t in ans or t.rstrip("0").rstrip(".") in ans)
    return found / len(terms)
