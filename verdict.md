Fix review: merge 8a9f83efdd1415897ed42241f66e2bb544e3edbd

pending-ci: gate

Read against batch B 4623d0edbe48, which this head contains, and the approved design. The change was read whole at a working snapshot (5b3c2b82cd24, on batch B f452357c7f); what the head adds to that was then read as a delta.

## The delta since the snapshot

- The merge of batch B at 4623d0ed. This branch's own changed lines are the same against either tip of batch B, but for the three lines below.
- Three scripts' closures gain `silent_mode.py`, with two of their recordings.
- Two comments are back that say why the wood tank's figures are reset before its block and why refused heat is booked.

## The merges with batches A and B

- Seven files were resolved by hand. Both sides are kept: compared by the first line of each section and check, none of batch B's is missing in the six feature scripts compared.
- The one new line of behaviour refuses a whole house meter where any group's circuit goes around the valve. With no groups stored it is the old rule, and its test moves the flag through every group.

## Measured, at the snapshot

- **Houses without groups** (`ev/parity.py`): 900 installs and random houses over single zone and two floors, every valve layout and two tanks; batch, trajectory and lone step. All 900 have the same bits as batch B.
- **Houses with groups** (`ev/groups.py`): 240 layouts. The house balance closes to 5.3e-13 kWh and the tank's to 5.1e-15. A lone step equals its batch row in all 240, nothing falls below its envelope, and shorter steps converge in every layout driven.

At the head: `tests/closure.py no-copies` and `tests/structure.py` pass. The three structure budgets it moves go down.

## Notes

- Note: the body is written for 11c74a8bf61c. Its `## Head`, its stacking line and the "at the head" figures are to name this head and batch B. Carry: dismissed: paperwork, owed when the pull request opens
- Note: `presets.derive_zone_groups` is not built, and the body calls that pending confirmation. Nothing calls it before the editor exists. Carry: dismissed: the body gives it to R12-NZONE-CONFIG-FLOW, the caller
- Note: not run by me: the whole suites, the mutation sites and the memory and time figures. Carry: dismissed: owed by batch C's cloud test, see `pending-ci`
