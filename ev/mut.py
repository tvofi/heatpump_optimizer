import subprocess, sys, pathlib
W = pathlib.Path(sys.argv[1]); F = W / "custom_components/heatpump_optimizer/comfort_band.py"
M = [  # (name, line, old, new)
 ("139_CMP",139,"pair_night > pair_day","pair_night >= pair_day"),
 ("148_CMP",148,"pair_start >= pair_end","pair_start > pair_end"),
 ("157_CMP_lo",157,"pair_day < minimum","pair_day <= minimum"),
 ("157_CMP_hi",157,"pair_day > maximum","pair_day >= maximum"),
 ("167_CMP_lo",167,"pair_night < minimum","pair_night <= minimum"),
 ("167_CMP_top",167,"minimum <= COMFORT","minimum < COMFORT"),
 ("169_CMP",169,"pair_night > maximum","pair_night >= maximum"),
 ("169_GUARD",169,"if pair_night_low or pair_night > maximum:","if False:"),
 ("215_GUARD",215,"if night > day:","if False:"),
 ("246_CMP_lo",246,"day < minimum","day <= minimum"),
 ("246_CMP_hi",246,"day > maximum","day >= maximum"),
 ("255_CMP_lo",255,"night < minimum","night <= minimum"),
 ("255_CMP_top",255,"minimum <= COMFORT","minimum < COMFORT"),
]
only = sys.argv[2:]
orig = F.read_text(); lines = orig.splitlines(keepends=True)
def run():
    p = subprocess.run([sys.executable, "tests/config_flow_steps.py"], cwd=W, env={**__import__("os").environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=200)
    out = p.stdout + p.stderr
    tail = [l for l in out.splitlines() if "FAIL" in l or "PASSED" in l or "checks" in l][:3]
    return p.returncode, tail
try:
    if not only or "NULL" in only:
        print("NULL", *run(), flush=True)
    for n, ln, old, new in M:
        if only and n not in only: continue
        L = list(lines); assert old in L[ln-1], (n, L[ln-1]); L[ln-1] = L[ln-1].replace(old, new, 1)
        F.write_text("".join(L)); rc, t = run()
        print(n, "KILLED" if rc else "SURVIVED", rc, t, flush=True)
finally:
    F.write_text(orig)
