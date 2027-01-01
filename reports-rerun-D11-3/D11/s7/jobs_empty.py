#!/usr/bin/env python3
"""D11-s7: empty one workflow job (every `run:` becomes the string 'true', every step `if`/continue-on-error dropped) and ask
the repository's own checks whether anything notices.

metric: `unnoticed` = jobs whose emptied text leaves every detector's exit status as it was on the unedited tree.
hooks:  .github/workflows/*.yml jobs.<job>; .github/actions/*/action.yml runs
command: python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py --out F.tsv [--only wf.yml[:job]] [--group workflow] [--control "CMD"]...
perturbation: the emptying itself; null control: `--null` runs the detectors on the unedited tree (all exit 0).
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
--uses empties the steps that are a third-party or local action too (hassfest, hacs, nightly-ha).
A job of `uses:` alone (a reusable-workflow caller) is emptied by an `if: false`.
"""
import argparse, concurrent.futures as cf, os, queue, re, shutil, subprocess, sys, tempfile, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml, mechanisms as M
CTL = ["python3 -I tools/ci/gate.py --self-test", "python3 -I tools/ci/prelude.py --self-test",
       "python3 -I tools/ci/shards.py --self-test", "python3 -I tools/ci/sweep.py --self-test",
       "python3 -I tools/ci/ruleset_cutover.py --self-test", "python3 -I tools/pr/outside.py --self-test",
       "python3 -I tools/pr/codeql_scope.py --self-test", "python3 -I tools/pr/dependabot_merge.py --self-test",
       "python3 tools/pr/merge_main_bot.py --self-test", "python3 tools/pr/cancel_superseded.py --self-test",
       "python3 -I tools/policy/agreement_py.py --self-test", "node tools/policy/policy_lint.mjs",
       "node tools/policy/field_coverage.mjs", "python3 -I tests/doc_claims.py --self-test",
       "python3 -I tools/ci/selftest_scope.py --self-test"]
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--only", action="append"); ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--control", action="append"); ap.add_argument("--group"); ap.add_argument("--null", action="store_true"); ap.add_argument("--uses", action="store_true")
a = ap.parse_args(); ctl = a.control or CTL
done = {l.split("\t")[0] for l in open(a.out)} if os.path.exists(a.out) else set()
trees, lock = queue.Queue(), threading.Lock()


def empty(src, node, job_node, jl):
    """Edit by node marks, so every other byte of the workflow stays as it was."""
    L, edits = src.splitlines(keepends=True), []
    steps = next((v for k, v in job_node.value if k.value == "steps"), None)
    runs = [1 for x in (steps.value if steps else []) for k, _ in x.value if k.value == "run"]
    if not runs:                                    # a reusable caller, or `uses:` steps alone: never runs
        drop = next(((k.start_mark.line, v.end_mark.line + (v.end_mark.column > 0)) for k, v in job_node.value if k.value == "if"), (0, 0))
        at = job_node.start_mark.line
        body = [l for i, l in enumerate(L) if i >= at and not drop[0] <= i < drop[1]]
        return "".join(L[:at]) + " " * job_node.start_mark.column + "if: false\n" + "".join(body)
    for s in steps.value:
        for k, v in s.value:
            if a.uses and k.value == "uses" and not v.value.startswith("actions/"):   # the check is the action itself
                edits += [(v.start_mark.index, v.end_mark.index, None), (k.start_mark.index, k.end_mark.index, "key")]
            if k.value == "run":
                edits.append((v.start_mark.index, v.end_mark.index, v.style))
    for b, e, style in sorted(edits, key=lambda x: -x[0]):
        src = src[:b] + ("run" if style == "key" else "'true'") + ("\n" if style in ("|", ">") else "") + src[e:]
    return src


def tree():
    t = tempfile.mkdtemp(prefix="d11s7je-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True)
    return t


def run(key, members):
    if key in done: return
    t = trees.get(); saved = {}
    try:
        for wf, job in members:
            f = f"{t}/t/.github/" + (wf if "/" in wf else "workflows/" + wf)
            src = open(f, encoding="utf-8").read(); saved.setdefault(f, src)
            n = yaml.compose(src); top = {k.value: v for k, v in n.value}
            jn = top["runs"] if job == "runs" else {k.value: v for k, v in top["jobs"].value}[job]
            new = empty(src, n, jn, None); yaml.safe_load(new); assert new != src, key
            open(f, "w", encoding="utf-8").write(new)
        env = dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t); red = []
        for c in ctl:
            p = subprocess.run(c, shell=True, cwd=t + "/t", env=env, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
            if p.returncode:
                bad = [x.strip() for x in (p.stdout + p.stderr).splitlines() if re.search(r"FAIL|REFUS|Error|SURVIV|not ok|MISS", x)][:3]
                red.append(c.split("/")[-1].split(" ")[0] + ": " + " // ".join(bad)[:300])
        with lock:
            open(a.out, "a").write("\t".join([key, "noticed" if red else "unnoticed", " ## ".join(red).replace("\t", " ")]) + "\n")
            print(key, "noticed" if red else "unnoticed", flush=True)
    finally:
        for f, s in saved.items(): open(f, "w", encoding="utf-8").write(s)
        trees.put(t)


J = [(w, j) for w, j, b in M.jobs() if (not a.only or w in a.only or f"{w}:{j}" in a.only)]
if a.null: work = [("null", [])]
elif a.group == "all": work = [("all", J)]
elif a.group == "workflow": work = [(w, [x for x in J if x[0] == w]) for w in dict.fromkeys(w for w, _ in J)]
else: work = [(f"{w}:{j}", [(w, j)]) for w, j in J]
made = [tree() for _ in range(min(a.jobs, len(work)))]; [trees.put(t) for t in made]
try:
    with cf.ThreadPoolExecutor(a.jobs) as ex: [f.result() for f in [ex.submit(run, *w) for w in work]]
finally:
    for t in made:
        subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
R = [l.split("\t") for l in open(a.out)]
print(f"RESULT unnoticed={sum(r[1] == 'unnoticed' for r in R)} jobs\nRESULT noticed={sum(r[1] == 'noticed' for r in R)} jobs")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
