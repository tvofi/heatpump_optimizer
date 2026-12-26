R12-OWNER-INSTALL-REPLAY: one command, `python3 tools/replay/install_replay.py`, replays every install of the register against a previous release (default: the newest tag). An exception to the instrument freeze, by the owner's order.

- `dev/audit/config/bundles.json` gains `described`: seven setups, one per issue number, configuration only, `true` for a mapped entity.
- Each becomes a synthetic house (made-up entities, settled start), passes the options flow's own validators, and runs through `tests/replay.py:run_fixture` on both trees. No second replay path.
- Seven days (plain, away, quiet hours, pump held off, grid fee, power tariff, own solar) at re-planning intervals of 30 and 120 minutes. Figures: plan price, missed hot water, rooms under and over, starts, from the newest plan of the window.
- NOT RUN with the reason: a refused configuration, a replay that raised, a stored key never read, or a solved value other than the stored one. SUSPECT: two houses with identical figures. NO EFFECT: a special day with the plain day's figures.

Limits of what it measures:
- No plant follows the plan; the made-up sensors stay put. The 30 and 120 minute arms end at different instants, so compare trees within one arm, not arms with each other.
- The install with a real bundle (`install-1`) is NOT RUN unless given `--bundle install-1=PATH`; that path was not exercised, no bundle being in the tree.
- A baseline without `plan_rows` (v11.0.0) is NOT RUN.
- The planted control named in the brief (`d12_no_worse/wrapped.py`) was not found in the tree; the self-test plants its own wrapped house.

Observed, not investigated:
- The two combi-tank setups (issue-3225, issue-4001) plan about 105 K·h of hot water below minimum on the plain day, identically on both trees. The synthetic house maps no buffer-tank probe, so this may be the setup rather than the product.
- Quiet silent windows move no figure in any house; the power tariff moves none at the 30 minute interval.

## Head

9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc. The two full runs below were taken at c1f6b25e9475fee31deec37e0177091deb351a13; later commits change a docstring, remove one unused function from the tool, add the entities checks, the closure entry, and a `replay` job step running the self-test (the tool is also added to that job's reach). The head commit after that replaces three absent-as-empty reads in the tool; `--self-test` and `--null --day plain --day grid_fee` (28 rows `same`, 0 `MOVED`, 1 NOT RUN) were re-run at it.

## Mutation proof

- Without the probe's bulk-copy exclusion, `--self-test` failed `a wrongly stored (wrapped) house is refused` and `a misspelt key is refused` (2 of 10).
- A copy of the package with another comfort default reads MOVED (`a change to the package is seen across trees`).

## Null control

`python3 tools/replay/install_replay.py --null`: 98 rows `same`, 0 `MOVED`, 1 NOT RUN (`install-1`). Against v11.2.0: the same counts; `git diff --stat v11.2.0 HEAD -- custom_components` is one changed line.

## Figures

- `python3 tools/replay/install_replay.py --self-test`: ALL 13 install replay checks PASSED.
- `python3 tools/replay/install_replay.py`: 98 same, 0 MOVED, 1 NOT RUN, 5 NO EFFECT lines, 14 SUSPECT lines (issue-4242 sets only pump duty observe, which moves no plan figure against issue-4239).
- `python3 tools/audit/enumerate.py --self-test`: SELF-TEST passed (180 arms).
- `python3 tests/entities.py`: ALL 3404 ENTITY CHECKS PASSED at c66202ba.

## Red checks

none on the pull request yet. Before the handoff the class ratchet `N-silent-zero` refused the body push (54 seams over 52 recorded); the three reads were removed, 51 at the head. `ci_predict` in `prepr.sh` refused an unwired `--self-test`; the `replay` job step answers it.

## Forward-carry

none

## Friction

`gate-scoping.md`: cost: recording one new tools/ file into `tests/entities.py`'s closure ran 60 minutes, exited 1 under the recorder and recorded nothing; the entry was written by hand for CI to re-record. Carry: dismissed: CI closures job re-records it

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
