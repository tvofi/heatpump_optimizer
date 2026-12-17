"""R11-HOTFIX-REPLAY-CYCLE-COST: the replay loop-thread share, counted deterministically.

``loop_cpu_ratio``'s numerator is the loop thread's CPU over a cycle's timed
span -- ``coord._async_update_data()`` and the entity ``sweep`` -- less every
executor job. Timed, it carries the runner's noise (an A/A interleave of one
tree read 0.94 on one box); counted, it does not. This harness counts the
Python calls cProfile sees inside that span, paused across each FakeHass
executor job (they run inline on the loop thread), so two trees compare on
one number that reruns identically.

    count <tree> [fixture]           print SPANCALLS for one checkout
    steps <repo> <pre> <post> <min>  every first-parent merge in pre..post
                                     moving SPANCALLS by >= min calls

``steps`` samples every 32nd merge, then halves each sampled segment whose
ends differ by >= min until its ends are adjacent; a creep made of steps
under ``min`` is left as residue, the share the STEP lines do not sum to.
Trees are ``git archive`` copies under $HARNESS_TREES (default a temp dir).

With the fast path applied (the figures ``tests/replay.py``'s
``LOOP_CREEP_STEPS`` carries): archive each merge and its first parent,
apply ``git diff 7c4763c024 <head> -- custom_components/heatpump_optimizer/entity.py``
to each with ``patch -p1``, and ``count`` each tree; the timed totals
(``LOOP_CREEP_TOTAL``) are ``tools/audit/seat/replay_draws.py interleave``
between 6715d97332 and 7c4763c024 so patched.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

COUNT = r'''
import cProfile, pstats, sys, os, io, types, asyncio
sys.path[:0] = [os.path.abspath("tests/hastub"), os.path.abspath("tests")]
import harness, replay
prof = cProfile.Profile(); on = [False]
def pause(fn):
    def w(*a, **k):
        was = on[0]
        if was: prof.disable(); on[0] = False
        try: return fn(*a, **k)
        finally:
            if was: prof.enable(); on[0] = True
    return w
def span(fn):
    def w(*a, **k):
        if on[0]: return fn(*a, **k)
        prof.enable(); on[0] = True
        try: return fn(*a, **k)
        finally: prof.disable(); on[0] = False
    return w
real = harness.FakeHass.async_add_executor_job
async def ex(self, func, *args):
    return await real(self, pause(func), *args)
harness.FakeHass.async_add_executor_job = ex
shim = types.ModuleType("asyncio"); shim.__dict__.update(asyncio.__dict__)
def run(coro, *a, **k):
    if getattr(coro, "__name__", "") == "_async_update_data":
        return span(asyncio.run)(coro, *a, **k)
    return asyncio.run(coro, *a, **k)
shim.run = run
replay.asyncio = shim
replay.sweep = span(replay.sweep)
so = sys.stdout; sys.stdout = io.StringIO()
try: replay.main(["--one", "tests/replay/" + sys.argv[1]])
except SystemExit: pass
finally: sys.stdout = so
print("SPANCALLS", pstats.Stats(prof).total_calls)
'''


def count(tree: str, fixture: str = "synthetic-dhw-only.json") -> int | None:
    run = subprocess.run([sys.executable, "-c", COUNT, fixture], cwd=tree,
                         capture_output=True, text=True)
    return next((int(ln.split()[1]) for ln in run.stdout.splitlines()
                 if ln.startswith("SPANCALLS")), None)


def steps(repo: str, pre: str, post: str, least: int) -> None:
    def git(*a: str) -> str:
        return subprocess.run(["git", "-C", repo, *a], capture_output=True,
                              text=True, check=True).stdout
    trees = os.environ.get("HARNESS_TREES") or tempfile.mkdtemp()
    cs = [git("rev-parse", pre).strip()] + git(
        "rev-list", "--first-parent", "--reverse", f"{pre}..{post}").split()
    got: dict[int, int | None] = {}

    def at(i: int) -> int | None:
        if i not in got:
            d = os.path.join(trees, "t_" + cs[i][:10])
            if not os.path.isdir(d):
                os.makedirs(d)
                subprocess.run(f"git -C {repo} archive {cs[i]} | tar -x -C {d}",
                               shell=True, check=True)
            got[i] = count(d)
        return got[i]

    found = []
    with ThreadPoolExecutor(4) as ex:
        grid = sorted(set(range(0, len(cs), 32)) | {len(cs) - 1})
        list(ex.map(at, grid))
        segs = list(zip(grid, grid[1:]))
        while segs:
            halve = []
            for a, b in segs:
                va, vb = got[a], got[b]
                if va is None or vb is None or abs(vb - va) < least:
                    continue
                if b - a == 1:
                    found.append((a, b))
                else:
                    halve.append((a, (a + b) // 2, b))
            list(ex.map(at, [m for _, m, _ in halve]))
            segs = [s for a, m, b in halve for s in ((a, m), (m, b))]
    for a, b in sorted(found):
        print("STEP", cs[b][:10], got[b] - got[a], f"{got[b] / got[a]:.4f}",
              git("log", "-1", "--format=%cs %s", cs[b]).strip())
    print("TOTAL", got[0], got[len(cs) - 1])


if __name__ == "__main__":
    if sys.argv[1:2] == ["count"]:
        print("SPANCALLS", count(*sys.argv[2:4]))
    elif sys.argv[1:2] == ["steps"]:
        steps(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        sys.exit(__doc__)
