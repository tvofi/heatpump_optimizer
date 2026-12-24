Fix review: blocked 9c9b00685e9b1f83ad085cdbfec05ef31bd56132 class-open: axis every source a config or options flow accepts unenumerated (e.g. solar_pv CONF_PV_EXPORT_PRICE_ENTITY)

R12-SEAM-config-validation, review round 1. No bus-nonce was given in the brief. The code that is here does what its six issues ask; the one block is the set the group claims to close.

## Block

1. **class-open.** The body's first sentence, the subject of b2ec83ee73 and ADR-R12-010 quantify over every source a flow accepts: "tested before it is stored", by "the reader the cycle uses". The body gives an enumeration for #4465, #4498, #4504 and #4469, and none for #4463, whose issue names two seams. Pickers of a source that store it unread, in neither the diff nor a disposition:
   - `solar_pv` CONF_PV_EXPORT_PRICE_ENTITY (`config_flow.py:1914`). Driven at the head: a missing sensor and an unavailable one are both stored with no error. The cycle's reader (`coordinator.py` `_pv_export_price`, `_entity_price`) then falls back to the static price, with no log line and no repair issue. Control in the same run: the same missing sensor as the main price entity is refused with `price_entity_empty`.
   - `user` CONF_WEATHER_ENTITY (`config_flow.py:1248`). Driven at the head: `weather.not_there` moves on to `user_sensors`. Setup then continues degraded, with a warning.
   - `scenario_savings` CONF_SCENARIO_ENTITY (`scenario_offer.py:176-187`), read and not driven: an entity with no state passes, because the state checks run only when attributes are present.
   Answer it either way: test these with the cycle's readers, or add a named rule that lists the source pickers, with a disposition for each, and narrow the claim to what is tested. The behaviour of these three is older than this branch.
   Carry: R12-SEAM-config-validation

## Merge with main

Merges cleanly: `git merge-tree` exits 0 against 78ae7f5d9a (tree 779b7fc365), and against b669484abf, which was main when the review began. The ledger driver resolves `tests/structure_budgets.json`. On the b669484abf merge, `config_flow_steps`, `assistant`, `guard_pins`, `features_surface`, `structure` and `debug_collect` are green. What main added since was not run.

## Finders' harnesses, base 9f4fa043ef -> head

The file sha1s match the body's.

RESULT #4463 untested_accepted 3 -> 0, options_untested_saved 1 -> 0; control readable_accepted 1 -> 1
RESULT #4465 dup_saved 2 -> 0; control setup_dup_aborted 1 -> 1
RESULT #4504 silent 5 -> 0; control null_control_records 0 -> 0
RESULT #4498 assistant_escape 4 -> 0, assistant_nesting 6 -> 0, envelope 2 -> 0, number 2 -> 0, debugger 1 -> 0; nulls 0 -> 0
RESULT #4506 growth_ratio 9.97 -> 1.09 (the body reads 16.07 at its base; CPU 3.36 s -> 0.0012 s here), null 3.69 -> 2.19
RESULT #4469 entry-keyed buckets 3 at the base. The harness calls the removed signature, so it cannot run at the head. The body's figure of 0 comes from a port outside the tree and is not verified by a run here; the diff does remove all three writers.

## Mutation proof

16 of 16 targeted mutants killed, each in its own copy: identity abort, price read, kept entity, the duplicate inside one assign_entity call, both token log lines, overflow, envelope recursion, surrogate, structured dumps, reason cap, streak reset, the gate set at either solve, and both debugger guards. Null: `guard_pins`, `assistant` and `debug_collect` are green in an unmutated copy, `config_flow_steps` in the head worktree. The 118-mutant table was not re-run.

## Setup combinations, with the null control

Options save, price source (tibber, entity) x other slots (none, all set) x each identity answer (13 slots, plus the price entity under the entity source): with the plant held by another entry, 54 of 54 abort `already_configured`; with it free, 54 of 54 save. The branch's own checks cover reauth, both after-save choices and assign_entity, and pass. 33 envelope texts nested 10 to 600000 deep all return.

## Ratchets, claims, versions

- `structure_budgets.json`: `structure.py` passes at the head and on the merge. Three metrics move, all down: class_excess_loc 16306 -> 16294, max_class_loc 7381 -> 7379, module_excess_loc 21452 -> 21424.
- `features_frozen_budgets.json`: 106187 equals the newline count of `tests/features.py`.
- Mutation ledger: 25 pins deleted, and the old line of each is one the diff removes or edits.
- `ha_floor_names.json`: one name added, AbortFlow; not re-recorded here.
- Architecture score, re-run: dS +0.0000 NULL.
- `env_drift.py --all 9f4fa043ef`: no unclaimed drift over 57 scenarios, no stale fixture. VERSION, manifest, notes and goldens untouched. The card is untouched, and `card_drift.mjs` was not run.
- At the head, green: `config_flow_steps`, `assistant`, `guard_pins`, `features_surface`, `debug_collect`, `worker_deadlines`, `typing_ruler`, `doc_claims`, `structure`. `entities` is green too, on a second run alone; the first was cut at my own 900 s cap while other suites ran.

## Notes

Note: body-stale: the body names b7adcdb326 and merge base d46b45d398; the tip is 9c9b00685e9b1f83ad085cdbfec05ef31bd56132 on 9f4fa043ef, and its structure figures are the older ones.
Carry: R12-SEAM-config-validation

Note: undisclosed-change: 9c9b00685e moves `tools/release/**` between D5 scopes in `dev/audit/config/scopes.json`; the body does not mention it.
Carry: R12-SEAM-config-validation

Note: plan-items: the body leaves D17-s2-02, D10-s1-03, D17-s1-04, D4-s2-02, D4-s2-04 and D12-s3-05 unaddressed and says the plan keeps them; the plan lists them under this group.
Carry: R12-SEAM-config-validation
