Fix review: merge 4967fe1930ff8d98b7546adacf841cf9e53f9e38

Delta only: the merge of 5bb746c105f3d1a7770afbec8c7f47bd3dc07b58 (reviewed: merge, probe/pre-harn-d15-replay-r2-5bb746c1) and c93e03691396e0f000bc952dcc8e27bdf169931a (reviewed: merge, probe/pre-regret-installs-c93e0369-local).

- Re-merged with `git show --remerge-diff`: one hand change, in `tools/replay/dbg_bundle_gen.py`. The returned bundle keeps `"issued_forecasts": issued_fc` and `"lifecycle": log.rows`, each once; the other side's empty `lifecycle` is gone. `tests/closures.json` was joined by the merge driver.
- Own patch against c93e0369, per file: the same patch id as before for the five files both list. `dbg_bundle_gen.py` has the same added and removed lines, only the context moved. `scopes.json` drops out: c93e0369 already moves `tools/release/**` the same way.
- `gate_checks()` at this head: `dbg_bundle_gen` 12 checks, 0 failed; `debug_replay` 17 checks, 0 failed.
- The two features work together for real. `dbg_bundle_gen.py --days 1 --restart 2026-01-15T12:00:00+01:00=9.9.9` writes an `hpo-debug/3` bundle with 48 issued forecasts and 3 lifecycle rows. `d15_restart_gaps.py` reads it as one `RESTART`, `version=9.9.9`. `debug_ingest.py` gives `stages_ok=20/20`, `smoke_verdict=pass`.
- Merges with main at 29be5a78490e575a46c17cc2798f3d868a6f12c8 without conflict. `rules_sync.mjs --check` passes.

Not run at this head: `tests/entities.py`, `tests/class_ratchet.py`, `tests/structure.py`, `tests/closure.py` selftest, mutants, the suites. pending-ci: gate

Note: code-owned: `dev/governance/dimensions/D15.md` changes, so the merge needs tvofi's approving review. Its text is the one reviewed at 5bb746c1.
Carry: dismissed: the code-owner rule on main already requires that review
