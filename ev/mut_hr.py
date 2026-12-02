import subprocess, sys, shutil, tempfile, pathlib
src = pathlib.Path(sys.argv[1]).read_text()
M = [
 ("class_red->INTRODUCED", 'return INHERITED if main[name] == "red" else INTRODUCED', 'return INTRODUCED'),
 ("rowR drop named", 'c == INHERITED and n in f.named', 'c == INHERITED'),
 ("conflict False", '"conflict": f.merge_state == "DIRTY"', '"conflict": False'),
 ("unread head False", 'if head in UNREAD_HEAD:', 'if False:'),
 # own extra mutants
 ("moved False", '"moved": f.asked != f.live', '"moved": False'),
 ("pr_only dropped", 'if name in pr_only:', 'if False:'),
 ("carried ignored", 'if f.carried:\n                continue', 'if False:\n                continue'),
 ("pending verdict->PENDING", '"verdict": (READY, None),\n                 "train": (PENDING, "checks")', '"verdict": (PENDING, "checks"),\n                 "train": (PENDING, "checks")'),
 ("unread row False", '"unread": UNREAD in req', '"unread": False'),
 ("approval train READY", '"train": (PENDING, "approval")', '"train": (READY, "approval")'),
 ("main cancelled ok", 'main[name] not in ("green", "red")', 'main[name] not in ("green", "red", "cancelled")'),
]
for name, a, b in M:
    assert src.count(a) == 1, (name, src.count(a))
    d = tempfile.mkdtemp(); p = pathlib.Path(d) / "head_ready.py"
    p.write_text(src.replace(a, b))
    r = subprocess.run([sys.executable, "-I", str(p), "--self-test"], capture_output=True, text=True)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print(f"{'KILLED' if r.returncode else 'SURVIVED'} {name}: rc={r.returncode} {r.stdout.splitlines()[-1]} | {fails[:1]}")
