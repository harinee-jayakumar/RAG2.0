import sqlite3

db = sqlite3.connect("logs.db")
def rows(run):
    return db.execute(
        "SELECT query, answer, quality, latency, COALESCE(cache_hit, 0) FROM requests "
        "WHERE run_id = ? ORDER BY id", (run,)).fetchall()

base, cache = rows("baseline-4"), rows("cache-3")
n = len(cache) // 2
hits = [r for r in cache if r[4]]
print(f"baseline-4: {len(base)} rows | cache-3: {len(cache)} rows | hits: {len(hits)} "
      f"({len(hits) / len(cache):.0%})\n")

print("1. Like-for-like latency: the 30 originals are model calls in both runs")
b = [r[3] for r in base[:n]]
c = [r[3] for r in cache[:n] if not r[4]]
print(f"   baseline-4 originals avg: {sum(b) / len(b):.1f} s | cache-3 originals avg: {sum(c) / len(c):.1f} s")
print("   (if cache-3 is much faster here, the latency gain is machine noise, not the cache)\n")

print("2. Hits, checked against the original question's answer")
bad = 0
for i in range(n):
    o, r = cache[i], cache[n + i]
    if r[4]:
        same = r[1].strip() == o[1].strip()
        bad += not same
        print(f"   {'ok   ' if same else 'WRONG'} | {r[0]}")
print(f"   hits among the 30 originals (should be 0): {sum(r[4] for r in cache[:n])}")
print(f"   wrong reuse: {bad}\n")

print("3. Questions where quality differs between runs")
bq = {r[0]: r for r in base}
for r in cache:
    x = bq.get(r[0])
    if x and r[2] is not None and x[2] is not None and abs(r[2] - x[2]) > 1e-9:
        print(f"   base {x[2]:.2f} -> cache {r[2]:.2f} | {'HIT ' if r[4] else 'MISS'} | {r[0]}")
