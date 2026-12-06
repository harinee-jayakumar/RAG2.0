p = "dashboard/Ask.py"
s = open(p, encoding="utf-8-sig").read()
s = s.replace("cols = st.columns(4)", "cols = st.columns(5)")
s = s.replace('("Swapped planets", "Why is Mercury hotter than Venus?"),',
              '("Voyager 1", "When did Voyager 1 enter interstellar space?"),\n'
              '    ("Voyager 2: near-miss", "When did Voyager 2 enter interstellar space?"),')
open(p, "w", encoding="utf-8").write(s)
print("patched" if "Voyager 2: near-miss" in s and "st.columns(5)" in s else "NOT patched")
