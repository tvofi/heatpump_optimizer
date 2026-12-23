#!/usr/bin/env python3
"""Exposure. argv[1]: tree root (module source), argv[2]: git repository (read only), argv[3]: tip.
Metric: 1:1-changed non-tests/dev .py lines, over non-merge commits, whose string literals differ and that draw no
LINE_REVERT (masked code equal), per the module's own changed_lines/_code."""
import importlib.util, os, subprocess, sys, ast
from pathlib import Path
os.environ["GIT_OPTIONAL_LOCKS"] = "0"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("mr", Path(sys.argv[1]).resolve() / "tools/audit/seat/mutant_run.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
repo, tip = Path(sys.argv[2]), sys.argv[3]
revs = subprocess.run(["git", "-C", str(repo), "log", "--no-merges", "--format=%H", "-n", "1500", tip, "--", "*.py"],
                      capture_output=True, text=True, check=True).stdout.split()
import time
t0, seen, hits, total, commits = time.time(), 0, [], 0, set()
for c in revs:
    if time.time() - t0 > 150:
        break
    seen += 1
    try:
        hunks = list(m._hunks(repo, f"{c}^..{c}"))
    except m.Refusal:
        continue
    for f, added, removed, _s in hunks:
        if not (added and len(added) == len(removed) and m._keep(f, ())):
            continue
        for n, old in zip(added, removed):
            total += 1
            new = subprocess.run(["git", "-C", str(repo), "show", f"{c}:{f}"], capture_output=True, text=True).stdout.split("\n")[n - 1]
            so, sn = m._STR.findall(old), m._STR.findall(new)
            if m._code(old) == m._code(new) and so != sn and not old.lstrip().startswith("#"):
                skip = m.string_lines(subprocess.run(["git", "-C", str(repo), "show", f"{c}:{f}"], capture_output=True, text=True).stdout)
                if n not in skip:
                    hits.append((c[:10], f, n, old.strip()[:70], new.strip()[:70])); commits.add(c)
print(f"commits_scanned={seen} pairs_1to1={total} same_len_string_swaps={len(hits)} in_commits={len(commits)}")
print("production=", sum(h[1].startswith("custom_components/") for h in hits), "tools=", sum(h[1].startswith("tools/") for h in hits))
for h in hits[:12]:
    print(h)
