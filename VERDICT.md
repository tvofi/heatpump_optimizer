Fix review: merge 3d2df0259314938244b745f1b29de233044d1e4c

bus-nonce: a92c8d707a0c1cb56fe0939dd1a8a366

## Scope

Round 1, full review (no earlier verdict). The head is the body's measured `be0a6a6137` plus one mutation-autofix commit: `mutant_run.py --pin-only be0a6a6137 3d2df02593` reads `PIN-ONLY: the reviewed diff did not move`. `git merge-tree --write-tree origin/main 3d2df02593` exits 0: no conflict. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so this contract is current.

## Evidence

- RESULT mutation (step 1): `vacuous_probe.py` at this head prints rule A 0, B 0, C 21 (28 line reverts, 1 hand-owed), `ev/vacuous_probe.txt`. Each of the 28 LINE_REVERTs was run against `tests/features_model.py` in a `git archive` copy of the head, line by line (`ev/linemut_driver.py`, `ev/linerevert_spec_semantic.json`, log `ev/linerevert_features_model.log`). The fixed name was replaced by the literal `20.0`, so a kill is on value, not `NameError`. Null run: 66 checks pass. 27 KILLED, each by a named value check or the census row for the read it removes. 1 SURVIVED: `thermal_model.py:3724`, which the body already calls equivalent (the line above resolves `store` the same way).
- Three revert lines die only of `NameError` and are not semantic mutants: `optimizer.py:62` and `thermal_model.py:84` (import lines), and `optimizer.py:3318`. At 3318, `stored_heat_survival`'s default `ambient` changes from `DHW_COOLING_REFERENCE_AMBIENT_TEMP` to `DEFAULT_TANK_ROOM_TEMP`, which const.py defines as that same constant, and the one production caller (`optimizer.py:3777`) now passes the room explicitly. So that revert is equivalent by construction.
- Every other rule C line matches a hand mutant the body lists by function. The hand-owed `dhw_planner.py:676` is the body's "run-up's call reverted to the three-float call: TypeError". My line-level run reproduces the kill for each of these.
- RESULT fix reverted: base production `a181b4980a` with the head's `tests/features_model.py` stops with `AttributeError: ... no attribute 'CONF_TANK_ROOM_TEMP'` (`ev/fix_reverted.log`). No pinned check passes with the fix reverted.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_model.log`).
- RESULT goldens (step 4): `env_drift.py --all 004f30d3f5` reads `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)` (`ev/env_drift_all.log`). `env_drift.py --claims-only` reads claims hygiene ok. The only moved fixture is the float-free `config_flow`, and it is claimed.
- RESULT step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT figures re-derived at this head:
  - 66 checks at the head, 41 at `a181b4980a`.
  - `_TR_DRIVERS` has 21 entries (AST count).
  - `TANK_ROOM_AMBIENT_TEMP` summed over custom_components at `a181b4980a` is 27, and `BUFFER_AMBIENT_TEMP` is 3. At the head only thermal_model.py names it, 3 times.
  - `dhw_coast_hours(55, 20)` is 168.0 h with a 20 °C room and 113.8 h with an 8 °C room.
  - STRUCTURE RATCHET PASSED; `Architecture score: dS +0.0000 NULL`; FEATURES FREEZE: HOLDS; `MODE: SCOPED -- 37 script(s) run, 3 scoped out`.
  - `guard_pins.py`: ALL 444 GUARD PIN CHECKS PASSED.
  
  The body takes its figures against merge base `a181b4980a`. This review measures against the current merge base `004f30d3f5` (main merged in `f3bacefb13`).
- RESULT step 6, D12: each row of the body's `## Setup matrix` names a check, and each named check is present in tests/features_model.py (`ev/matrix_checks.txt`).
  - Rows that are reached, and covered: one and two zones, with and without the valve, wood tank, combi store, separate tank, no DHW tank, the DHW and buffer learners, stored rates, sysid, invalid stored value, option unset.
  - Rows the body marks as not reached: secondary heat, emitters past two, cooling, control surface. I agree. I grepped custom_components for every standing-loss product (`*heat_loss_coefficient *`, `ua_kw_per_c *`, `ua_tank *`, `store_step`), and every tank-loss site reads `tank_room_temp` or `ambient_c`. Cooling hands off in `pump_arbiter.cooling_mode`, and the model has no cooling path that reads the buffer room.
  - Class rule: the census check (`_tr_readers` against `_TR_DRIVERS`) and `_tr_fixed_ambients` are the enumeration, and both run in the suite.
- RESULT survivor_triage `optimizer.py:6209 CLAMP_DROP c52b53d0` (equivalent): `cop_flow_reference_temp` appears only in its thermal_model.py:443 declaration and its readers, with no option, service or `from_config` mapping. So the bisection floor of 35 °C holds against the selector's 35 °C maximum.
- RESULT forward-carry (step 10): the outdoor-placement carry (item 19bc2919) is on `handoff/audit-r11-roster` at 820b42f332 (`wave-r11-groups.json`), and a follow-up group is cut for it on the owner's ruling.
- RESULT CI: `merge_train.py classify 3d2df02593 --pr 4113` reads `GREEN 3d2df0259314938244b745f1b29de233044d1e4c pending: none red: none` (`ev/classify.txt`). The only non-success runs at the head are skipped autofix and record lanes (`ev/head_checks_nonsuccess.txt`). `tests / mutation` is green at the head, which settles the body's `## Red checks` mutation line after the pin commit.
- RESULT owed reds over the range (`ev/earlier_heads_red.txt`, `ev/owed_reds.txt`):
  - `tests / mutation` and `tests / closures` (UNDER-SCOPED) are answered in the body's `## Red checks`.
  - `gate` aggregates the others.
  - `pr-contract / pr-contract` was red at `29b91f724c`: job 145809573620, `ERROR [pr-body] ... check tests / closures is red and ## Red checks does not name it`. It is green at the head, and the body does not name it (note below).

## Notes

- Note: root-cause-unanswered: `pr-contract / pr-contract` went red at `29b91f724c` on a body that did not yet name the `tests / closures` red. The current body does not record this red. The cheaper detector is `policy_lint.mjs --pr-body` run locally against the body before it is set. Carry: dismissed: body-paperwork red, green at this head; C5 note, nothing in the code owes a change

## Findings

none

## Friction

none
