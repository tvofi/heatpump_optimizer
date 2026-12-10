# R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer

Main 84b68dc994 is red on `tests / fast (3.14, 4/4)` (run 48415691644, job 148708005882): `tests/guard_pins.py` `_topology_pins` raised `KeyError: 'Buffer tank: 35 L'`. Cause: #4196 (merge 1d75d73a31) made `render_text_summary` head a buffer the model does not run as a store "System water: <V> L"; the one-zone fixture's buffer is such a buffer, so the pin's literal key no longer exists. Production behaviour is the intended change; this is a stale test pin. Diff: `tests/guard_pins.py` only.

- The "a throttling valve is named with its mode and its slots" pin now looks the tank section up by the heading label it renders (`tank_rows(one_sec, "System water")`), keeping its meaning: the mixing valve is listed under the buffer's section.
- New pin "a buffer run as a store heads Buffer tank, one that is not System water" drives both arms of #4196's `if buf["is_store"]` heading: the fixture as built (not a store → System water, no Buffer tank section) and the same setup with `buffer.is_store` flipped to True (→ Buffer tank, mixing valve under it, no System water section).

## Head

`d4d424e764a4734c0f7ef335f231a0cdc6af336d` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4210.md`. The authored code head is `4ba86c806074b14e71035b2da2b55383ba5c201b`.

`47976162dfe7b562831ac5d9d8c4ba7a2654fa4a` merges origin/main `44bcd60824` into the authored code head `4ba86c806074b14e71035b2da2b55383ba5c201b` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

4ba86c806074b14e71035b2da2b55383ba5c201b (code tip; merge base 2c2d7a2dc317927abbe5e605516b101bfb0b6943, origin/main at 2c2d7a2dc317927abbe5e605516b101bfb0b6943, 2026-12-09T23:36Z).

## Mutation proof

Hand mutants of `custom_components/heatpump_optimizer/topology.py` `render_text_summary`'s tank heading, each run with `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` and restored:
- revert the is_store conditional to the pre-#4196 `t("Heat pump tank" if two_tank else "Buffer tank")`: `FAIL R11-MUTPIN-topology a throttling valve is named with its mode and its slots`, `FAIL R11-MUTPIN-topology a buffer run as a store heads Buffer tank, one that is not System water`, `2 of 576 GUARD PIN CHECKS FAILED`, rc=1.
- `if buf["is_store"]` → `if False` (always System water): `FAIL R11-MUTPIN-topology a buffer run as a store heads Buffer tank, one that is not System water`, `1 of 576 GUARD PIN CHECKS FAILED`, rc=1.

No production line is added or modified, so `tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`.

## Null control

At the merge base (this diff stashed) `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` exits 1 with `KeyError: 'Buffer tank: 35 L'` — main's red reproduced. At the head it exits 0: `ALL 576 GUARD PIN CHECKS PASSED`.

## Figures

- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, guard_pins); each run at the head with `PYTHONPATH=tests/hastub`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED; no budget touched.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

