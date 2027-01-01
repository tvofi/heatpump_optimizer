#!/usr/bin/env python3
"""D11-s5 M4: what a merge-path caller reads from review_carry.py when a refusal of it is neutered.

Metric: undecidable arms (of 2) where review_carry.py exits 0 ("CARRY" to merge_train, cloud_relay, agy_cloud_admin_merge)
        on a head its unedited self answers non-zero, while its own --self-test still exits 0.
Hooks: tools/audit/seat/review_carry.py:run / main, as a subprocess, the way its callers run it.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/carry_exit.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux container. Expected 2, tolerance 0.
The fresh_review arm is printed beside it, not counted: tests/entities.py pins that exit (entities_slice.py).
Null control: the unedited copy over the same arms (RESULT carry_exit_zero_unedited=0), and an
unchanged head that must carry (RESULT carry_unmoved_head_rc=0).
Perturbation: add to review_carry's self_test one assertion on run()'s and main()'s status -> to zero.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
import shutil, subprocess, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp()); SRC = Path("tools/audit/seat/review_carry.py").resolve()
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(*a):
    return subprocess.run(["git", "-C", str(R), *a], check=True, capture_output=True, text=True, env=ENV).stdout.strip()


R = T / "r"  # a private clone: the callers run the tool inside a checkout that carries it
subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), str(R)], check=True)
git("checkout", "-q", "--detach", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"); base = git("rev-parse", "HEAD")
mod = R / "custom_components/heatpump_optimizer/early_cutoff.py"
for label in ("reviewed", "never reviewed"):
    mod.write_text(mod.read_text() + f"\n# {label}\nX_{label.replace(' ', '_')} = 1\n"); git("commit", "-qam", label)
new, reviewed = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^")
EDITS = {"fresh_review_exit": ("    return 0 if verdict == CARRY else 1\n", "    return 0\n"),
         "undecidable_exit": ('sys.stderr.write("review_carry: CANNOT DECIDE: %s\\n" % exc)\n        return 2',
                              'sys.stderr.write("review_carry: CANNOT DECIDE: %s\\n" % exc)\n        return 0')}
ARMS = [("fresh_review_exit", [reviewed, new, "--main", base]),
        ("undecidable_exit", [reviewed, "f" * 40, "--main", base]),
        ("undecidable_exit", [reviewed, new, "--main", "no/such-ref"])]


def seat(edit):
    f = R / "tools/audit/seat/review_carry.py"; s = SRC.read_text()
    if edit:
        assert s.count(edit[0]) == 1, "the plant did not apply"
        s = s.replace(*edit)
    f.write_text(s)
    return f


def rc(f, *a):
    return subprocess.run([sys.executable, "-I", str(f), *a, "--verdict-only"], cwd=R, capture_output=True, text=True, env=ENV).returncode


null = bad = 0
clean = seat(None)
print(f"RESULT carry_unmoved_head_rc={rc(clean, reviewed, reviewed, '--main', base)} exit")
for name, args in ARMS:
    a = rc(seat(None), *args); f = seat(EDITS[name]); b = rc(f, *args)
    st = subprocess.run([sys.executable, "-I", str(f), "--self-test"], cwd=R, capture_output=True, text=True, env=ENV)
    null += a == 0; bad += name == 'undecidable_exit' and a != 0 and b == 0 and st.returncode == 0
    print(f"RESULT carry_{name}_rc={b} exit  # unedited rc={a}; edited self-test rc={st.returncode}: {(st.stdout.strip().splitlines() or [st.stderr[-90:]])[-1]}")
print(f"RESULT carry_exit_zero_unedited={null} of 3")
print(f"RESULT carry_undecidable_read_as_carry={bad} of 2")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
shutil.rmtree(T)
