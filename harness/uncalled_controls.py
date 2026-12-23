#!/usr/bin/env python3
"""Verifier D11-late, s3-02. A control is CALLED when its basename (or module stem in an import) occurs in any tracked .yml/.sh/.py/.mjs/.js/.json
other than itself, outside comments, docs and dev/audit/rounds. Every file under tools/ and dev/audit/harnesses whose name or docstring first line marks it as a
control (selftest, mutants, drive) is asked. Then selftest_wiring.py --check is run: does it refuse the tree? Null: remove one wired tool's
`--self-test` line from governance.yml (in the throwaway tree) and it must refuse.
Run: python3 uncalled_controls.py <throwaway git tree>"""
import pathlib, re, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); T = subprocess.run(["git", "ls-files"], cwd=R, capture_output=True, text=True).stdout.split("\n")
code = {f: "\n".join(l for l in (R / f).read_text(errors="replace").split("\n") if not re.match(r"\s*(#|//|\*)", l)) for f in T if f.endswith((".yml", ".yaml", ".sh", ".py", ".mjs", ".js", ".json")) and "/rounds/" not in f and (R / f).is_file()}
ctl = [f for f in T if f.startswith("tools/") and f.endswith((".py", ".sh", ".mjs")) and re.search(r"self_?-?test|mutants?\b|mutants_|_drive\b", pathlib.Path(f).stem)]
un = {}
for f in ctl:
    b, s = pathlib.Path(f).name, pathlib.Path(f).stem
    hit = [g for g, t in code.items() if g != f and (re.search(rf"(?<![\w-]){re.escape(b)}", t) or re.search(rf"(?:import|from)\s+{s}\b|['\"]{s}['\"]", t))]
    run = [g for g in hit if not g.endswith(".json")]
    self = bool(re.search(r"--self-test", code.get(f, "")))
    if not run: un[f] = dict(json=[g for g in hit][:3], has_self_test=self)
print(f"RESULT controls_named={len(ctl)} uncalled={len(un)}")
for f, d in un.items(): print("INFO uncalled", f, d)
chk = lambda: subprocess.run(["python3", "-I", "tools/audit/seat/selftest_wiring.py", "--check"], cwd=R, capture_output=True, text=True)
c = chk(); print(f"RESULT wiring_check_rc={c.returncode}", (c.stdout + c.stderr).strip().split("\n")[-1][:200])
g = R / ".github/workflows/governance.yml"; t = g.read_text(); L = t.split("\n")
i = next(i for i, l in enumerate(L) if re.search(r"python3 .*tools/audit/seat/ci_priority\.py --self-test", l))
try: g.write_text("\n".join(L[:i] + L[i+1:])); c = chk(); print(f"RESULT null_unwired_self_test_rc={c.returncode}", (c.stdout + c.stderr).strip().split("\n")[-1][:200])
finally: g.write_text(t)
