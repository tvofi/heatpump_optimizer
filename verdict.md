Fix review: merge 4ad4fc36896b76e3accbc12ebfcda80a363a727d

Round 2 (pre-pull-request delta adversarial review) of R12-OWNER-SETUP-TESTS Part 1 at head 4ad4fc36896b76e3accbc12ebfcda80a363a727d (body 4dc9e6b4d8c64eef74a33b9a879fa0e43721c701) over prior blocked head 1db04a2340101747752d3600b8be5f239c4ef12e (verdict 2716079660c0e06e8383e9b07562408ce0e04c26).

Scope and guarded files:
- Delta 1db04a234010..4ad4fc36896b touches 3 files (.github/workflows/tests.yml, tests/closure.py, tests/setup_outcomes.py).
- Zero files under custom_components/ are modified; VERSION, manifest.json, RELEASE_NOTES.md, *_budgets.json, and golden fixtures are untouched over origin/main.
- Merge tree against origin/main is clean (00b5be1ffe5f2b569ee3d6e74f76ad7a759afb0e).

All 5 prior blocked defects are resolved:
1. --select execution: main(["--select", ...]) executes run_house on every selected or fallback index and exits non-zero on out-of-range indices or _house_failure_reasons failures; tests.yml filters non-expired setup-outcomes-reach artifacts.
2. ReachRecorder reactivation: __enter__ and __exit__ both call sys.monitoring.restart_events(), preserving PY_START across consecutive houses (r1=37, r2=37).
3. TrackedRaw.items() and TrackedRaw.values(): delegated to self._data.items() and self._data.values(), preventing Mapping view iteration from triggering __getitem__ (after_raw_copies=[], after_raw_read=["used_c"]).
4. _top_level_symbol_map and selector inputs: return annotation fixed to tuple[dict[str, str], bool, str]; class headers, decorators, and class-level constants/statements hash into module_nodes with prefix; diff_changed_symbols watches tests/harness.py, tests/profiles.py, and tests/hastub/, matching tests/closure.py setup_outcomes_reach.
5. --nightly outcome enforcement and tr_fm: --nightly and --select enforce _house_failure_reasons (refused, finite, over_max, over_cap, form_errors, settle_src, cold_rerun, and twin confound_keys/settle_src/twin_res); twin["settle_src"] is recorded from house_plant.settled_states; tr_fm restores the prior tracking["on"] flag.

Verification at 4ad4fc36896b76e3accbc12ebfcda80a363a727d:
- PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red -> SELF-TEST passed (39 arms) (exit 0; pre-D2 combi #4942 row 6 over_cap=1.0 expected red)
- python3 tests/closure.py selftest -> ALL 137 closure shrink pins PASSED (exit 0)
- python3 tests/structure.py -> STRUCTURE RATCHET PASSED (exit 0)
- node tools/policy/policy_lint.mjs -> TOTAL: 0 error(s) across 58 policy file(s) (exit 0)
- python3 -I tools/audit/seat/ref_privacy.py --check -> 0 refused (exit 0)
- python3 -I tools/audit/seat/tmp_paths.py --check -> tmp_paths: 0 refused, 0 stale allow entries at HEAD (exit 0)
- git merge-tree --write-tree origin/main HEAD -> 00b5be1ffe5f2b569ee3d6e74f76ad7a759afb0e (exit 0)

Independent mutants planted on repaired harness logic and killed (tree restored clean after each):
- m1_reach_no_restart (omit sys.monitoring.restart_events() in ReachRecorder): killed (r1=37 r2=0, exit 1)
- m2_class_const_gap (restore elif not prefix: in _top_level_symbol_map): killed (m1==m2=True, exit 1)
- m3_ignore_over_max (drop over_max > 1e-6 check in _cycle_failure_reasons): killed (errs=[] for over_max=0.5, exit 1)
- m4_tracked_raw (remove TrackedRaw.items and TrackedRaw.values): killed (ok=False, after_raw_copies=["unused_a", "unused_b", "used_c"], exit 1)
- m5_select_no_exec (early return 0 before executing chosen in --select): killed (seen=[], exit 1)
