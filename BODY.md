A repair or a warning now goes when what it reports ends, and an unreadable record is told once. Before this, the notice that the pump's disinfection switch may still be on could never be cleared, a grid fee turned off left its warnings up for good, and a duty-switch file this release cannot read was read again and warned about every minute while its learner never started. Builds `R12-SEAM-actuation-lifecycle` on ADR-R12-008.

stacked on 18316ac139aae34ba22847e37cf577de8c60dd02 (batch C's head) and actuation-release-F at 15307de9520035025aa92764b0a1b3a810a91974, joined in c1df0f88045064433507a030f4f0b985b12e1f00. "The base" of a before-figure is their join, 8708dda4f886c1cac19ef7af12a307f759b0d968.

Closes #4464
Closes #4485

Refs #3796: the brief gives this group the issue and nothing of it is left open, but the roster's list for the group does not hold it and preflight refuses the keyword. It can close at this merge.

### What changes

- `D10-k2-2` (#4464): `DisinfectionSwitch.lost` is one persisted record beside `owned`, read every cycle. `recover` ends each entry whose switch reads a state again, and `LegionellaGuard._drive_switch` takes its repair down. A switch that reads off ends there. One that reads on was never seen off, so it is owned again and turned off, as an owned switch already is inside its half hour. `docs/configuration.md` says so.
- `D1-k2-6` (#4485): `duty_switch._load` reads once through `store.load_mapping`; a failed read starts the learner from nothing in memory. The store already refuses to save over a document it could not read or a newer release wrote, so the stored learner waits for a restart. `learned_payload` gives the weekly snapshot nothing in that state: a later restore would otherwise have replaced the good record with an empty one.
- The same flood in the room history: `room_record._load` reads again each cycle by design (#4496), and warned each time for a version it does not read. `QuarantiningStore._surface_version` now latches on hass, as the unread warning beside it does, and is released by the next read that lands.
- #3796, its grid fee instance: `_fee_series` audits whether or not the fee layer is active, and answers empty when it is not. So a layer set to none, or left with no rule and no fixed fee, takes `grid_fee_magnitude` and `grid_fee_sign` down. An inactive layer still reads no fee entity.

### The four instances of #3796, at the base

| Instance | State |
|---|---|
| `_clear_worker_fallback` | already cleared by the first solve that lands, a restored notice included; not changed |
| `solve_failures` | already cleared by any successful solve, whatever the counter; not changed |
| `_audit_grid_fee` | reproduced; closed here |
| `_drive_switch` | reproduced; closed here |

`D1-k1-1` and `D10-k1-4`, listed in this group's row, are #4478 and #4462: the plan moved both to R12-SEAM-cycle-lifecycle, which the base holds.

### Each supported setup

The switch rows are in `tests/features_dhw.py`, the fee and record rows in `tests/features_inputs.py`, each in a section named `R12-SEAM-actuation-lifecycle`: the test split files a check by the modules it names.

| Setup | Behaviour |
|---|---|
| control mode, another switch configured | the repair goes on the first state read; on is turned off, off is left alone |
| control mode, the lost switch configured again | the same |
| observe mode, a switch or none configured | the same: a switch this integration turned on is released whatever the mode says now |
| each of the above across a restart | the same, from the stored record |
| null: the switch still has no state | the repair stands, nothing is saved and nothing is written |
| fee mode none; rules with no rule and no fixed fee | both notices go |
| null: the same bad fee; a plausible fee | both stand; both go, as before |
| a stored duty-switch record, readable | read once, told of never |
| null: none of these keys set | goldens unchanged, no fixture claimed |

### Limits

- A repair raised by an earlier release has no stored record behind it, so nothing takes that one down; it can be ignored in Home Assistant.
- A lost switch a person turns on by hand before it is first read again is turned off once: it cannot be told from one left on.

### Alternatives not taken

- Reading the duty-switch file again each pass with the warning latched: the learner would still learn nothing until a restart.
- Taking the record of standing repairs from Home Assistant's issue registry: it would cover the first limit, but one entry could then claim a switch another entry lost.

## Head

33b5aef4a5f59c4789d22f2b5dbbe62073a31f55

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 8708dda4f8...HEAD --mutant "custom_components/heatpump_optimizer/disinfection.py:323 LINE_REVERT" --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_dhw.py'`

```
PROOF custom_components/heatpump_optimizer/disinfection.py:323 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
```

By hand, 23 breaks, one at a time: the first 14 sites below, each against `tests/features_dhw.py` or `tests/features_inputs.py`, and nine changes no drawn site covers (the fee audit gated on an active layer, the fee entity read by an inactive one, the fee left off the prices, the version latch never released, the lost field undeclared, the first saved record, a second lost entry, the repair never raised, the snapshot guard dropped). All go red. `store.py` 1355 and 1358 go red in `tests/finite_boundary.py`.

## Unpinned sites

Each was broken and killed; `mutation-autofix` writes the pin. The 13 pins of lines this diff rewrote are deleted.

- `custom_components/heatpump_optimizer/coordinator.py:6516 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6813 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:93 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:93 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:243 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:261 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:261 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:263 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:666 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:666 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1337 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1346 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1355 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1358 RETURN_DEL`: killed, pinned by mutation-autofix

Sites the prediction lists in other files, or at other lines of these, are the stacked base's.

## Null control

The two scripts of this head, run on the base's production code: `tests/features_dhw.py` fails 18 checks and then stops at `recover`, which the base does not have; `tests/features_inputs.py` fails 6. All 24 are in the new sections, and the checks that are controls pass on both. On this head both scripts pass.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` (81 checks) and `tests/features_inputs.py` (263): the checks above, at the base and at the head.
- #4464, the finder's `$EXPORT/harnesses/g2_repair_issues.py` from `r12pre/find/D10-k2` (sha1 f79b476560c8). At 69b0f0a4b9, before the joins, unmodified: `switch_lost_standing` 1. The join gave the guard an `entry_id` its stand-in lacks, so there it runs with that one field added (sha1 75b65d48338c): 1 at the base, 0 at the head; `switch_lost_raised` 1 at both; the null control `write_failed_standing` 0 at both.
- #4485, the finder's `$EXPORT/dev/audit/rounds/round12pre/D1-k2/B/duty_switch_reload.py` (sha1 df2073d2dbb7), 10 passes. A newer document: 12 loads and 12 warnings at the base with the learner never loaded, 1 and 1 at the head with it loaded. A load that raises: 12 loads, not loaded; 1 load, loaded. Null control, a healthy record: 1 load, 0 warnings, loaded, at both. Its warning count is keyed on the unformatted log template, which the latch does not carry, so the counts above are of a copy keyed on the message (sha1 c67b8a8a1d23); the original reads 0 warnings at the head.
- The seam census of the same export, `$EXPORT/dev/audit/rounds/round12pre/D1-k2/B/store_versions.py` (sha1 9bc9899b6006), at 69b0f0a4b9: of its stores, `duty_switch` and `room_history` repeat the version warning (`repeat=1`). Both are closed here.
- `python3 tools/audit/classes/n_uncleared_issue.py custom_components/heatpump_optimizer`: 10 seams at the base and at the head. The switch's seam loses its `no_clear` mark. `store_version_*` keeps it: it is not persistent, so a restart drops it. The one `restart_gated` seam, `freq_watchdog`, restores its latch from the store. The enumerator does not see the fee notices, which had a clear that was never reached.
- `python3 tests/structure.py`: no budget raised; four are re-recorded down (`class_excess_loc`, `max_class_loc`, `module_excess_loc`, `seam_cut_total`).
- `python3 tests/env_drift.py --all 8708dda4f8`, with `GOLDEN_MODE=drift`: exit 0.
- The scripts this diff reaches, by `python3 tests/closure.py select --diff 8708dda4f8`: all pass but the checks under Red checks. They ran while the head was being finished: after the last production change `tests/features.py`, `features_plan.py`, `finite_boundary.py`, `solar_alignment.py`, `features_dhw.py`, `features_inputs.py`, `entities.py` and the drift check ran again; the rest ran one expression of `_fee_series` earlier.
- Tests changed to follow the behaviour: two checks in `tests/features.py` pinned the repeated read that #4485 asks to end. `tests/finite_boundary.py` and `features_plan.py` listened to the store's own logger, and the latched warning is `log_latch`'s record. `tests/solar_alignment.py` builds a bare coordinator, which now needs what the fee audit reads.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 8708dda4f8`

Architecture score: dS +0.0000 NULL

## Approval

This group changes no policy file. `dev/governance/dimensions/D15.md` is in the diff against `main` only through the stacked base, whose own pull request records its approval; none is claimed here.

## Red checks

- `tests/entities.py`, "the unpinned total may only fall": 1175 sites against a cap of 779. 16 are the sites above, which `mutation-autofix` pins once the pull request exists; the base reads 1160. Cheaper detector: `tools/pr/ci_predict.py` already lists the sites, at no added cost.
- `tests/entities.py`, "architecture.md's module map lists every module in the package": inherited. It misses `zone_learning.py`, which batch C adds; this diff touches neither. It belongs to that batch. Cheaper detector: none needed, the check is static.
- `tests/features.py`, "#1523 class check": inherited. It names a stale `_apply_split` entry in its own table; batch C moved that function out of the coordinator, and this diff touches neither. It belongs to that batch. Cheaper detector: none found; the check needs the whole package.
- `tests/entities.py`, "tests/features.py keeps the freeze" and its two "null control (copy)" checks: inherited, the same at the base. They name two sections of batch C that sit in a script other than their home, `R12-SEAM-modes-F` in `tests/features_actuation.py` and `scenario_savings` in `tests/features_plan.py`. The new sections here are at home. Cheaper detector: `dev/audit/harnesses/features_freeze.py`, which reads only the scripts.
- `tests/entities.py`, the three "R11 N-confounded-learner barrier" checks: inherited, the same at the base. They name `_load_scalar_learners` as an unlisted seam; this diff does not touch it. It belongs to the change that added it. Cheaper detector: none found.
- `tests/harness_headers.py`: inherited, the same missing `zone_learning.py`. The round-4 `D6/claims.py` harness counts it (`arch_map_missing` 1, `claims_true` 122), so its header and its two committed outputs differ. Cheaper detector: the module map check above.
- `prepr.sh`, "check scopes": D5 seat s2 holds 4641 text units against a cap of 4500. The join already holds 4623 before this change, and `scopes.json` already carries the move of 69b4891c, so the repair is a further split of that seat, which this group may not make. Cheaper detector: the step itself, run on the join.
- `arch-score / arch-score`, `governance / policy-docs`, `governance / wave-script`, `tests / closures`, `tests / typing`: red history of commits in the stacked base, which their own pull requests answer. This commit has no CI run yet. For its own change, against the join: the architecture score is NULL, no closure red is predicted, `tests/typing_ruler.py` passes at this head, and no policy file is touched. Cheaper detector: none owed here.
- `tests / mutation` at 33b5aef4a5f5: red by construction on the sites under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
