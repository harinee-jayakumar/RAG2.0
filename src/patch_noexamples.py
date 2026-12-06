import re
p = "dashboard/Ask.py"
s = open(p, encoding="utf-8-sig").read()
s = re.sub(r'\ndef set_q\(text\):\n    st\.session_state\.q = text\n', '\n', s)
s = re.sub(r'st\.markdown\("\*\*Examples\*\*"\)\n.*?use_container_width=True\)\n\n', '', s, flags=re.S)
open(p, "w", encoding="utf-8").write(s)
gone = all(x not in s for x in ("Examples", "examples", "set_q", "col.button"))
print("patched: example buttons removed" if gone else "NOT patched, send me: Get-Content dashboard\\Ask.py | Select-String 'xample|set_q'")
