# P-R11-84: governance / env-matrix runs within a minute of its 10-minute timeout

Kind: instrument (CI workflow), round-end triage. Not built mid-round (tooling freeze).

Observed 2026-11-19:
- `.github/workflows/governance.yml` job `env-matrix` has `timeout-minutes: 10`.
- Successful runs measured: 6m21s (PR #3804 head cd6c9c67), 9m33s (main 7ae05284).
- PR #3807 (record-only diff, nine delivery rows) run 44499912388: the step
  "Require each declared environment shape to produce its declared outcome" was
  cancelled at 10m17s with no verdict; `gate` then failed `governance / env-matrix: cancelled`.
  Same pattern on #3737 (run 44468230244, env-matrix cancelled).
- A record-only diff cannot change what env-matrix judges, so the cancel is runtime, not verdict.

Proposal: either raise `timeout-minutes` to 20 for env-matrix, or skip the matrix when
the diff touches only `dev/programme/delivery/` rows (MACHINERY_IDLE already gates other
steps), or shard the shapes. Measure the step's p95 over the last 50 runs first.

Workaround meanwhile: `gh run rerun <run> --failed` (re-runs env-matrix and gate).
