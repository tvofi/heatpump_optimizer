Fix review: merge ed38a597b5ef52e09d081ccb682a052ace4159f8

bus-nonce: 9936e1bc479e14241d22c700a2a85966

pending-ci: gate

This is the verdict of `probe/pre-4849-ed38a597` (f73f1ba511), signed after my own reading of its delta: the merge of main has no hand resolution, and the one commit moves the call and its closure rows and changes no rule. I did not repeat its runs or the earlier rounds on the rest of the change. Two checks are red when I sign: `gate`, while CI on this head is unfinished, and `tests / nightly-status`, which reports the last scheduled run.

Round 7 of #4849, a delta review from 7da062700f7823dfc4240cdeb405b184e7cea888. The delta is one merge of main (9e8d9ab5f87b0ee0675a2e0323313b6158453bba) and one commit, which moves the run of `unsettled_row_self_check()` from `tests/structure.py`'s counting run to one check in `tests/entities.py`.

Main merges cleanly: `git merge-tree --write-tree` of this head against main 9f4fa043ef2479bdf117be9265ed451635d18163 is rc 0, tree 4e7430ca4f8850a88c7679dc11849e6a637c382f. The runs below used the merge with the main before it, 7e94959af0a127d22db05755fe12af788637afbf; between the two, only `tests/closures.json` (4 added lines) changed under `tests/`, `tools/policy/`, `tools/merge/`, `.github/` and `custom_components/`.

## The delta

- The merge of main is the automatic one: its tree equals what `git merge-tree` writes, with `tests/closures.json` resolved by the ledger driver.
- No ratchet rule changed. Merged with the same main, `tests/structure.py` at the two heads differs only in the docstring of `unsettled_row_self_check()` and the removed call.
- The move fixes the red it names. `field_coverage.mjs`, main's own copy, over each head merged with main:

| | 7da062700f | this head |
|---|---|---|
| rc | 1 | 0 |
| `structure.py` censuses refused | 4 | 0 |
| summary | read=58 refused=4 | read=62 refused=0 |

- The moved check is not vacuous. With `line = main_line_commit(base, upstream)` changed to `line = base`, a full `tests/entities.py` run fails it (94 rules driven, 8 broken); unmutated it passes. It also refuses an empty result.
- The check still runs when it should: the `tests/entities.py` closure lists `tests/structure.py`, `tests/structure_budgets.json`, `tests/throwaway_git.py` and `tools/merge/ledger_merge.py`. `tests/closures.json` is main's again.
- The self-check restores the module paths it changes, so later uses of the module in `tests/entities.py` read the real tree.

## Prior items

The recorded_at swaps that blocked 53fb9802fced404dbf612545f7614d020213d5b3 stay killed. `mutants.py`, unchanged, at this head: the control passes 94 checks and 16 of 16 mutants are killed.
Carry: dismissed: resolved and re-run at this head

Note: unpinned-neighbours: still open, as the last verdict left it. This delta touches none of those lines, so four commit or table readings in `unsettled_caps()` can still be swapped with every check green. The head is right in each scenario; only the pin is missing. The scenarios are in `ev/swap_sim.py` of `probe/pre-4849-7da06270`, and each must be red with its swap and green without it. No file under `dev/` on main names the destination group, so whoever records this verdict must add the item to its brief.
Carry: dismissed: the check reads the round 11 roster until main holds round 12, so it refuses R12-LEDGERED-SURVIVORS; sent to dispatch for that brief

Note: root-cause-detectable: the body gives the cause of the red `governance / policy-docs` and its fix, but not the cheaper detector. That is `node tools/policy/field_coverage.mjs`, which reproduces the red locally at 7da062700f. The body should say whether the pre-handoff run is to include it when `tests/structure.py` changes, or refuse that with a reason.
Carry: dismissed: text of this pull request own body, sent to its opener; nothing in the code depends on it

## Evidence

- RESULT `tests/entities.py`, this head merged with main: rc 1, 2 of 3294 checks failed. Both are the #1471 window-reader checks, and both print `no github remote on origin`: my clone's origin was a local path. The same two fail in the mutated run. I did not re-run with a GitHub origin, so CI's run settles them.
- RESULT `tests/entities.py`, same tree, mutated: rc 1, 3 of 3294 failed, the third being the moved check.
- RESULT `tests/structure.py`: rc 0, STRUCTURE RATCHET PASSED, at this head and merged with main. It drives 84 counting rules, against 178 at the last head; the 94 that left are the 94 `tests/entities.py` drives.
- RESULT `tests/structure.py` wall time, merged trees run side by side: 83 s at the last head, 55 s at this one.
- RESULT `throwaway_git.py --check`: rc 0, 0 sites refused.
- The pull request's diff is `tests/structure.py`, `tests/entities.py` and one delivery row: no claim file, `VERSION`, manifest, notes, budget or closure change. The body names this head and carries nothing forward.
- The body's rule, `git grep -n -E 'settled_rows|recorded_at' -- tests/structure.py`, still gives three `settled_rows()` callers, all passing main's line.
- `mutants.py` is an earlier reviewer's. The group names no finder harness.
- Not run: the scoped gate, archscore, `ci_predict.py`, `census.py`, the earlier simulation scripts (the rules they drive are unchanged) and the body's 63 mutants it says it did not re-run.
- The body says this merges only on the owner's approving review (P808). This verdict does not replace that.
