# P-R11-DERIVE-CLOSURES-OUTDIR
**Defect.** tests/derive_closures.sh deletes its temp output dir on exit, including the run output its own failure message tells the seat to read (#3902 fixer, 2026-11-26).
**Workaround.** pass --out-dir.
**Proposal.** keep the output dir on a non-zero exit (or default --out-dir under the seat scratch); self-test: a failing script's .out survives.
