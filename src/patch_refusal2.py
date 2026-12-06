p = "src/cache.py"
s = open(p, encoding="utf-8-sig").read()
s = s.replace('"not enough information")', '"not enough information",\n                   "does not mention", "doesn\'t mention", "no mention")')
open(p, "w", encoding="utf-8").write(s)
print("patched" if "does not mention" in s else "NOT patched (tell me; the earlier refusal patch may not have run)")
