Fix review: merge

Target: fa4a1127646681110adf246a4ab6c80130098139
Ref: refs/heads/handoff/r12-survivors-b1-dhw-away
Body-ref: refs/heads/handoff-body/r12-survivors-b1-dhw-away (4be291d08bd7a594016b4f803bddc86c82e98eac)
Base: df1b732a1bc45d6b2878ac481414872bb517ddec

Scope and invariants:
- 57 files changed: tests/features_dhw.py, tests/features_actuation.py, tests/mutation_survivors.json, 35 tests/mutation_ledger/killed_by/*.json (20 features_actuation.py, 13 features_dhw.py, 2 features_plan.py), 19 tests/mutation_ledger/survivor_triage/*.json (17 dhw_planner.py, 2 away.py).
- Zero production files, VERSION, manifest.json, RELEASE_NOTES.md, or *_budgets.json modified.
- tests/mutation_survivors.json: 212 -> 158 (54 removed: 30 dhw_planner.py, 24 away.py; 0 remaining in either module; 0 added; 0 other removed).

Verification outputs at fa4a1127646681110adf246a4ab6c80130098139:
- tests/features_dhw.py: ALL 109 FEATURE CHECKS (DHW SEAM) PASSED
- tests/features_actuation.py: ALL 618 FEATURE CHECKS (ACTUATION SEAM) PASSED
- dev/audit/harnesses/features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s))
- tests/structure.py: STRUCTURE RATCHET PASSED
- tests/mutation_table.py --scope changed --base df1b732a1bc45d6b2878ac481414872bb517ddec: 200 unpinned site(s) of 11746 candidate sites, 262 at the ratchet base; ledger agrees with deterministic inventory; MUTATION TABLE PASSED (empty scope)
- tools/audit/seat/ref_privacy.py --check: 0 refused
- tools/audit/seat/tmp_paths.py --check: 0 refused, 0 stale allow entries at HEAD

Adversarial audit:
- Audited all 19 equivalent triage entries against source (no live/killable blockers found):
  - 1198d8b3 (Sterbenz's Lemma): verified 1e-6 * 2**53 = 9007199254.740992 (neighbours 9.999999999177334e-07 and 1.0000000000287557e-06); sole source is _tank_decay returning float64 np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0).
  - 051a1593 (mixed): both live clamps (n_steps, min(n_steps, 1)) independently killed (rc=1); third variant max(dt, 1e-6) -> (dt) affects only dt <= 0 or 0 < dt < 1e-6.
  - 29c2028d (mixed): live clamp first + 1 independently killed (rc=1); second clamp min(deadline_step + 1, n_steps) -> (deadline_step + 1) equivalent because _place_legionella_step only slices prices[first:limit] and off[first:limit].
  - 0d9190a8 (CMP_BOUND): verified _partload_derate enforces derate < partload_derate_limit, preserving monotonicity so fallback returns the identical clipped plan.
  - b8ab8111 (CMP_BOUND): verified monotonicity and time-invariance of f(x) = decay * x + gain for decay >= 0.
  - d2584b72 (GUARD_OFF): verified parse_windows(format_windows(learned)) merges consecutive ranges identically via _normalize.
  - 33694961 (CMP_BOUND): verified extend_dhw_temps safely reads temps[size] (length size + 1) and executes range(size, size).
  - Remaining entries (0fbced3d, 0a26182e, 73e5e910, a586f6d3, b0bbb6d9, 152250ba, fe4dab0c, 1c5dbe8e, 2befee09, 4d962260#2, e1433e05, 9a374b0b) verified equivalent against source.
- Independently executed 16 isolated section mutation probes (10 dhw_planner.py, 6 away.py) with __file__ import assertions: both unmutated baselines rc=0, both comment-only null controls rc=0, all 16 mutations rc=1 against real production assertions (no tautologies):
  - dhw_planner.py: 219aebba_hi, 219aebba_lo, 051a1593_v1, 051a1593_v2, 29c2028d_v1, aacbbc1b, cb09571d, 0de93a6e, e477a434, 388b55d0.
  - away.py: 7356eb30, b7423065, 0f2ad31a, 1144eb54, 874a6461, a4138d66.

Blockers: none

Notes (non-blocking):
- 051a1593 triage wording: line 1138 raises ZeroDivisionError for dt == 0, whereas for negative dt (unreachable) line 1138 computes max(1, min(n_steps, neg)) == 1 rather than raising.
- 0d9190a8 triage note: GUARD_OFF on line 1955 is killed by the #4724 call-count spy in tests/features_dhw.py, so CMP_BOUND (<= -> <) is theoretically observable through that spy only on a measure-zero exact float64 tie to joint_limit + 1e-9; treating it as equivalent is sound.
