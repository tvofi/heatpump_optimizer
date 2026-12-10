Fix review: blocked d60e7c0b3b4717f50776f13d70d3ff2f9fdb5080 mutation-vacuous: duty_switch.py:662 the `utc_elapsed_seconds(now, since) < 0.0` disjunct of _current_leg's guard deleted survives every check; the observable behaviour it pins (an observation stamped ahead of now is no observation) is untested, the named null control passes without it

bus-nonce: 6061f1d20f8f063e3e282405cfa62b9c

Round 1 of this PR's review.

## Block

`custom_components/heatpump_optimizer/duty_switch.py:662` (`_current_leg`):
`if duty not in ("space", "dhw") or since is None or utc_elapsed_seconds(now, since) < 0.0:`.
The body says "A start ahead of now is no observation", and the check
`#3529: a charge observed from this very instant is kept (age 0); null control, a start 1 s ahead of now is none`
is named as that control. With the third disjunct disabled (`< 0.0` -> `< -1e9`), `tests/features_plan.py` reads
`ALL 181 FEATURE CHECKS (PLAN SEAM) PASSED` (ev/M7_future_start_ok.res, rc=0). The null control passes vacuously:
its plan's heating step is long, so the need rule returns `space` with or without the guard. The `future start`
row of `#3529 m3/m8` passes vacuously for the same reason.

The behaviour is observable. The probe (ev/probe_mk.sh) inserts after the m3/m8 check, on that check's own `_rc_short` plan at 11:52:00 with `duty="dhw"`:

- head: `{'future heating vs short hot water': 'dhw', 'past heating vs short hot water': 'space', 'no observation vs short hot water': 'dhw'}` (ev/probe_head.log)
- guard disjunct deleted: `{'future heating vs short hot water': 'space', ...}` (ev/probe_mutant_guard_deleted.log)

A heating reading whose `last_changed` is ahead of now (clock skew between the pump's bridge and HA) suppresses
a short planned hot-water step when the guard is gone, and no check sees it. The body's `duty_switch.py:662 GUARD_OFF`
and `CMP_BOUND` kills do not cover this. GUARD_OFF removes the whole `if`, and CMP_BOUND (`<=`) is killed by the age-0 row.
Neither proves the future-start disjunct.

Owed: a check whose future-start row differs from the guard-off result, for example the probe's
`("space", 11:58:00)` against `_rc_short` at 11:52:00 with `duty="dhw"`, expecting `dhw`. Then show it red with the disjunct
deleted and green at the head.

## Findings

- Follow-up: D12 row m7 (mapped role, cooling) is not driven by a check. I verified it structurally: `_mode_for` (`pump_arbiter.py:1364`) returns `None` under `cooling_mode(inp)` after `_served` → `_share` has read the role, so no mode is written. The charge flag path in `solve_fields` is config-independent and is driven by m6's flag rows. Carry: dismissed: structurally verified at pump_arbiter.py:1364, the flag path is m6's
- Note: the head moved from the dispatched d60e7c0b3b to ada5c120073f402c11d65ca3ec60eafa30cc3ead, adding only `dev/programme/delivery/4223.md`. `review_carry.py d60e7c0b3b ada5c12007` prints `CARRY`, so the findings here apply to both heads. Carry: dismissed: record-only commit, review_carry CARRY

## Evidence

- Mutation proof, re-run by this reviewer with its own mutants on a `git archive` copy of d60e7c0b3b, each run with `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` (ev/mutants_summary.txt, runner ev/run.sh):
  - killed: M1 observed leg never released, M2 leg_observed never set, M3 learner always opens, M4 no keep mark, M5 only `dhw` decides the flag, M6 no `dhw_enabled` gate, M8 defrost releases, M9 `duty_since` None, M10 mark read from any pass, M11 observed heating given a DHW previous mode.
  - survived: M7, the future-start disjunct (the block).
- `tests/features_plan.py` at the head: `ALL 181 FEATURE CHECKS (PLAN SEAM) PASSED`, 16 of them `#3529` checks (ev/features_plan_head.txt).
- vacuous probe (`proto/vacuous-probe`) with this body: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). It draws line reverts only, so it cannot see the survivor above.
- Finder's harness `dev/audit/harnesses/dhw_short_charge.py series .../contrib-2026-12-05-to-07.json` gives identical output at merge base 12c3eaaad8 and at the head, as the body states (flat by design, recordings only). Harness sha1 9fbb072adc54 and fixture sha1 157920d1909f match the body (ev/finder_harness_base.txt, ev/finder_harness_head.txt). The companion is the m1a/m1b checks, green at the head.
- `tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`. The one claim is `config_flow`, ADDED leaves, and `tests/golden/config_flow.json` moves in the diff (ev/env_drift_all.txt, ev/claims_budget_diff.txt).
- `VERSION`, manifest and `RELEASE_NOTES.md` are untouched in `git diff $(merge-base)...head`.
- `tests/structure.py`: `ok module_excess_loc 21483 <= 21483`, `STRUCTURE RATCHET PASSED`. `archscore --diff`: `Architecture score: dS +0.0000 NULL`. I judged the listed raise payments and found no missed one that improves the code; the +5 sits in const.py, config_flow.py and pump_arbiter.py, as stated.
- `git merge-tree --write-tree origin/main ada5c12007`: exit 0, merges cleanly.
- CI: `merge_train.py classify ada5c12007 --pr 4223` printed `WAIT ... pending: gate red: none` on both polls. The review packet saw `gate` failure at d60e7c0b3b, which is outside the `owed-reds` set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`). This block does not turn on CI.
- Production read: `_current_leg`, `_kept_leg`, `note_mode_write`, `observed_duty`, `read_duty`, `with_dhw_under_way`, and the arbiter's `_share` read gated on `dhw_enabled`. Beyond the block, I found no defect.
- Seat comms: `seat_comms.sh` init, ckpt and inbox ran with no output and no commands. The heartbeat loop was not started.
