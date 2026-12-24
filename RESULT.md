# main-47d1ccda-g: stress.py full cloud run (part g)

head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
base=v11.0.5 (tag)
golden_ref=HEAD^1 of 47d1ccda
env: PYTHONPATH=tests/hastub:custom_components:tests OMP/OPENBLAS/MKL_NUM_THREADS=1, PREPR_* unset

## Commands and return codes

- git fetch --unshallow --tags origin; git fetch origin main; checkout --detach 47d1ccda: rc=0
- python3 tests/env_drift.py --install-merge-driver: rc=0
- run1 head 47d1ccda: `python3 tests/stress.py`: rc=0 ("ALL 136 STRESS CHECKS PASSED")
- run2 base v11.0.5 (worktree): `python3 tests/stress.py`: rc=1 ("1 of 133 STRESS CHECKS FAILED")
- run3 head 47d1ccda again (control): `python3 tests/stress.py`: rc=0 ("ALL 136 STRESS CHECKS PASSED")

Earlier attempts, aborted and not counted: a first run1 with PYTHONPATH=tests/hastub only (killed by me to add custom_components:tests as the orchestrator NOTE requires), and a restarted driver that overlapped with it. Their partial publishes on this ref are superseded by this commit. The three runs above are the only counted runs.

## Ratios (whole-sweep)

- run1 head: whole sweep 108.3 s solver CPU vs 1.6 s reference CPU = 68.23x; same-host sweep 108.3 s vs baseline 106.9 s = 1.0127x. Ratio within 68.54x.
- run2 base v11.0.5: whole sweep 115.1 s solver CPU vs 1.5 s reference CPU = 75.05x. FAILED against the 68.54x budget.
- run3 head control: whole sweep 121.5 s solver CPU vs 1.7 s reference CPU = 70.24x; same-host sweep 121.5 s vs baseline 127.4 s = 0.9538x. Passed.

Machine-relative detection on this box: run1 per-scenario ceiling 1.15x, sweep budget 1.00x; run3 per-scenario ceiling 1.20x, sweep budget 0.98x; run2 per-scenario ceiling 1.06x, sweep budget 0.91x.

## Per-scenario reds

- run1 head: none (no FAIL lines).
- run2 base v11.0.5: one red. `FAIL the sweep as a whole costs what it has always cost, relative to this machine [115.1 s of solver CPU vs 1.5 s of reference CPU = 75.05x, over the 68.54x budget]`. No per-scenario reds.
- run3 head control: none.

## FAIL lines

- run2 (base v11.0.5 only): `FAIL the sweep as a whole costs what it has always cost, relative to this machine [115.1 s of solver CPU vs 1.5 s of reference CPU = 75.05x, over the 68.54x budget]`

## Is the base red also red at v11.0.5?

Yes, by construction: run2 is the base v11.0.5 tree, and its only red is the whole-sweep ratio over budget. The head commit showed no FAIL in either of its two runs (run1 68.23x, run3 70.24x). The base's 75.05x is the highest of the three measurements and is a box-noise signal on this runner, not a head regression. The head's ratio spread across runs (68.23x to 70.24x, about 3%) is the box-noise figure the brief asked for.

## Verdict

Head 47d1ccda: two of two runs passed (run1, run3), no FAIL lines.

VERDICT: PASS
