Fix review: merge d113d9d76154116b4294b310ee94e9c8da4d3025
bus-nonce: d36e6a11b06c50b291cc9866f5e2c8f3
Round: 1

Metadata-only carry, roster, and closure registration PR (#4285, `fix/carry-3529-shi-watchdog`) reviewed at head `d113d9d76154116b4294b310ee94e9c8da4d3025` against merge-base `94b29e25578a916950e934e108498efac0b157bb`.

## Summary

- Scope: 5 metadata/closure files changed (`dev/programme/carries/carry-3529.json`, `dev/programme/rosters/wave-r10-groups.json`, `dev/programme/rosters/wave-r11-groups.json`, `tests/closures.json`, `tools/ci/selftest_closures.json`); zero changes to `custom_components/`, `tests/*.py`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim files.
- Governance roles currency: `git diff 94b29e25578a916950e934e108498efac0b157bb...origin/main -- dev/governance/roles/` is empty.
- Carry accuracy & routing: `dev/programme/carries/carry-3529.json` parses cleanly (`issue: 3529`, 1 carry item with `effect: "narrows"`), faithfully preserves `@Bankaifan`'s `#3529` findings (comment `7656738703`, table in `7656617198`, CSV in `7656108603`, registers `10050`/`10051`, 600 s SHI watchdog, and `#4265` `UNLOAD_GRACE_S = 300.0` at `f5c94d305a971694f941fb62f3e16fc38a76fc2e`), unwires `3529` from absorbed `R11-OUTSIDE-HONEST-STARTS-RUNS` in `wave-r10-groups.json`, syncs `R11-OUTSIDE-HONEST-DHW-RUNS.resume` to `origin/handoff/audit-r11-roster` (`stage: "done"`, `commit: "274078eab0"`, `pr: 3805`) in `wave-r11-groups.json`, and registers `dev/programme/carries/carry-3529.json` in `tests/closures.json` (`tests/entities.py`) and `tools/ci/selftest_closures.json` (`policy-lint-mutants`, `self-tests-outside-seat`).
- Mergeability & CI: `MERGEABLE` (`git merge-tree --write-tree origin/main HEAD` exits 0 at `639e778779a849edda56db4c673d4d6af6a15a60`); all 20 executed CI checks at `d113d9d76154116b4294b310ee94e9c8da4d3025` concluded `SUCCESS` (10 `SKIPPED`, 0 red).

## Evidence

RESULT head=d113d9d76154116b4294b310ee94e9c8da4d3025 merge_base=94b29e25578a916950e934e108498efac0b157bb files=5 prod_diff=0 merge_tree_rc=0
RESULT prepr_scoped rc=0 elapsed=359s structure=PASS ci_predict=PASS pr_body_errors=0 carry_audit_items=0
RESULT brief_lint carry_3529_errors=0 carry_3529_warnings=0 default_total_errors=0 default_files=43 carries=42
RESULT closure_py orphans=0 carry_3529_inert=False carry_3529_citation_source=True d12_cells_rc=0
RESULT entities_local partial_lines=1960 failures=0 timed_out_at_600s=True ci_fast_1_of_4="ALL 3084 ENTITY CHECKS PASSED (run 49191235095 job 151327574713)"
RESULT ci_checks head=d113d9d76154116b4294b310ee94e9c8da4d3025 success=20 skipped=10 failed=0 gate=SUCCESS pr_contract=SUCCESS briefs=SUCCESS closures=SUCCESS closure_scope=SUCCESS
RESULT carry_audit_verdict exit=0 unrouted=0 bad_dest=0

- Mutation proof (step 1): n/a (`git diff --quiet 94b29e25578a916950e934e108498efac0b157bb...d113d9d76154116b4294b310ee94e9c8da4d3025 -- custom_components` exits 0; CI `tests / mutation` `SUCCESS`).
- Null control & classification (step 3): at `94b29e25578a916950e934e108498efac0b157bb`, `carry-3529.json` is neither in `tests/closures.json` nor `INERT` (`closure._is_citation_source` is `True`); at `d113d9d76154116b4294b310ee94e9c8da4d3025`, `closure.orphan_files()` returns `[]`.
- `entities.py` check: local `PYTHONPATH=tests/hastub python3 tests/entities.py` completed 1960 output lines through `-- Release metadata` with 0 failures before hitting the 600 s shell command timeout (full script takes ~981 s on Linux); full completion (`ALL 3084 ENTITY CHECKS PASSED`) is verified in CI `tests / fast (3.14, 1/4)` (run `49191235095`, job `151327574713`).
- `ev/checks.txt` records full command outputs and structural diff verification at `d113d9d76154116b4294b310ee94e9c8da4d3025`.
