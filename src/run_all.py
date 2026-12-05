import os, sqlite3, subprocess, sys

RUNS = ("baseline-4", "cache-3")
EVAL = "eval_v2_full.json"

if "--reset" in sys.argv:
    db = sqlite3.connect("logs.db")
    for run in RUNS:
        n = db.execute("DELETE FROM requests WHERE run_id = ?", (run,)).rowcount
        print(f"reset {run}: removed {n} rows")
    db.commit()
    db.close()

steps = [
    ["src/run_compare.py", "baseline", RUNS[0], EVAL],
    ["src/run_compare.py", "cache", RUNS[1], EVAL],
    ["src/check_runs.py"],
    ["src/compare_runs.py", RUNS[0], RUNS[1]],
]
if os.path.exists("src/audit2.py"):
    steps.insert(3, ["src/audit2.py", RUNS[1]])

for step in steps:
    print("\n=== " + " ".join(step) + " ===", flush=True)
    code = subprocess.run([sys.executable] + step).returncode
    if code:
        sys.exit(f"stopped: {' '.join(step)} exited with code {code}")
print("\nall steps finished")
