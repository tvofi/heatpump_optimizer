Fix review: merge 659b70e577335729e00845ab6cc5d20d9af8fbbf

bus-nonce: f0325c7b1661a7a2786801c1a8a3ffcd
pending-ci: gate

Round 1 (first review of #4222; scope full). Measured at 659b70e577335729e00845ab6cc5d20d9af8fbbf, merge base 12c3eaaad88b7e2aff3611950c2d1221aa88ada9. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 659b70e5` exit 0 (tree e1027e83a1), no conflict.
- RESULT step 1, mutation proof: round-note `vacuous_probe.py` at the head: `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (25 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). The reviewer's own 8 production mutants (ev/mutants.txt), built independently of the body's list, all killed: m1, m2, m3, m4, m5, m7 and m8 by `tests/features_plan.py` (rc 1, the failing row naming the mutated behaviour, ev/mutants_plan_fails.txt). m6 (newer store document keyed `store_version`) is green in features_plan.py and red in `tests/finite_boundary.py` "every store's version mismatch ... (#1740)", `unsurfaced=['thermal_learning@-1:...']`, as the body states (ev/m6_finite_boundary.log).
- RESULT barrier detects: removing sv's "teknisk detalj" mark from `update_failed` turns `tests/features_surface.py` red on both rows: arm 1 `refused ['coordinator.py:11117 update_failed:{error}']` and the `{error}`-slot rule (ev/barrier_null_control.log). At the head, green.
- RESULT head runs: `tests/features_plan.py` 174 passed, `tests/features_surface.py` 619 passed, `tests/finite_boundary.py` 131 passed (ev/head_runs.txt).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT step 2: no finder's harness named (review packet: "none"). The class barrier (features_surface.py arms 1 and 2) and the plan-seam class drive are the committed harness. Shown failing on a perturbation above. The body says the head's tests ran against base production and went red; I did not re-run that.
- RESULT step 4: `tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`, rc 0. No golden or claim file is in the diff (ev/env_drift.txt).
- RESULT step 5: VERSION, manifest and RELEASE_NOTES.md are untouched in the three-dot diff.
- RESULT step 6 / translation catalogue: a script cross-checked every key the code can raise against strings.json, en, sv and de: `tibber_fetch_failed_<class>` and `price_feed_stale_<class>` for the 7 non-auth classes, the raw fallbacks, `tibber_auth_failed`, the six `comfort_band_<variant>` and six `comfort_band_contradiction_<variant>`, `store_version_newer` and `pump_write_ignored`. All are present in all four files, and no template uses a placeholder outside its class's set. The only absent pair is `_auth` (see Findings).
- RESULT D12: the body's matrix covers the axes the change reaches (price source Tibber/entity, auth, covered/uncovered, pump space setpoint present/absent, weekend and holiday pairs present/absent, store, worker). Unreached axes (buffer, secondary heat, mixing valve, DHW, emitters, zones, cooling, optional sensors) read no changed path: none of the 9 changed production files reads their config. No unenumerated reached row found.
- RESULT step 14: `tests/structure_budgets.json` moves only downward (`class_excess_loc` 16928->16918, `max_class_loc` 7587->7577, recorded_at), re-recorded in 8155119190 with its reason. No raise. CI `arch-score / arch-score` success at the head.
- RESULT step 16: no new skipped actuator write. `pump_arbiter._not_held` changes only its log text and repair placeholders; the retry path is unchanged.
- RESULT step 10: the forward-carry (supply_hold `{mode}` label splice) is in `R11-SEAM-REASON-TEXT-SPLICE`'s carries on handoff/audit-r11-roster at cf4217e2f4, with its null control stated. carry_audit at the head: 1 routed, 0 unrouted.
- RESULT step 11, CI at the head: `tests / mutation` failure (an owed red). Its log: `MUTATION TABLE REFUSED -- 616 unpinned site(s) against 603 ... 13 of them added by this diff`. The 13 `ADDED UNPINNED` sites are exactly the body's `## Unpinned sites`, answered under `## Red checks` (predicted by prepr ci-predict; mutation-autofix pins them; `ci-autofix.md`). Answered: no note owed. `tests / nightly-status` failure is not in the owed-reds set. Every other completed required check is green, and the rest were still running at verdict time (ev/classify_poll.txt; classify read WAIT throughout).

## Findings

- Note: translation-gap: `PriceFailure` class `auth` has no `tibber_fetch_failed_auth` exception or `price_feed_stale_auth` issue template in any catalogue. It is unreachable at this head: an `AUTH` failure comes only from `pull_prices`' "reauth" arm, so `_raise_price_failed` takes `tibber_auth_failed`, and `note_price_outage` is passed `covering=False` (`not auth and ...`), so the stale key computed for it is never used. Nothing is broken now; it stays safe only while AUTH and reauth stay coupled. Carry: dismissed: unreachable at this head, no failing configuration exists

## Friction

none
