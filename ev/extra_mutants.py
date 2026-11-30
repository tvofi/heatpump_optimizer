import pathlib, subprocess, sys, os
CS = "tests/case_select.py"
M = {
 "X1-union-flag-refusal-dropped": ('    if "--union" in argv:\n', '    if False:\n'),
 "X2-stale-ancestry-against-HEAD-not-ref": ('            p = ancestry_problem(e, str(ROOT / script), ref)\n', '            p = ancestry_problem(e, str(ROOT / script))\n'),
 "X3-entry-drops-at": ('"header_hash": e["header_hash"], "at": e.get("at", ""),', '"header_hash": e["header_hash"], "at": "",'),
 "X4-dumps-drops-at": ('json.dumps(e["blob"]), json.dumps(e["header_hash"]), json.dumps(e.get("at", ""))))', 'json.dumps(e["blob"]), json.dumps(e["header_hash"]), json.dumps("")))'),
 "X5-stale-out-not-written": ('        Path(out).write_text("".join(f"{x}\\n" for x in todo))\n', '        Path(out).write_text("")\n'),
 "X6-underscoped-needs-loop-dropped": ('            for item in sorted(set(sb["needs"]) - set(sa["needs"])):\n', '            for item in []:\n'),
 "X7-record-at-not-head": ('"header_hash": header_hash, "at": _head(),', '"header_hash": header_hash, "at": "",'),
}
only = sys.argv[1:] 
for name,(old,new) in M.items():
    if only and name not in only: continue
    p = pathlib.Path(CS); t = p.read_text()
    if t.count(old)!=1: print(name, "SITE", t.count(old)); continue
    try:
        p.write_text(t.replace(old,new))
        r = subprocess.run([sys.executable, CS, "--self-test"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH="tests/hastub"), timeout=1800)
    finally:
        p.write_text(t)
    red=[l.strip() for l in r.stdout.splitlines() if l.startswith("  FAIL ")]
    print(f"{name}: exit {r.returncode} -> {'KILLED' if r.returncode else 'SURVIVED'}")
    for l in (red or ([r.stderr.strip().splitlines()[-1]] if r.returncode and r.stderr.strip() else []))[:4]: print("   ", l[:220])
