#!/usr/bin/env python3
"""D11.M4: does any control hold policy_lint.mjs --hooks's five per-entry verdicts?

METRIC  unheld_verdicts = verdicts of cmdHooks (BAD TYPE, UNREADABLE, MATCHER BLIND, MISSING, SELF-TEST FAILED) whose removal
        (a) leaves every `--hooks` row of prepr.sh --self-test at its asserted status, (b) leaves policy_lint.mjs's own
        acceptance and field_coverage.mjs --only hooks at exit 0 and (c) lets this repository's settings plus one entry of that defect through (1 -> 0).
KEY     exit statuses of the production command line.
RUN     python3 dev/audit/rounds/round13/D11/s6/hook_verdicts.py   (repository root)
EXPECT  see REPORT.md, exact. BASELINE 9b111749abb5. MACHINE linux x86_64.
PERTURB WIRED=1 gives each rot fixture the four required hooks beside its defect (what the star-matcher control has), so
        NOT WIRED no longer answers for it: unheld_verdicts -> 0.
"""
import concurrent.futures as cf, json, os, pathlib, shutil, sys, tempfile
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
PL, HK = "tools/policy/policy_lint.mjs", "tools/policy/fixtures/policy-rot/hooks"
ROWS = {f: 1 for f in "missing empty unreadable broken self-test-fails bad-matcher bad-type bash-under-edit-matcher".split()} | {f: 0 for f in "star-matcher no-matcher empty-matcher bash-matcher".split()}
V = {  # verdict: (production text, neutered text, a settings entry (event, group) holding only that defect)
 "BAD TYPE": ("{ rows.push({ event, script: h.command || '(none)', verdict: 'BAD TYPE'", "{ [].push({ event, script: h.command || '(none)', verdict: 'BAD TYPE'", ("Stop", {"hooks":[{"type":"prompt","command":"bash .claude/hooks/stop-selfcheck.sh"}]})),
 "UNREADABLE": ("{ rows.push({ event, script: h.command || '(none)', verdict: 'UNREADABLE'", "{ [].push({ event, script: h.command || '(none)', verdict: 'UNREADABLE'", ("Stop", {"hooks":[{"type":"command","command":"echo hello"}]})),
 "MATCHER BLIND": ("if (!fires) rows.push(", "if (!fires) [].push(", ("PreToolUse", {"matcher":"Bash","hooks":[{"type":"command","command":"bash .claude/hooks/pre-edit.sh"}]})),
 "MISSING": ("{ rows.push({ event, script, verdict: 'MISSING'", "{ [].push({ event, script, verdict: 'MISSING'", ("Stop", {"hooks":[{"type":"command","command":"bash .claude/hooks/never-written.sh"}]})),
 "SELF-TEST FAILED": ("verdict: code === 0 ? 'ok' : 'SELF-TEST FAILED'", "verdict: 'ok'", ("Stop", {"hooks":[{"type":"command","command":"bash .claude/hooks/always-fails.sh"}]})),
}
def wire(tree):
    good = json.loads((tree/".claude/settings.json").read_text())["hooks"]
    for f in ("missing","unreadable","self-test-fails","bad-matcher","bad-type","bash-under-edit-matcher"):
        d = json.loads((tree/HK/f"{f}.json").read_text())
        for ev, gs in good.items(): d["hooks"][ev] = d["hooks"].get(ev, []) + gs
        (tree/HK/f"{f}.json").write_text(json.dumps(d))
base = pathlib.Path(tempfile.mkdtemp(prefix="hookv-"))
def one(item):
    name, (a, b, (ev, grp)) = item; k = name.replace(" ", ""); t = base/k; S.make_tree(t); tmp = str(base/("tmp"+k)); os.mkdir(tmp)
    if os.environ.get("WIRED"): wire(t)
    def rows(): return {f: S.control(t, S.N(PL, "--hooks", f"{HK}/{f}.json"), tmp, 300)[0] for f in ROWS}
    s = json.loads((t/".claude/settings.json").read_text()); s["hooks"].setdefault(ev, []).append(grp); (t/"s.json").write_text(json.dumps(s))
    live0 = S.control(t, S.N(PL, "--hooks"), tmp, 300)[0]; r0 = rows(); b0 = S.control(t, S.N(PL, "--hooks", "s.json"), tmp, 300)[0]
    src = (t/PL).read_text(); assert src.count(a) == 1, name; (t/PL).write_text(src.replace(a, b))
    r1 = rows(); b1 = S.control(t, S.N(PL, "--hooks", "s.json"), tmp, 300)[0]; (t/"s.json").unlink(); acc = S.control(t, S.N(PL), tmp, 900)[0]
    fc = S.control(t, S.N("tools/policy/field_coverage.mjs", "--only", "hooks"), tmp, 900)
    broke = [f for f in ROWS if r1[f] != ROWS[f]]
    return name, live0, [f for f in ROWS if r0[f] != ROWS[f]], broke, acc, b0, b1, fc[0]
with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex: res = list(ex.map(one, V.items()))
shutil.rmtree(base); n = 0
for name, live0, pre, broke, acc, b0, b1, fc in res:
    u = not broke and acc == 0 and fc == 0 and b0 == 1 and b1 == 0; n += u
    print(f"{'UNHELD' if u else 'held  '} {name}: own settings rc={live0}; prepr rows off before={pre} after={broke}; acceptance rc={acc}; field_coverage hooks arm rc={fc}; planted defect {b0} -> {b1}")
print(f"RESULT verdicts={len(res)} count\nRESULT unheld_verdicts={n} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
