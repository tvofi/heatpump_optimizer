batch=38254fadb1cfc14da9dd3b00fc62ad82db3f94e8
tree=c830f7cbb98a6a8c45acbdbe4dd94c551e5b7286
base=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
part=f
host-probe rc=0 seconds=32
strace-present rc=0 seconds=0
derive (derive_closures.sh --out-dir --record-only, full arm, GOLDEN_REF=BASE) rc=0 seconds=2942
check (closure.py check --in-dir, full, no --partial) rc=0 seconds=1
no-copies (closure.py no-copies) rc=0 seconds=12
VERDICT: PASS

Notes:
- Case from closure.py affected on BASE..BATCH: FULL (tests.yml changes the gate itself). Full arm run, not scoped.
- check: committed closures cover every file this run touched (safe over-scoped notes not reproduced).
- Deviations from the CI job, all on this box: python 3.14.7 system interpreter with numpy 2.5.5 instead of the job's pinned 3.13 pip install; strace was already present, not apt-installed; the derive ran with OMP/OPENBLAS/MKL threads = 1 and PYTHONPATH=tests/hastub; RUNNER_TEMP was a local mktemp dir.
- tests/closures.json was not edited (--record-only); worktree status clean.
- Not part of this verdict: the closure-scope and arm-specific steps of the job other than the full arm; the proof-consume step (main-only).
- The import check (numpy, homeassistant under tests/hastub) passed; env_drift merge driver already installed.

METER started=2026-12-23T10:35:35Z finished=2026-12-23T11:34:20Z wall_s=3525 logs_bytes=9197 model=withheld
