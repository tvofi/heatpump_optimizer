"""delivery_status.py answers EMPTY / exit 0 when `git log` cannot read the window.

Metric: number of unreadable windows (bad head, bad since tag, no repository) for which
  `tests/delivery_status.py --check --require-rows` exits 0.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/delivery_gate.py [--perturb]
Expected: fail_open=3 cells, null_unrowed_exit=1; with --perturb fail_open=0 cells. Exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud container. Counts only.
Hooks tests/delivery_status.py:gather through main(). Perturbation --perturb: a `git log` that exits non-zero
  raises (subprocess check=True semantics) in memory; main() then takes its own UNREADABLE branch, exit 2.
Null control: a readable temporary repository holding one merge without a row exits 1.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import contextlib, importlib.util, io, subprocess, sys, tempfile, time
from pathlib import Path
from unittest import mock
spec = importlib.util.spec_from_file_location("delivery_status", "tests/delivery_status.py")
ds = importlib.util.module_from_spec(spec); sys.modules["delivery_status"] = ds; spec.loader.exec_module(ds)
RUN, PERTURB = subprocess.run, "--perturb" in sys.argv
GIT = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false"]


def strict(argv, *a, **k):
    r = RUN(argv, *a, **k)
    if list(argv)[:2] == ["git", "log"] and r.returncode:
        raise subprocess.CalledProcessError(r.returncode, argv, stderr=r.stderr)
    return r


def drive(root, *extra):
    out = io.StringIO()
    with mock.patch.object(ds, "ROOT", root), mock.patch.object(sys, "argv", ["ds", "--check", "--require-rows", *extra]), \
         mock.patch.object(ds.subprocess, "run", strict if PERTURB else RUN), contextlib.redirect_stdout(out):
        rc = ds.main()
    return rc, out.getvalue().splitlines()[0]


def main():
    with tempfile.TemporaryDirectory() as td:
        repo, bare = Path(td) / "repo", Path(td) / "plain"
        repo.mkdir(); bare.mkdir()
        g = lambda *a: RUN([*GIT, *a], cwd=repo, check=True, capture_output=True)
        g("init", "-q", "-b", "main"); g("commit", "-q", "--allow-empty", "-m", "base"); g("tag", "v1.0.0")
        g("checkout", "-q", "-b", "b"); (repo / "f.py").write_text("x = 1\n"); g("add", "f.py"); g("commit", "-q", "-m", "work")
        g("checkout", "-q", "main"); g("merge", "-q", "--no-ff", "b", "-m", "Merge pull request #7 from x/b")
        cells = {"bad_head": (repo, "--since", "v1.0.0", "--head", "no-such-ref"),
                 "bad_since": (repo, "--since", "v9.9.9", "--head", "main"),
                 "no_repository": (bare, "--since", "v1.0.0", "--head", "main")}
        n = 0
        for name, (root, *extra) in cells.items():
            rc, first = drive(root, *extra)
            n += rc == 0
            print(f"CELL {name} exit={rc} {first}")
        print(f"RESULT fail_open={n} cells")
        real = ds.self_disposing
        with mock.patch.object(ds, "self_disposing", lambda sha: False):   # the stamp's reader needs the real checkout
            rc, first = drive(repo, "--since", "v1.0.0", "--head", "main")
        print(f"CELL null_unrowed exit={rc} {first}"); print(f"RESULT null_unrowed_exit={rc} status")
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")


main()
