Fix review: blocked b046055a5895eedfc11354a81ddc49a66aa24ecf class-open: sysid.book_measured's half-cycle window is CYCLE_HOURS, not the configured cycle; at a 10-15 min optimization_interval a skipped step's sample is still booked

bus-nonce: dc0edce7ab87fd0127d377030590b556

## Block

- The pairing guard added in 5c1019af04 (`custom_components/heatpump_optimizer/sysid.py`, `SystemIdentification.book_measured`) books the measured heat onto the last sample when `abs(last.when - start) <= CYCLE_HOURS * 1800.0`. `CYCLE_HOURS` is `DEFAULT_OPTIMIZATION_INTERVAL / 60`, a fixed 0.5 h, so the window is always 15 minutes. The coordinator's cycle is not fixed. `update_interval` is `timedelta(minutes=config.optimization_interval)` (`coordinator.py:3550-3552`), and the options flow accepts 10 to 120 minutes in steps of 5 (`config_flow.py:1875`). `interval_start` is `heat_energy.meter_of(self).cycle[0]`, the previous cycle's read instant.
- So the gap a skipped step leaves is one configured interval, and the guard's predicate is unguarded on that axis. Measured (`ev/short_interval.py`, my instrument; the last sample sits one cycle before `start`): `interval=10min skipped-step booked=True`, `interval=15min skipped-step booked=True`, and 20, 30 and 60 min `booked=False` (`ev/short_interval.txt`). On a 10 or 15 min install, sysid can skip a step: in a COMFORT, BOOST or OFF cycle, a solve-gate refusal, or a stand-down, `_run_system_identification` does not run (`coordinator.py:5955`, the `async_run_optimization` guards). When it skips, the interval's measured heat is written onto a sample that began a different interval. That is the pairing error the ruling's guard exists to refuse. The body states "a skipped step's sample ... keep[s] the estimate", and its matrix row "sysid: last sample off the interval's start (skipped step) | estimate kept" is false at those intervals.
- The ruling's own text reads "within half a cycle of the interval start". On a 10 minute install, a cycle is 10 minutes. Killing check owed: derive the window from the cycle actually in force, for example half of `cycle[1] - cycle[0]` passed beside `interval_start`, or the configured interval. Add a row of the guard test at a non-default interval (10 min, skipped step leaves the estimate), red under today's constant window.

## Findings

- The two INTRODUCED `governance / instrument-self-tests` steps (`Show a planted owner-only canary reaching no public path of the audit pipeline`; `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`) fail identically at the merge base 84b68dc994, which is origin/main's tip. `python3 -I tools/audit/check_scopes.py --self-test --repo .` gives `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...` at the base (`ev/check_scopes_base.txt`). `python3 -I dev/audit/harnesses/owner_only_channel.py` gives `RESULT arms=48 failed=1 / OWNER-ONLY CHANNEL BROKEN: SCOPES null: ...` and rc=1 at the base (`ev/owner_only_channel_base.txt`). They are main's reds, not this pull request's. classify's INTRODUCED attribution is wrong for them. Carry: dismissed: red identically at main's tip 84b68dc994, not introduced by this diff; main's lane owns it

## Evidence

- Round: 2 (a later round over 7563aa4629). Scope: delta. review_carry printed FRESH-REVIEW. The PR's own commits in the delta are e44b0aab80, bea85b0de1, 3730b118f8, d26221bfab, 5c1019af04 and f7a6b39f8a; the rest is main merges.
- RESULT previous block resolved: `TWOZONE_SRC_LEDGER` is now killed by `tests/features_model.py` (`FAIL hybrid source on, two zones: the forced pass's store delivery (lift_delivery) plus _step_source_kw equals house_heat_kw ... store1=1.4631 src1=1.5854 house=1.4631`).
- RESULT previous finding resolved: `COOLING_ARG` is now killed (`FAIL the cycle refuses the house meter's heat while the pump reads a cooling mode ... {'heat': 5.22, 'cool': 5.22}`).
- RESULT delta mutants (my driver `ev/mut.py`, output `ev/mutants.txt`): all 11 killed by `tests/features_model.py`. They are TWOZONE_SRC_LEDGER, COOLING_ARG, REPLAY_HOUSE_NONE, GUARD_NO_START_CHECK, GUARD_LT, GUARD_NO_ABS, GUARD_WIDE, GUARD_OFF, START_CYCLE1, START_NONE and STEP_DETACHED_NOSTART.
- RESULT the `_replay_interval` refactor (3730b118f8): both callers previously passed `coord._flow_bias.house_heat_kw`, and there is no third caller. Behaviour is unchanged and REPLAY_HOUSE_NONE is killed. structure_budgets moves down only (class_excess_loc 16961->16958, module_excess_loc 21534->21531).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT kernels: `cloud-setup.sh --kernels` over `tests/features_model.py` at the head printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_fm.txt`).
- RESULT env_drift: `env_drift.py --all 84b68dc994` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)` (`ev/env_drift.txt`).
- RESULT VERSION, manifest and RELEASE_NOTES.md: untouched in the three-dot diff from 84b68dc994 (`ev/version.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge_tree.txt`).
- CI: `merge_train.py classify` printed `RED b046055a58... pending: gate red: none introduced: 2` (`ev/classify.txt`). No owed red is concluded red. The two INTRODUCED steps are under Findings: they are main's.
- The live PR head read by REST is b046055a5895eedfc11354a81ddc49a66aa24ecf, the head measured.
- review_packet could not read the head over GraphQL (403 from this seat), so its `head-ready` and `required-red` refusals are unreadable-source refusals. I took the check state from classify over REST.
- `ev/short_interval.py` and `ev/mut.py` are the reviewer's own instruments, not the finder's.
