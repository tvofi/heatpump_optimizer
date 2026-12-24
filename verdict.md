Fix review: merge 7da062700f7823dfc4240cdeb405b184e7cea888
pending-ci: gate

Round 6 of #4849, a delta review of `git diff 53fb9802 7da06270`: one commit, one hunk, 54 added lines, all inside `unsettled_row_self_check()` in `tests/structure.py`. No line of the rule changed. The head contains no merge of main.

## Prior findings

The block at 53fb9802fced404dbf612545f7614d020213d5b3, the branch's `recorded_at` read at the merge base: resolved.

| `mutants.py` of that block, unchanged | 53fb9802 (its evidence) | this head |
|---|---|---|
| null control, no mutation | passes, 91 checks | passes, 94 checks |
| `settled_rows(recorded, base)` | survives | killed, 3 checks |
| `settled_rows(main_recorded, base)` | survives | killed, 1 check |
| the other 14 | killed | killed |

- The class closed is a `recorded_at` read at the merge base instead of main's line. The body's rule, `git grep -n -E 'settled_rows|recorded_at' -- tests/structure.py`, gives three `settled_rows()` callers in `unsettled_caps()`; the base swap of each is killed.
- The fixer is right that the second survivor is not equivalent, and the earlier reviewer's reading was wrong: `cut from merged restore` separates them. `survivor_sim.py` alone does not show it, there or here.
- `survivor_sim.py`, `planted_sim.py`, `stacked_sim.py`, unchanged, and `two_pr_sim.sh` with only its head SHA changed: no growth passes unmutated, and each control gives the verdict it gave before.
Carry: dismissed: resolved at this head

The note stacked-gain: the body now states it, and `stacked_sim.py` still gives rc 0, rc 2, then rc 0 after one `--record`.
Carry: dismissed: stated in the body

## Note

Note: unpinned-neighbours: four other commit or table readings in `unsettled_caps()` can be swapped with all 94 checks green, and each swap lets a pull request's own growth pass its check. The head is right in every scenario; only the pin is missing. My `swaps.py` makes 14 such swaps: 6 killed, 8 survive. `swap_sim.py` drives the survivors:

| surviving swap | scenario | head | swapped |
|---|---|---|---|
| PR-local row measured at `line`, not `base` | S1 lands a row and shrinks it to 140; S2, cut from S1's tip, grows back to 150 | rc 1, `150 > 140 (+10)` | rc 0 (main is red after landing) |
| repair arm measured at `line` | unreadable landing; a landed branch shrank to 130; a branch cut from it grows to 140 | rc 1, `140 > 130 (+10)` | rc 0 |
| repair arm measured at `upstream` | unreadable landing; main grows 10 after the cut; the branch grows 10 | rc 1, `150 > 140 (+10)` | rc 0 |
| `budgets[key] > line_table[key]`, not `base_table[key]` | S1 lifts a landed row's number to 190 without growing; S2, cut from S1's tip, settles it there and grows 40 | rc 1, `190 > 150 (+40)` | rc 0, and the number equals its merge base's, so it is no raise in the table |

The other four:
- `landing_commit(key, line)` changed only the printed reason in my scenarios.
- `--is-ancestor landed line` is equivalent by reading: a landing is on main's first-parent line, so it is in `base` exactly when it is in `line`.
- `settled_rows(main_recorded, upstream)`, `settled_rows(stamp, upstream)` and the `once_settled()` walk to `upstream` changed nothing in my scenarios. I did not prove them equivalent.

Why this is a note: step 12 of the contract limits a later round to its delta, and a delta outside `custom_components/` never widens it. This delta touches none of these lines. The body's "each predicate was mutated" holds for the mutants it lists, not for these. The four scenarios in `swap_sim.py` can be copied into the self-check as they stand. The control to carry: each must be red with its swap and green without it. The destination's brief does not hold this yet; whoever records this verdict must add it.
Carry: R12-LEDGERED-SURVIVORS

## Evidence

- RESULT `unsettled_row_self_check()`: 94 checks, 0 failed.
- RESULT `tests/structure.py` at this head: rc 0, STRUCTURE RATCHET PASSED. Merged with main f9d635d981b8afb2b3c771f0dd48fb6ca77b8244: rc 0, the same.
- RESULT `git merge-tree --write-tree` against that main: rc 0; the ledger driver resolves `tests/closures.json`.
- RESULT `throwaway_git.py --check`: rc 0, 0 sites refused.
- The pull request's diff is `tests/structure.py`, `tests/closures.json` and one delivery row: no claim file, `VERSION`, manifest, notes or budget value. The body names this head and carries nothing forward.
- `swaps.py` and `swap_sim.py` are mine; the other scripts are earlier reviewers'. The group names no finder harness.
- Not run: the gate, `tests/entities.py`, the closure derivation, archscore, `ci_predict.py`, `census.py` (it reads only lines unchanged since its last run) and the body's 63 mutants it says it did not re-run.
- The body says this merges only on the owner's approving review (P808). This verdict does not replace that.
