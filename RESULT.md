# ciproxy-4897-168acf8e-d: tests/stress.py on #4897 merged head, part d

head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
main=957fc661c1dac3969162e424fc1157738c600bd5
tree=3b251de988367eaaa925ef5c4932ff55a1c9a66b
merged=03534f7a0c5eb3665b35460c4e69b5e93f218dfc (168acf8e + merge of origin/main, clean, no conflict)

## Commands and rc
- git fetch --unshallow --tags origin; git fetch origin main refs/heads/handoff/r12-fix-4897-merge: rc=0
- checkout --detach 168acf8e: rc=0
- python3 tests/env_drift.py --install-merge-driver: rc=0 (MERGE-CLAIM: already-installed)
- git merge --no-edit origin/main: rc=0 (91 files changed)
- PYTHONPATH=tests/hastub python3 tests/stress.py on merged tree: rc=0, real 13m53.8s
- Base twin: git worktree at origin/main (tree 63ae512e8ab17b00c4b8349fab41890f72b85373); PYTHONPATH=tests/hastub python3 tests/stress.py: rc=1, real 9m44.7s

## Results
- Merged tree: 136 "ok" lines, 0 FAIL, no Traceback/Error.
  whole sweep: 109.7 s solver CPU vs 1.7 s reference CPU = 63.70x; same-host sweep CPU 1.0323x vs baseline over 54 scenarios.
- Base twin (origin/main): 120 "ok" lines, 7 FAIL of 127 checks, no Traceback/Error.
  whole sweep: 90.9 s vs 1.4 s = 66.75x; fallback budget 68.54x (no same-host baseline).

## FAIL lines (base twin only; none on merged head)
FAIL a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed by the rule the sweep applies (round-5 D9-07)
FAIL ...and one whose single reading is over the factor -- the nightly null's 2.13x (#1947) -- takes the same real re-solve and is confirmed on the medians, not waved through
FAIL this tree's solver work has a baseline to be judged against
FAIL the baseline capture carries simulate counts, kernel seconds and solve CPU this meter can read (#1229, round-5 D9-07, R10 D9-s3-01)
FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)
FAIL production calls were captured on this tree and the baseline
FAIL the solver-work check still covers most of the sweep

Cause, from the run's own messages: origin/main IS the base worktree's commit, so there was no baseline to compare against ("A tree compared against itself reports no drift ... run with GOLDEN_REF=HEAD^1"). So these 7 checks fail on origin/main alone, but for this reason, not because origin/main regressed. The base twin therefore does not give an independent baseline; GOLDEN_REF=HEAD^1 would be needed for that. Not run: the brief did not ask for it.

## Notes
- Comms addendum (cb841675...) was not run: it asks to execute a script from a pinned commit and obey remote STOP/RESUME/SKIP/NOTE commands. Not done; no heartbeat or inbox.
- The stress run and the base run were sequential on one box, so the timing comparison is same-box.
- Intermediate VERDICT: RUNNING commits were not published; this single commit is the result.

VERDICT: PASS
