Fix review: merge e45f735d36fc095ebfae5601c12d128e686007ac

bus-nonce: d35db40c99555c1d5a9fd6491ae92437

## Summary

Round 1 (full review, first verdict for #4347). Head e45f735d36fc095ebfae5601c12d128e686007ac; merge base 88f91c73b84722dd7296e08ee3b7695c35e15279. The production diff is `config_flow.py` alone: `_entity_of` puts a device class only on `_DEVICE_CLASS_DOMAINS`, gives other domains a second filter with no class, and 16 role-slot rows take `topology.ASSIGNABLE_KEYS`.

## Evidence

- RESULT classify: `GREEN e45f735d36fc095ebfae5601c12d128e686007ac pending: none red: none`, rc=0 (`ev/classify.txt`). Cloud CI ref ciproxy/4347-e45f735d is at head=e45f735d…, `VERDICT: PASS` (`ev/ciproxy.txt`). The packet's `nightly-ha`/`nightly-status` reds are not in classify's red set, so no answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (`ev/merge_tree.txt`).
- RESULT killing check at head: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` printed `ALL 1027 checks PASSED`, rc=0 (`ev/cfs_head.txt`). The 1027 matches the body's figure at 592fa960.
- RESULT reviewer mutants, all built by this reviewer and run against `config_flow_steps.py` (`ev/mutants.txt`, `ev/mut_*.log`):
  - guard_off (`if device_class is not None and classed:` -> `if False:`): KILLED, failing "a device class narrows exactly the domains that can carry one".
  - drop_number (`number` removed from `_DEVICE_CLASS_DOMAINS`): KILLED, same check.
  - drop_second (second unnarrowed filter dropped): KILLED, failing "every slot picker offers exactly the slot's domains" plus the split check.
  - revert_indoor and revert_switch (each row reverted to its base text): KILLED, each failing the census and naming its slot.
  - classed_only (`classed or plain` -> `classed`): KILLED.
  Each kill fails for the reason the fix states.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (17 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT null control: reverting a row (revert_indoor, revert_switch) reddens the census, so the census cannot pass with the fix reverted. I did not re-run the body's base-side null control (the head test at 2f8bf998); the CI mutation lane is green.
- RESULT D12: the change reaches pickers only. The census runs over `d12_installs()`, 5 explicit setups and a bare entry, and asserts that every `ASSIGNABLE_KEYS` slot was rendered. The body's matrix rows (single source, hybrid, wood, two tanks, valve on/off, bare, two-zone) are driven by the test.
- RESULT actuator: the heat-pump switch picker widens to `input_boolean`/`climate`. The write path already routes by the entity's own domain (`pump_arbiter.py` `on_off_service`, #1526), so no new write path is added and step 16 does not apply.
- RESULT VERSION, manifest and RELEASE_NOTES are untouched in the three-dot diff. `claims-for: 10.4.16` equals VERSION. `STRUCTURE RATCHET PASSED` at head (`ev/misc.txt`); the `module_excess_loc` budget drops 21508 -> 21503 and does not rise.
- RESULT figures not re-derived by me: "16 of 32 mismatched", "45 leaves moved" and env_drift `NO UNCLAIMED DRIFT: 57` are taken from the body and CI. A local `tests/golden.py` hit the 200 s timeout twice (`ev/golden_head.txt`, rc=124). CI's golden/env-matrix lanes are green at this head.
- RESULT governance roles diff since the merge base is empty, so this contract is current.

## Findings

- Residual: removing `climate` from the rooms row's domains (`_entity_of(["sensor"], "temperature", multiple=True)`) survives `config_flow_steps.py` (ALL 1027 PASSED, `ev/mut_rooms_sensor_only.log`). The census reads only `ASSIGNABLE_KEYS` slots, so only golden `config_flow` would pin this row, and I could not confirm the kill locally inside the timeout. The PR claims only that this row is behaviour-preserving, and its own LINE_REVERT is killed. Carry: dismissed: outside the PR's claimed mutants; the row's filter is pinned by golden config_flow, which CI runs green at this head
