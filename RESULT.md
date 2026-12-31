Fix review: merge 22d999276556354638078380f8edbd40afd321ca

First review of this head. The three sentences say what the owner approved, no other policy file contradicts them, and no check goes red that main does not show. Two wording ambiguities and one unticked box are notes; none blocks.

## 1. The diff and the seats it binds

- Three files, +10 -6, no code. The diff is byte-identical to `proposed-wording.diff` on `handoff/r12-single-source`.
- **Fixer** (`fixer.md` step 17): can follow it. Either read the deciding place, or name the check that compares the two. `fix-review.md` step 15 already enforces step 17 on added lines, so it needs no edit.
- **Finder** (`D7.md` step 8): can follow it. "By a command" is satisfiable: the study's `twice.py` lists the literal pairs. The per-question half has no command; `COMMON.md` ("where your brief names none, write and commit one") then makes the finder commit the question list as its enumerator.
- **Planner** (`architect-planner.md` step 1): can follow it, with note 1.

**A case the old text let through and the new one catches.** Nine defaults of `OptimizationConfig` (`optimizer.py:2646-2674`) are typed again beside `const.py`: 21.0, 19.0, 23.0, 21.0, 19.5, 7, 22, 1.0, 5.0. Read again at this head, all nine agree, and a search of `tests/` found no comparison of them. Old step 8 asked only to "report disagreements", so nothing was reportable. New step 8 asks for "each agreeing pair no check compares".

**Two more cases re-taken at this head:**
- The card's day-comfort slider stops at 24 (`heatpump-optimizer-card.js:18138`); `const.py:1502` and `services.yaml` say 26. Bounds and the card are now named in step 8; before, neither was.
- The study's `next_sensor.py` prints output identical to its stored `next_sensor.txt`: three different first answers for an empty setup. This is different code answering one question, which the old title "Duplicated shapes" did not name.

**A correct design it would wrongly refuse.** None under step 17 read as a whole. Tried:
- Service-form bounds, which YAML cannot import: allowed, because the test at `tests/features_surface.py:6187` compares them.
- Two simulators of one model kept for speed: allowed with a parity check.
- Two rankings that answer different questions: not one ranking.

Two over-literal readings would refuse a correct design; they are notes 1 and 2.

## 2. Other policy

- `CLAUDE.md`, `COMMON.md`, `fix-review.md`, decision 0015: nothing contradicts the new text. 0015 groups findings by owning seam, which the planner's sentence leaves alone.
- `D11.md` (one mandate in two files is a finding while they agree) and decision 0003 (import, or byte-compare) say the same for narrower sets.
- `D7.md`'s citation is right: the sentence is a bullet of `fixer.md` step 17. The step numbers other files cite (`D7.md` step 9, `fixer.md` step 17) did not move.
- No live policy text quotes a replaced sentence.

## 3. Checks, head against main dced06452baa

| check | head | main |
|---|---|---|
| `policy_lint.mjs` | 0 errors, 58 files | same |
| `policy_lint.mjs --budgets` | rc 0 | rc 0 |
| `rules_sync.mjs --check` | ok | ok |
| `tests/entities.py` | ALL 3530 ENTITY CHECKS PASSED rc=0 | ALL 3533 ENTITY CHECKS PASSED rc=0 |

The three extra checks on main are its own: `tests/entities.py` changed there after this branch's base, and this diff does not touch it.

No cap raised: the budget file is not in the diff. `fixer.md` 313 of 315 lines, 5193 of 5216 tokens; `architect-planner.md` 89 of 89, 1325 of 1325; `D7.md` 38 of 45, 556 of 607.

## 4. Body and merge

- `policy_lint.mjs --pr-body` on BODY.md: one error, the unticked licence box. On a copy with only that box ticked, at this head: 0 errors. The red history was not read here.
- `git merge-tree` with main 0d0f03a973b7: no conflict. On the tree merged with dced06452baa: lint 0 errors, budgets rc 0, rules sync ok.

## Notes

Note 1: wording: the planner's "a fact with two owners is a finding" lacks step 17's way out, a named check that compares the two. Read alone, it makes the compared service-form bounds a finding. Step 17 settles it, but this file does not cite it there, and it has no token left under its cap.
Carry: dismissed: the owner approved this exact sentence and step 17 governs

Note 2: wording: "on every run" can be read as every gate run. The gate is scoped, so `tests/features_surface.py`, the pattern to copy, is skipped when a diff does not reach it. The workable reading is every run of that check; reviewers should use it.
Carry: dismissed: the workable reading is stated here and wording was approved

Note 3: paperwork: whoever opens the pull request must tick the licence box in BODY.md.
Carry: dismissed: the opener certifies the licence at submission

## Not applicable or not done

- Mutation proof, finder harness at both ends, claim files, visual check: the diff has no code, fixture or view.
- That no test compares the nine defaults rests on a search, not on a mutation run.
- The full gate was not re-run. No pull request exists, so there are no CI runs to read.
