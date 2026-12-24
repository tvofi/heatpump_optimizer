R12-NZONE-LEARNER, part 1 of 2: the learner of the lower floor's share of the heat loss leaves `coordinator.py`, with the numbers it had. No behaviour changes for one zone or two floors. Part 2, which learns any number of zone groups, stacks on this. The design is `design/r12-nzone-learner`; its approving verdict leaves part 1 as it is.

- `zone_learning.py` (new, 80 lines, pure) owns a zone's learned ratio on its configured loss: which zones can be measured, the gates, the step and the bounds.
- `coordinator.py` keeps the freeze question, the replay and the save, as the module functions `_async_learn_splits` and `_apply_split`, over one record `_splits` in place of two attributes. The method and the setter are gone.
- `fabric_learning.py` gets the 6 K and 1 K gates, which both loss learners share, beside the step they guard.
- `tests/harness.py` has three helpers, `lower_split`, `set_lower_split` and `learn_lower`. About 120 lines of `tests/features.py` and a few in four other scripts now go through them. No check was dropped or loosened.
- Two mutation survivors handed to this group are killed: `dd37b134` and `ad24faa5`, both in `sysid._slab_drift_bias_halfwidth`.

Two small differences, neither reachable in a running house: the old learner returned early on a lower-floor temperature of `None`, which `ThermalState` never holds; and a ratio that is not a number now leaves the sample count alone too, where the count used to rise.

The merge with learners-sysid-F had two conflicts by hand: the import lists of `coordinator.py`, where both sides' names stay less `DEFAULT_LOWER_FLOOR_LOSS_RATIO`, and two check sections added at one place in `tests/features_model.py`, both kept. The merge of its repaired head had none.

### Setups (D12)

| Setup | Behaviour | Null control |
|---|---|---|
| Two floors, lower thermometer | Same bits as the base over 180 random intervals | Dropping the dark, 6 K or 1 K gate changes them |
| Two floors without it; one zone; one zone with a stray one | Ratio unchanged, no sample | Dropping the thermometer condition learns |
| Lower or outdoor thermometer unread | Frozen, noted, span not clean | The same interval read: one sample |
| Sunlit interval; failed replay | No sample, span clean | The same interval dark: one sample |
| Heat counter span | Reaches the learner with the span's heat | A span whose gate failed does not |

## Head

`5da34abdfbfb26a9a574146ef233ab577648a3d1`, on batch B `4623d0edbece451292d3d31bd79af3880a78a15b` and learners-sysid-F `4549481ee7ca2b6246b268823419e60d350aef53`, both merged in. One merge base with main, `4230235afbe0edc4e69dd97d00a50e8d09b10683`. To read this group alone: `git diff 4549481ee7ca2b6246b268823419e60d350aef53...HEAD`.

## Mutation proof

Failing test first: on the base, the new section of `tests/features_model.py` ends in `ImportError: cannot import name 'zone_learning'`.

Every unpinned site on the lines this change adds or moves was broken in turn and the section rerun, and all 23 go red. Among them: the freeze, the dark gate, the 6 K and 1 K bounds, the clip, the finite check, the save on the tenth sample.

Two of the 23 are old lines with a new spelling, and the section did not see them at first: `loss_residual_rejected` in the house learner, whose recorded killer is `tests/features.py`, and `lower_floor_loss_learned`, whose recorded killer is `tests/env_drift.py`. One new check pins both: it is green on the head and red with the gate off and with the flag true at zero samples.

## Null control

The learner over random intervals on a real coordinator, run on the base and on this head: the digest of every ratio, count, published parameter and answer is the same in four layouts, `69d203c17510c635` with 45 folds and `68f60ced365aa3df` with none. The digest includes sunlit, mild, oversized and NaN intervals.

## Figures

- `python3 tests/structure.py`: passes at the recorded budgets. This group's own rows fall: `max_class_loc` 7212 to 7122, `class_excess_loc` 16040 to 15986, `module_excess_loc` 21169 to 21093, `seam_cut_total` 408 to 404, `coordinator_attrs` 130 to 129, `coordinator_multiassigned_attrs` 98 to 96, read before the merge with learners-sysid-F.
- `python3 tests/closure.py no-copies`: clean.
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD`: passes; D6's fullest seat, s11, holds 4488 of 4500 units, and s7 3935.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`, the group's sections: 10 of 10.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: 647 ok, 0 failed, as on the base. One pin listens on the integration's logger now, since the gate that writes the record moved to `fabric_learning.py`.
- `PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: 153 ok, 8 failed on macOS, the same 8 on the base and on this head, read before the merge with learners-sysid-F.

## Red checks

- `mutation`: red until `mutation-autofix` pins the new sites.
- Not run on this head: the whole of `tests/features.py`, the other long suites and the architecture score. A cloud run of all three is ordered on this head (`probe/r12-nzone-learner-p1-final`); its result is posted beside the verdict.

## Unpinned sites

The sites above are pinned by `mutation-autofix`. The 20 ledger rows of the retired functions and of the two moved constants are dropped with them.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
