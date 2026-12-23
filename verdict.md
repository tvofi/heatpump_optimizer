Fix review: merge eea0c94c1778ede9c17eb0b462587f6856899944

First round, full scope. The Dependabot arm of `checkPrBody` now asks for an answer to the same reds as the full contract, which is what `defect-root-cause.md` lines 141 to 146 already say. No rule text changes.

pending-ci: gate. Both CI runs at this head (51376254866, 51376252592) were cancelled in `prelude`, so nothing has judged it in the cloud.

## What I checked

- The filter moved into `owedReds` decides as the old inline loop did for the full contract: a readable set goes through `redOwed`; an unreadable one still exempts only the two reporters of main's state, and only while their inputs are untouched. The set is still read only when there is a red to judge.
- The Dependabot arm fills `touched` from the same `reporterInputsTouched(paths, existing)`, so a Dependabot bump of `ci.yml`, `tests.yml`, `governance.yml` or `nightly.yml` still owes the reporter's red when the set cannot be read.
- Clauses 1 to 3 of the contract are untouched.
- One-seam class: `dependencyBumpProblems` has one caller, and `checkPrBody` returned before the filter for that author only. `tools/pr/dependabot_merge.py` reads no reds.

## Evidence

- RESULT mutation proof. The Dependabot block of the acceptance, run alone over this head's `checkPrBody`: rc 0. Over main's (the fix removed): rc 1. Seven mutants: 7 of 7 killed (`ev/block_mutants.txt`). Three are the body's: the raw red list, an empty red list, no touched inputs. Four are mine: an alert no longer owed, an unreadable set owing nothing, an unreadable set owing everything, a required name ignored. The harness `ev/harness/depblock.mjs` is mine, not the finder's.
- RESULT both ends, #4814's own body, commits, paths and head through `policy_lint.mjs --pr-body`: with `tests / nightly-status` red, main ed93672c0413 exits 1 and this head exits 0. With `tests / typing` red as well, both exit 1, and this head names `tests / typing` alone (`ev/cli/`).
- RESULT null control: a clean bump exits 0 at both ends, and the author, commit, path and alert refusals are the same at both.
- RESULT with the live required set instead of a file: `tests / nightly-status` exits 0, `tests / typing` exits 1 (`ev/live_required.txt`).
- RESULT `rules_sync.mjs --check`: ok. `git merge-tree` with #4814's head: exit 0. The branch already contains main ed93672c0413.
- `VERSION`, the manifest, the notes, budgets, goldens, claim files and closures are untouched.
- Not run: the complete `policy_lint.mjs` acceptance, `policy_lint_mutants.mjs`, `field_coverage.mjs --self-test`, `brief_lint.mjs`, `tests/structure.py`, `tests/entities.py`, `prepr.sh`, the gate. The body reports most of them green; I did not confirm that.

## Findings

- A red shard, for example `tests / fast (3.14, 1/3)`, is not matched to the required name `tests / fast (3.14)`, so this arm no longer refuses it (exit 0, `ev/live_required.txt`). The body discloses it, and the full contract has the same gap. `tools/ci/gate.py` judges every shard by name through `shards.owed_fast`, and its self-test rows cover a missing and a skipped shard. Carry: dismissed: `gate`, the required check, refuses the red shard itself
- The comment above the acceptance block still describes the clean arm as "no red" and one control as "a red check"; the new comment just below it states the owed set. Carry: dismissed: wording only, corrected by the next comment

The diff is under the policy tooling, so tvofi's approving review applies if the path is code-owned.
