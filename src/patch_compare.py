p = "dashboard/pages/Compare.py"
s = open(p, encoding="utf-8-sig").read()
s = s.replace('("baseline-3", "cache-2")', '("baseline-4", "cache-3")')
note = ('st.subheader("Run summary")\n'
        'st.caption("Latency caution: in baseline-4 vs cache-3 the same model calls were also faster in '
        'the second run (about 10 s against 6.5 s), so the p50 and p95 gains come from the machine, '
        'not the cache. Rely on cost and hit rate, and on hits taking about 0.03 s.")')
if "Latency caution" not in s:
    s = s.replace('st.subheader("Run summary")', note)
open(p, "w", encoding="utf-8").write(s)
print("patched" if "Latency caution" in s else "NOT patched")
