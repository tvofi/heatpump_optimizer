"""Each guard of the join, the receipt and the plan deleted alone in a copy of tests/closure.py; is it seen by
(a) closure.py selftest, (b) join_attack.py? usage: join_mutants.py <work tree>  (the file is restored)"""
import subprocess, sys
from pathlib import Path
W = Path(sys.argv[1]); F = W/"tests/closure.py"; SRC = F.read_text(); HERE = Path(__file__).parent
M = {
 "missing shard not refused": ('faults += [f"shard {k}/{n} is missing" for k in range(1, n + 1) if not seen[k]]', "pass"),
 "doubled shard not refused": ('faults += [f"shard {k} came {c} times" for k, c in sorted(seen.items()) if c > 1]', "pass"),
 "unrecorded script not refused": ('faults += [f"{s}: never recorded" for s in scripts if not ran[s]]', "pass"),
 "script recorded twice not refused": ('faults += [f"{s}: recorded {c} times" for s, c in sorted(ran.items()) if c > 1]', "pass"),
 "stranger not refused": ('faults += [f"{s}: not of the roster" for s in sorted(set(ran) - set(scripts))]', "pass"),
 "matrix not compared": ('if matrix.strip() not in ("", json.dumps([*range(1, n + 1)])):', "if False:"),
 "tree not compared": ('if r["tree"] != tree:', "if False:"),
 "count not compared": ('if r["of"] != n:', "if False:"),
 "plan's scripts not compared": ('or set(r["recordings"]) != set(plan[r["shard"] - 1]):', "or False:"),
 "files not checked": ("faults += _shard_files_faults(d, r)", "pass"),
 "hash not compared": ('if _sha256(d / name) != r["recordings"][s]:', "if False:"),
 "content not checked": ('if rec["script"] != s or not isinstance(rec["files"], list):', "if False:"),
 "full output dir accepted": ('if out_dir.is_dir() and any(out_dir.glob("*.json")):', "if False:"),
 "faults ignored": ("    if faults:\n        for f in faults:\n            print(f\"shard-join", "    if False:\n        for f in faults:\n            print(f\"shard-join"),
 "unreadable receipt silent": ('faults.append(f"{d.name}: no readable receipt ({type(exc).__name__})")', "pass"),
 "unknown price is 0": ("known.get(s, default)", "known.get(s, 0.0)"),
}
run = lambda *a: subprocess.run([sys.executable, *a], cwd=W, capture_output=True, text=True)
live = 0
try:
    for name, (a, b) in M.items():
        if SRC.count(a) != 1: print(f"BAD-PATTERN {name} x{SRC.count(a)}"); live += 1; continue
        F.write_text(SRC.replace(a, b))
        st, ja = run("tests/closure.py", "selftest"), run(str(HERE/"join_attack.py"), str(W))
        live += st.returncode == 0
        print(f"{name:36} selftest {'KILLED' if st.returncode else 'lives '}  join_attack {'KILLED' if ja.returncode else 'lives'}", flush=True)
finally: F.write_text(SRC)
print("RESULT join_mutants: survivors of the selftest", live)
