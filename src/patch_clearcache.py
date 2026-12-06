p = "dashboard/Ask.py"
s = open(p, encoding="utf-8-sig").read()
old = 'if not os.environ.get("DEMO_MODE") and st.button("Clear cache"):'
new = 'if st.button("Clear cache"):'
if old in s:
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
    print("patched: the Clear cache button is always shown")
elif new in s:
    print("already done")
else:
    print("NOT patched, send me: Get-Content dashboard\\Ask.py | Select-String 'Clear cache'")
