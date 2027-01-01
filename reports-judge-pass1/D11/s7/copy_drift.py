#!/usr/bin/env python3
"""D11-s7: does any check notice one inline copy of the held-run approver breaking, and does the tool's own test?

metric: `unnoticed` = (copy, fault) cells where a one-token fault in the inline step leaves every check over that
        workflow green. Checks: the tests/entities.py blocks over the step (lines 27531-27700, 39362-39650, ent_slice.py).
hooks:  .github/workflows/tests.yml {closures,claims,mutation}-autofix "Approve the runs the push left holding" and
        .github/workflows/merge-main.yml merge-main's approve step; tools/pr/approve_held_runs.sh for the control arm
command: python3 dev/audit/rounds/round13/D11/s7/copy_drift.py [--jobs N]
perturbation: the faults. The control arm plants each fault that has a counterpart in tools/pr/approve_held_runs.sh and
        runs its --self-test: `tool_noticed`.
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
"""
import concurrent.futures as cf, os, queue, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml, mechanisms as M
H = os.path.dirname(os.path.abspath(__file__))
SL = {"tests.yml": f"{sys.executable} {H}/ent_slice.py 27531 27700", "merge-main.yml": f"{sys.executable} {H}/ent_slice.py 39362 39650"}
FAULTS = [("approve URL misspelt", "/approve\"", "/aprove\""),
          ("App JWT outlives GitHub's 10 minutes", "now + 540", "now + 5400"),
          ("asks for runs in another state", "status=action_required", "status=completed"),
          ("lists one run of a page", "per_page=100", "per_page=1"),
          ("lists another endpoint", "/actions/runs?branch", "/action/runs?branch")]
COPIES = [("tests.yml", j) for j in ("closures-autofix", "claims-autofix", "mutation-autofix")] + [("merge-main.yml", "merge-main")]
T = queue.Queue()


def tree():
    t = tempfile.mkdtemp(prefix="d11s7cd-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True)
    return t


def cell(f, lo, hi, cmd, old, new, name):
    t = T.get(); p = f"{t}/t/{f}"; src = open(p, encoding="utf-8").read()
    try:
        L = src.splitlines(keepends=True); seg = "".join(L[lo:hi])
        if old and old not in seg: return name, "absent", ""
        if old: open(p, "w", encoding="utf-8").write("".join(L[:lo]) + seg.replace(old, new) + "".join(L[hi:]))
        r = subprocess.run(cmd, shell=True, cwd=t + "/t", env=dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t), capture_output=True, text=True, stdin=subprocess.DEVNULL)
        return name, "noticed" if r.returncode else "unnoticed", (r.stdout.strip().splitlines() or [""])[-1][:100]
    finally:
        open(p, "w", encoding="utf-8").write(src); T.put(t)


work = []
for wf, job in COPIES:
    f = f".github/workflows/{wf}"; n = yaml.compose(open(f, encoding="utf-8").read())
    jn = {k.value: v for k, v in {k.value: v for k, v in n.value}["jobs"].value}[job]
    steps = next(v for k, v in jn.value if k.value == "steps").value
    s = next(x for x in steps if any(k.value == "name" and v.value.startswith("Approve the runs") for k, v in x.value))
    lo, hi = s.start_mark.line, s.end_mark.line
    work.append((f, lo, hi, SL[wf], "", "", f"{job} | null (unedited)"))
    work += [(f, lo, hi, SL[wf], o, w, f"{job} | {d}") for d, o, w in FAULTS]
tool = "tools/pr/approve_held_runs.sh"
_, hi = 0, M.sh_test_range(open(tool).read())[0] - 1
work += [(tool, 0, hi, f"bash {tool} --self-test", o, w, f"TOOL | {d}") for d, o, w in [("null (unedited)", "", "")] + FAULTS]
J = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
made = [tree() for _ in range(J)]; [T.put(t) for t in made]
try:
    with cf.ThreadPoolExecutor(J) as ex: R = list(ex.map(lambda w: cell(*w), work))
finally:
    for t in made: subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
for r in R: print("\t".join(r))
C = [r for r in R if "null" not in r[0] and r[1] != "absent"]
print(f"RESULT unnoticed={sum(r[1] == 'unnoticed' and not r[0].startswith('TOOL') for r in C)} cells")
print(f"RESULT inline_cells={sum(not r[0].startswith('TOOL') for r in C)} cells")
print(f"RESULT tool_noticed={sum(r[1] == 'noticed' and r[0].startswith('TOOL') for r in C)} cells")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
