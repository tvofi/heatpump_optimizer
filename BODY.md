A what-if made while away with no planned return priced a house without the mold guard. The live plan caps the guard's floor at the configured target; the what-if capped it at the lowered away target. The card's what-if, the degree tiles, the cap tile and the fuse advisor all read that solve.

This is part 1 of R12-CLASS-CLOSE-PRODUCT and builds only its carry marked SEVERITY HIGH. It is stacked on `de410bd70be92c4f931b5cb27d8686361d56e42a` (batch D); this group's own change is the diff against that commit, three files and two pin records. It closes no issue.

**Plan deviation.** The roster starts this group after every group in its `after` list. This part starts before them, by the orchestrator's decision. No other carry of the group is built here.

The rule, in `WhatIfSnapshot.mold_cap_c`: a what-if that asks for no target caps the floor at the configured target, as the live plan does. A card ask is a target, so it is the cap. A degree tile's ask is one degree from the target its solve planned with, 16 °C while away, so its cap is one degree from the configured target. The snapshot already held the uncapped floors; it now holds the two targets the cap needs.

Alternatives and why each lost:

- Cap every what-if at the configured target: a card ask for 18 °C would hold a floor of 21 °C, which the live plan would not after that change.
- Cap at the asked target always: the degree tiles ask for 15 and 17 °C while away, so they would still lose the guard.
- A new field on `OptimizationConfig` beside `away_band`: the solver never reads it, and the card and the tiles still need telling apart.

## Head

`b8a0b43762d3bf97e2e85f3be2602d3f5213dbf1`, measured 2026-12-24. Everything below was measured at `ad0fd1c257a3e658c98e2a98fe5e335d425562d6`; the head adds two mutation pins to it and no code.

## Mutation proof

Failing test first. With the new checks on the unfixed tree, one fails, and only in its away row (live, card cap, card 18, tile down, tile up, cap tile, advisor):

```
FAIL away or home, a what-if holds the live plan's mold floor
  home        [21.0, 21.0, 18.0, 20.0, 22.0, 21.0, 21.0]
  away        [21.0, 16.0, 18.0, 15.0, 17.0, 16.0, 16.0]
  back in 6 h [21.0, 21.0, 18.0, 20.0, 22.0, 21.0, 21.0]
```

The fix's own revert. The command ran the new section of `tests/features_plan.py` alone, cut from that file, because the whole script takes minutes:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:10237 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
```

Seven hand mutants, each `KILLED` with `SURVIVED NULL` first: the card's ask read as a move; a tile's ask read as a target; the sign of a tile's move; no ask capped at the solve's target; the ask ignored; the cap dropped; the background record not handed over.

`mutant_run.py --diff` over the whole change leaves one survivor, `whatif.py:316 LINE_REVERT`, a docstring line.

## Null control

- At home and with a return in 6 hours, the finder's harness reads the same before and after the change.
- With the mold guard off, no what-if made while away holds a mold floor (its own check).
- `snapshot.moved_from_c` is on the #4479 field census's unread list: the live half of a monthly pair asks for no target. The other new field, `configured_c`, is driven by that census and re-solves the half.

## Figures

The finder's harness is `$EXPORT/whatif_mold_away.py`, sha1 `bf8c0c738de164914461e119f501fbdb28e1ae23`, the one file the tip of the ref probe/r12-whatif-mold-away adds (commit `6472094ab76fd2777a10c48c48f55088b8685ecc`). It ran unedited with READERS=1 at both ends. House away, no planned return, 21 °C in, -5 °C out, 70 % humidity:

| reader | live plan | before | after |
|---|---|---|---|
| card: mold floor, °C | 21.0 | 16.0 | 21.0 |
| card: coldest room, °C | 20.76 | 16.0 | 20.76 |
| card: cost over the horizon | 25.36 | 1.01 | 25.36 |
| tile one degree down: coldest room, °C | 20.76 | 16.0 | 19.98 |
| tile one degree up: coldest room, °C | 20.76 | 17.0 | 20.76 |
| fuse advisor 20 A to 16 A: margin, kW | n/a | 9.01 | 6.04 |

The advisor's margin at home is 6.04 kW at both ends. The carry's own numbers (26.77, 1.05 and 8.93 kW) were read on another tree; the defect is the same at this base.

**The tiles' monthly money, which the carry left unverified, was right and does not change**: -35.74 and +35.74 at both ends. It is the difference between two thermostats' bills, not between two plans, and the thermostat reads no floor. The same house billed on a flat schedule gives -35.74 and +35.74 a month for a degree both around 16 °C and around 21 °C, the temperature the guard holds. A new check in `tests/features_plan.py` pins that equality.

Combination matrix: away state (home, away with no return, away with a return) by reader (live plan, card cap, card target, both degree tiles, cap tile, advisor), guard on, and the away row with the guard off. Every row is tested.

Seams of the class, by `git grep -n "min_temp_floors=" -- custom_components`: the live solve, which already caps at the configured target, and `_whatif_solve`, fixed here.

### Gate

`python3 tests/closure.py select --diff de410bd70be92c4f931b5cb27d8686361d56e42a` prints `MODE: SCOPED`. Every script it names ran in a clean worktree at `ad0fd1c257a3e658c98e2a98fe5e335d425562d6`, with `tests/env_drift.py` in drift mode against the stack base in place of `tests/golden.py`. All exit 0 except `tests/entities.py` and `tests/structure.py`, answered under `## Red checks`. No golden drifts from this change and no claim file is touched by it.

## Architecture score

`python3 tools/audit/archscore/score.py --diff de410bd70be92c4f931b5cb27d8686361d56e42a HEAD` prints `Architecture score: dS +0.0000 NULL`. No budget is raised. `tests/structure.py` also reports `module_excess_loc` under its budget; that gain is the base's, not this change's, and is left to batch D to record.

## Unpinned sites

This change's two sites, `whatif.py:305 GUARD_OFF` and `whatif.py:307 RETURN_DEL`, are pinned by `mutation_table.py --pin-killed` with a surviving null control. Every other site the check lists against main is the stack base's and is answered by batch D.

## Red checks

All of these stand on the stack base `de410bd70be92c4f931b5cb27d8686361d56e42a` with this change absent, where I ran both scripts as the control. None names a line of this change, and batch D owns each repair.

- `fast`: `tests/entities.py` fails the same five checks at the base and at the head: the unpinned cap, a stale mark in `optimizer.py`, the committed table's null control, the `features.py` freeze (a span held in `tests/features_model.py` whose home is `tests/features_plan.py`), and the copy rule's null control. Cheaper detector: none is owed here, `tests/entities.py` is it and it already refuses the base.
- `structure`: `tests/structure.py` exits 2 at both, on an improvement of `module_excess_loc` nobody recorded.
- `mutation`: ten stale pins and the base's unpinned sites (1203 at the base, against a cap of 779). This change added two sites and both are pinned, so its own count is the base's. Because the tool refuses a ledger with stale pins, those ten were set aside in a throwaway tree for the pin run; the branch does not touch them.

`prepr.sh` ran scoped at this head and ends rc 1 on three steps, `merged structure`, `ci predict` and `unpinned sites`. It measures against main, so it reads batch D's changes too; each refusal is one of the inherited reds above, and none names a site of this change.

The red history between main and this head was not read here: in this box the body lint prints `skip red-history ... UNCHECKED`.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
