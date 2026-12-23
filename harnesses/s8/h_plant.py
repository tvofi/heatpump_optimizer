#!/usr/bin/env python3
"""Plant a one-sentence 60-word comment before a skipped and before a read comment; does comment_ratchet see it?
usage: h_plant.py ROOT TMPDIR  (TMPDIR is created: a git repo of the tree with one commit)."""
import shutil, subprocess, sys
from pathlib import Path
root, tmp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(root, tmp, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null", *a], cwd=tmp, check=True, capture_output=True, text=True).stdout
git("init", "-q"); git("add", "-A"); git("commit", "-qm", "base"); git("commit", "-qm", "second", "--allow-empty")
sys.path.insert(0, str(tmp / "tests")); import comment_ratchet as CR
plant = "// " + " ".join(["planted"] + ["word"] * 58 + ["end."])
for f, lines in (("tests/card.mjs", {"skipped": 1758, "read": None}), ("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", {"skipped": None, "read": None})):
    text = (tmp / f).read_text(); L = text.split("\n")
    held = {u[1] for u in CR.text_ledger.units_of(f, text, "D5") if u[2] == "comment"}
    if lines["skipped"] is None:  # first own-line comment the scanner never takes
        lines["skipped"] = next(n for n, l in enumerate(L, 1) if n >= 13500 and l.lstrip().startswith("//") and l.strip() not in "\n".join(u[3] for u in CR.text_ledger.units_of(f, text, "D5")))
    lines["read"] = sorted(n for n in held if n > 100 and L[n - 1].lstrip().startswith("//") and not L[n - 2].strip())[0]
    base = CR.long_units(f, text)
    for name, n in lines.items():
        new = "\n".join(L[:n - 1] + ["", plant, ""] + L[n - 1:])
        head = CR.long_units(f, new)
        (tmp / f).write_text(new)
        p = subprocess.run([sys.executable, "tests/comment_ratchet.py", "--base", "HEAD"], cwd=tmp, capture_output=True, text=True)
        (tmp / f).write_text(text)
        print(f"{Path(f).name} {name} line={n}: long_units {len(base)} -> {len(head)}; planted_listed={any(q.startswith('planted') for _, q in head)}; cli_rc={p.returncode} :: {p.stdout.strip().splitlines()[-1]}")
        for l in p.stdout.splitlines():
            if l.startswith(("RESULT", "REFUSE")): print("    " + l[:160])
