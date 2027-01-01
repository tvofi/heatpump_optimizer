#!/usr/bin/env python3
"""D11.M4: does each defect line of the citations rot fixture still draw the refusal it was written for?

METRIC  dead_rot_lines = defect lines of policy-rot/citations.md for which policy_lint.mjs reports no error.
KEY     the linter's own error lines, by `citations.md:<line>` or the line's backticked span.
RUN     python3 dev/audit/rounds/round13/D11/s6/rot_lines.py      (repository root)
EXPECT  dead_rot_lines=1 (line 7's coordinator_loc), exact. BASELINE 9b111749abb5. MACHINE linux x86_64.
PERTURB METRIC=coordinator_attrs puts a metric structure_budgets.json still holds on that line: dead_rot_lines -> 0.
        `control_rc_neutered` is the acceptance run with policy_lint.mjs:1490 (this refusal) neutered; `tally` its printed count.
"""
import json, os, pathlib, re, shutil, sys, tempfile
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
PL, F = "tools/policy/policy_lint.mjs", "tools/policy/fixtures/policy-rot/citations.md"
base = pathlib.Path(tempfile.mkdtemp(prefix="rot-")); t = base/"t"; S.make_tree(t); tmp = str(base/"tmp"); os.mkdir(tmp)
if os.environ.get("METRIC"): (t/F).write_text((t/F).read_text().replace("coordinator_loc", os.environ["METRIC"]))
text = (t/F).read_text().splitlines()
want = [i for i, l in enumerate(text, 1) if ": " in l and i > 4]
rc, _, out = S.control(t, S.N(PL, F), tmp, 200)
errs = [l for l in out.splitlines() if "ERROR" in l]
# the quoted-line refusal names no line number, so a line is live when an error carries its number or its quoted span
got = {i for i in want if any(f"citations.md:{i}:" in e or any(q in e for q in re.findall(r"`([^`]+)`", text[i-1])) for e in errs)}
budgets = json.loads((t/"tests/structure_budgets.json").read_text())
dead = [i for i in want if i not in got]
for i in want: print(f"  {'DEAD ' if i in dead else 'live '} line {i}: {text[i-1][:110]}")
print("  metric named:", [(m, m in budgets) for m in re.findall(r"([a-z_]+) \d+ <=", "\n".join(text))])
s = next(x for x in S.sites(PL) if x["line"] == 1490); src = (t/PL).read_text()
(t/PL).write_text(src[:s["start"]] + s["repl"] + src[s["end"]:]); rn, _, on = S.control(t, S.N(PL), tmp, 900)
(t/PL).write_text(src); r0, _, o0 = S.control(t, S.N(PL), tmp, 900)
tal = lambda o: (re.findall(r'FIXTURE ok: (\d+) error', o) or ['none'])[0]
shutil.rmtree(base)
print(f"RESULT defect_lines={len(want)} count\nRESULT dead_rot_lines={len(dead)} count\nRESULT control_rc_neutered={rn} count\nRESULT control_rc_unmutated={r0} count\nRESULT tally_neutered={tal(on)} count\nRESULT tally_unmutated={tal(o0)} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
