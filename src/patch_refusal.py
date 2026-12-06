p = "src/cache.py"
s = open(p, encoding="utf-8-sig").read()
func = '''REFUSAL_PHRASES = ("i don't know", "i do not know", "does not provide", "doesn't provide",
                   "does not contain", "doesn't contain", "not mentioned", "no information",
                   "cannot answer", "can't answer", "unable to answer", "not enough information")

def is_refusal(ans):
    a = ans.strip().lower()
    return (not a) or any(p in a for p in REFUSAL_PHRASES)

'''
if "def is_refusal" not in s:
    s = s.replace("class SemanticCache:", func + "class SemanticCache:", 1)
s = s.replace('if not ans or "i don\'t know" in ans.lower():', "if is_refusal(ans):")
open(p, "w", encoding="utf-8").write(s)
print("patched" if "if is_refusal(ans):" in s and "def is_refusal" in s else "NOT patched")
