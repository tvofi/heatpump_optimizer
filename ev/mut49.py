"""Reviewer-built: mutants of tests/structure.py judged by unsettled_row_self_check(). usage: mut49.py <disposable clone>"""
import pathlib, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); p = R / "tests/structure.py"; s = p.read_text()
i = s.index("def measure_at_rev")
seam = '            SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"\n'
assert seam in s[i:]
rule = "unsettled = absent | (rows - set(base_table if main_recorded is None else main_recorded))"
assert s.count(rule) == 1
M = {"branch_recorded_at_decides": s.replace(rule, "unsettled = absent | (rows - set(recorded_table or {}))"),
     "seam_map_not_switched": s[:i] + s[i:].replace(seam, "", 1)}
CODE = ("import sys;sys.path.insert(0,'tests');import structure;c=structure.unsettled_row_self_check();"
        "print(len(c),'checks, failed:',[n for n,o in c if not o])")
try:
    for k, t in M.items():
        p.write_text(t)
        r = subprocess.run([sys.executable, "-c", CODE], cwd=R, capture_output=True, text=True)
        print(f"RESULT {k}: {(r.stdout or r.stderr[-200:]).strip()}", flush=True)
finally:
    p.write_text(s)
