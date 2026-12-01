Fix review: merge ab71824b7e051a5737dcbb9f0a0c0b14090f9601

bus-nonce: c6e0a83f97410b000a9a75bfa96148e5

## Scope

Round 10 of #3933 (prior verdicts on the probe refs; the last, verdict/3933 at 93ce210c1e, blocked only `ci-red` with the code and resolutions judged sound). This round is the delta 93ce210c1e..ab71824b7e (fix-review.md step 12): `ad248a0127` (`ci: pin killed mutants`, one ledger file), `5aaf3e1892` (origin/main `c037279b0b` merged, clean), `ab71824b7e` (`ci: merge main`, origin/main `aab57f4d16`, #3930 among it; only the ledger driver resolved). No production delta of this PR's own widens it: main's `coordinator.py` hunks (#3930, weather/inputs freshness) are disjoint from the PR's `arm_system_identification` / `override_action` hunks, and main touches none of `sysid.py`, `pump_arbiter.py`, `draw_range.py`, `button.py`, `store.py`, `arbiter_record.py`.

## Evidence

- RESULT review_carry: `review_carry.py 93ce210c1e ab71824b7e` prints `CARRY` (ev/review_carry.txt).
- RESULT own-diff: the PR's own three-dot `custom_components/` diff (907 +/- lines) is byte-identical at 93ce210c1e and at this head (ev/own_cc_diff_*.txt, `diff` empty).
- RESULT merges: `git show --remerge-diff 5aaf3e1892` shows no resolution; at `ab71824b7e` only the ledger driver's `tests/structure_budgets.json` (module_excess_loc 21444 + both deltas = 21845) and `tests/closures.json` (set merge) (ev/remerge_*.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main ab71824b7e` exits 0 against origin/main 32a9297869 (ev/merge_tree.txt).
- RESULT structure: `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`, `module_excess_loc 21845 <= 21845` (ev/structure.txt). Re-derived: 21845 - main's 21464 = +381, the body's own growth figure at `dbc34f4a85` (21444 -> 21825).
- RESULT version: `VERSION`, the manifest and `RELEASE_NOTES.md` untouched three-dot (ev/version.txt); claim files untouched and no golden fixture in the diff (ev/claims.txt).
- RESULT mutants (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`, ev/mutants.txt): unmutated `ALL 125 FEATURE CHECKS (surface) PASSED`; `sysid.py:2121` GUARD_OFF (the body's one `## Unpinned sites` entry, pinned by `ad248a0127` to `tests/features_surface.py`) rc=1; `armable`'s `and not probe_missed` dropped (sysid.py:1382) rc=1, `3 of 125 FEATURE CHECKS (surface) FAILED`. File restored, worktree clean.
- RESULT CI: `merge_train.py classify ab71824b7e --pr 3933` exits 4: `APPROVAL-OWED ab71824b7e051a5737dcbb9f0a0c0b14090f9601 1 budget raise(s), first tests/structure_budgets.json: module_excess_loc: 21464 -> 21845 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 2e97faf4c1d2, not this head ab71824b7e05: an approval covers only the commit it was given on` (ev/classify.txt). Judged GREEN per the brief; the only failing check runs at the head are `gate` and `budget-raise-gate`.

## Red checks

- `budget-raise-gate / budget-raise-gate` and `gate` are in `owed-reds` (ev/owed_reds.txt); both are answered in the body's `## Red checks` (red by construction on the raise's owed approval; `gate` a consequence). No other required check is red at this head.

## Findings

- Note: stale-body: the body's `## Head` names `5aaf3e1892` as the latest head and not `ab71824b7e` (the bot's `ci: merge main` of origin/main `aab57f4d16`); its budget figures stop at `dbc34f4a85` (21444 -> 21825), the head's measured row is 21464 -> 21845, the same +381. Carry: dismissed: an automatic main merge that review_carry.py carries; the body's head line is the orchestrator's script's

## Friction

none
