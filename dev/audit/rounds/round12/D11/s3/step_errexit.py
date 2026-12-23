#!/usr/bin/env python3
"""Does any control go red when the wrapper of every instrument self-test step stops at no failing command?

metric: controls (4 CI-run commands over tools/ci/selftest_step.sh) that exit 0 with `-e` dropped from its untraced branch
count key: the control command, on its exit code; the edit is keyed on the wrapper line `exec bash --noprofile --norc -eo pipefail "$1"`
run:    python3 dev/audit/rounds/round12/D11/s3/step_errexit.py --clone <throwaway clone> [--with-arm]
expect: 4 of 4 blind, 105 multi-command steps; with --with-arm (an errexit check added to selftest_scope.py's self-test) 2 of 4, exact
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
"""
import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); from footer import footer
import argparse, os, re, shutil, subprocess, tempfile
from pathlib import Path
import concurrent.futures as cf
HERE = Path(__file__).resolve().parent; W = "tools/ci/selftest_step.sh"; S = "tools/ci/selftest_scope.py"
a = argparse.ArgumentParser(); a.add_argument("--clone", required=True); a.add_argument("--with-arm", action="store_true"); a = a.parse_args(); C = Path(a.clone)
OLD = '  exec bash --noprofile --norc -eo pipefail "$1"'; src = (C / W).read_text(); assert src.count(OLD) == 1
scope = (C / S).read_text(); anchor = "    wf = (\n"; at = scope.index(anchor, scope.index("def self_test("))
ARM = '''    with tempfile.TemporaryDirectory() as _d:
        _p = Path(_d, "s.sh"); _p.write_text("false\\ntrue\\n")
        _e = {k: v for k, v in os.environ.items() if k != "SELFTEST_TRACE"}
        ck("the untraced wrapper stops at a step's first failing command", subprocess.run(["bash", str(wrapper), str(_p)], env=_e).returncode != 0)

'''
CTL = {"selftest_scope.py": f"python3 {S} --self-test", "selftest_scope_mutants.sh": "sh tools/ci/selftest_scope_mutants.sh --self-test",
       "selftest_wiring.py": "python3 -I tools/audit/seat/selftest_wiring.py --self-test && python3 -I tools/audit/seat/selftest_wiring.py --check", "shards.py": "python3 tools/ci/shards.py --self-test"}
def tree(edit):
    d = Path(tempfile.mkdtemp(prefix="se-")); (d / "tools/ci").mkdir(parents=True); shutil.copy(C / W, d / W); shutil.copy(C / S, d / S)
    if edit: (d / W).write_text(src.replace(OLD, OLD.replace("-eo", "-o")))
    if a.with_arm: (d / S).write_text(scope[:at] + ARM + scope[at:])
    return d
def box(d, cmd): return subprocess.run(["bash", str(HERE / "box.sh"), str(d), "900", "bash", "-c", cmd], capture_output=True, text=True, errors="replace", env={**os.environ, "CLONE": str(C)}).returncode
t = {False: tree(False), True: tree(True)}
with cf.ThreadPoolExecutor(3) as ex: rc = {(n, e): ex.submit(box, t[e], c) for n, c in CTL.items() for e in (False, True)}; rc = {k: f.result() for k, f in rc.items()}
for n in CTL: print(f"  {n}: unmodified rc={rc[n, False]}, -e dropped rc={rc[n, True]}")
blind = sum(rc[n, False] == 0 and rc[n, True] == 0 for n in CTL)
demo = "printf 'false\\ntrue\\n' > /tmp/s.sh; bash " + W + " /tmp/s.sh"
print(f"RESULT failing_first_command_rc_unmodified={box(t[False], demo)} rc\nRESULT failing_first_command_rc_edited={box(t[True], demo)} rc")
g = (C / ".github/workflows/governance.yml").read_text(); g = g[g.index("\n  instrument-self-tests:"):]; m = re.search(r"\n  [\w-]+:\n", g[30:]); g = g[:m.start() + 30]
multi = 0
for b in re.finditer(r"\n        run: \|[-+]?\n((?:          .*\n|\s*\n)+)", g): multi += sum(bool(l.strip()) and not l.strip().startswith("#") for l in b.group(1).split("\n")) > 1
print(f"RESULT controls_blind={blind} count\nRESULT controls_driven={len(CTL)} count\nRESULT multi_command_steps={multi} count"); footer()
for d in t.values(): shutil.rmtree(d)
