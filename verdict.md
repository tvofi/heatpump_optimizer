Fix review: merge bcd41aa8cd51c762ee9186345243b0b6ed4bdaed
pending-ci: gate

PR #4809, delta review of the rebuild on wave 2b: `2ac6510a6fa4ad7638102fa55eebd1ab5d1e1192` (prior merge verdict) merged with `batch/r12-w2b` `a19c1343a92f5416c3eb996dfde7bcd195866e54`. Read: the merge's resolution, not the PR's already reviewed code.

## Resolution

Method: `git merge-tree --write-tree 2ac6510a6 a19c1343` against the head's tree, and per file the PR's added and deleted lines before the merge (`ed93672c04..2ac6510a6`) against after it (`a19c1343..bcd41aa8`).

- The head differs from the automatic merge in the five conflicted files only.
- `coordinator.py`: the PR's own line set is identical before and after. `_record_accuracy` passes `owner=self.entry` (PR) and reads through `_live_reader(self)` (wave).
- `price_model.py`: the one changed line is the resolved call. VAT and surcharge come from `EntryConfig.from_mapping(config)` (wave), `currency` and `owner` are forwarded (PR). The PR's old inline parse is gone, so `pull_prices` holds no second reader of either option. Currency and owner are not `EntryConfig` fields: they are arguments from `_fetch_tibber_prices`, through `figure_currency` and `self.entry`.
- `tests/entities.py`: the #4710 stub accepts the two new arguments and still compares every (vat, surcharge) pair with `EntryConfig`; the payload-producer table takes one line from each side.
- `tests/features_surface.py`: both appended sections stay. The wave's calls gained the now required `owner=None`; no assertion changed.
- `tests/features_frozen_budgets.json`: `lines` equals `wc -l tests/features.py` at the head. The dropped span `R11-OWNER-FROST-HOLD` is not a section of `tests/features.py`; it runs in `tests/features_surface.py`.

## Mutants, on the resolved lines

| side | mutant | killed by |
|---|---|---|
| none | comment-only null | survives, as it must |
| PR | `price_model`: currency dropped | features_plan #4502 block, features_cycle |
| PR | `_fetch_tibber_prices`: currency None | features_cycle |
| PR | `_record_accuracy`: owner argument absent | features_surface, features_inputs, features_model |
| wave | `price_model`: the old inline VAT and surcharge parse restored | entities #4710 block |
| wave | `price_model`: surcharge read raw | entities #4710 block, features_plan #4502 block, features_cycle |
| wave | `_record_accuracy`: settlement reader None | features_surface |

The entities and features_plan kills were driven on those blocks extracted from the committed files (`ev/ent.py`, `ev/plan.py`), each green unmutated. `W1-vat-second-reader` in `ev/mutants.txt` equals `EntryConfig` on every probed value, so it is my equivalent mutant, not a survivor; `W1b` replaces it.

Three owner mutants survive the scripts driven: owner dropped in `price_model`, owner None in `_fetch_tibber_prices`, owner None in `_record_accuracy`. Not driven against the whole of `features.py`, `entities.py` or `features_plan.py`.
Note: test-gap: no driven script notices the owner lost between the coordinator and the log latch. The behaviour holds at this head: my probe `ev/latch.py` drives `pull_prices` with one owner over repeated refusals, reads one WARNING per spell, and fails when `price_model` drops the owner. The forwarding predates this merge.
Carry: dismissed: forwarding unchanged by this delta, consequence limited to repeated warnings

## Runs at this head

- `entities.py`: ALL 3286 passed. `features_plan.py`: ALL 377 passed. `features_surface.py`: ALL 868. `features_model.py`: ALL 350. `features_inputs.py`: ALL 183. `features_cycle.py`: ALL 6. `guard_pins.py`: ALL 647. `typing_ruler.py`: source checks passed. `class_ratchet.py`: exit 0.
- `structure.py`: STRUCTURE RATCHET PASSED. `class_excess_loc` 16295, `max_class_loc` 7385, `module_excess_loc` 21450 and `in_function_copies` 8 each equal their recorded budget, and each is below the wave's. The ledger driver's summed figures are therefore the measured ones.
- `features_freeze.py --check`: HOLDS. `closure.py no-copies`: clean. `env_drift.py --claims-only origin/main`: ok.
- `VERSION`, manifest, `RELEASE_NOTES.md` and `tests/golden`: no difference from the wave.
- `git merge-tree` of `origin/main` `d92805c868` with the head: exit 0.
- Not run: `features.py`, the full drift capture, the mutation table, the stress sweep. They are CI's.

## Ancestry

Of the 50 open pull requests, 16 heads are ancestors. #4809's own old head is one. The other 15 (#4895 #4894 #4893 #4891 #4890 #4886 #4878 #4857 #4856 #4853 #4850 #4848 #4842 #4841 #4814) are all ancestors of `a19c1343`, whose content this head keeps: the head's difference from the wave is the PR's own line set plus the resolution above. No other open head came in through the PR side.

## Notes

Note: inherited-red: `ci_predict.py --base a19c1343` predicts `governance / wave-script` refusing `merge-subject-pr 6f7372af7`. That commit is on `origin/main` and in the wave, and not in `2ac6510a6`, so this change did not bring it.
Carry: dismissed: already on main, history cannot be rewritten here

Note: stale-body: the pull request body names head `b779d7ff06` and figures of the earlier tree; it needs this head before the push.
Carry: dismissed: paperwork, refreshed by the push that adopts this head

RESULT resolution_files=5 sides_lost=0
RESULT mutants_killed_pr_side=3 mutants_killed_wave_side=3 owner_survivors=3
RESULT foreign_open_heads_outside_wave=0
