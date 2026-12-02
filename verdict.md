Fix review: merge 7ec536dbe84306243fe8f75f10960f41099cbf89

bus-nonce: rev4025-1796241081
pending-ci: gate

## Round

First round (no prior verdict on this PR). Reviewed at head 7ec536dbe84306243fe8f75f10960f41099cbf89, from a detached worktree at that head; the PR body's head line names the same SHA. Merge base with origin/main: 5b5d86ff38. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current.

## Evidence

- RESULT: merge with main: `git merge-tree --write-tree origin/main 7ec536dbe8` rc 0, no conflict (ev/merge-tree.txt).
- RESULT: VERSION, the manifest, RELEASE_NOTES.md, tests/golden and dev/governance/roles/ are untouched in the three-dot diff. The diff touches no custom_components/ path, no claim file and no golden fixture, so step 4 has nothing to compare.
- RESULT: unmutated at the head: `node tools/policy/brief_lint.mjs` rc 0; `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --self-test` prints `ci_predict self-test: 0 failed`; `node tools/policy/policy_lint.mjs` rc 0 with `FIXTURE ok: 93 error(s) hold 280 pins across 12 check classes`. This agrees with the body's Figures (ev/base-*.txt).
- RESULT: mutation proof re-run by this reviewer in a second worktree at the head, one mutant at a time with a restore in between (ev/mutants.txt, ev/mutants2.txt):
  - M1 brief_lint drift branch set to `else if (false)`: rc 1, `LEGACY-LISTED-CLEAN VACUOUS`. Killed.
  - M3 `main_line_tip` set to `return tip`: 2 FAIL (the stacked-base tip and the walk). Killed.
  - M4 the `ci_tree_run` update-ref set back to `tip`: 1 FAIL (the call-line pin). Killed.
  - M5 the every-commit clause set to `true`: `FIXTURE VACUOUS: inherited reds`. Killed.
  - M7 the head-carries-fix clause removed: VACUOUS. Killed.
  - M8 the `on.length` guard removed: VACUOUS. Killed.
  - M9 the cmdPrBody filter line removed: VACUOUS (the filter-line pin). Killed.
  - M11 the fail-closed catch made to return an entry: VACUOUS. Killed.
  - M6 the head-red clause `(byCommit.get(head) ?? []).includes(e.check)` removed: survives, rc 0. Equivalent: the head must contain `fixed_by` (M7's clause), so a red at the head is a red on a commit carrying the fix, which the every-commit clause already refuses. The fixture's "red at the head" arm still passes through that clause. No behaviour is lost. See Findings.
  - M10 the 40-hex check on `fixed_by` in readInheritedReds removed: survives. Equivalent in effect: a malformed `fixed_by` fails `git merge-base` in `isAncestor`, so the entry answers nothing (fail-closed either way).
  - The first driver applied M6 and M7 wrongly because IFS='|' split their `||`. Both were re-run with exact patterns in mut2.sh; ev/mutants2.txt holds the diff each one applied.
- RESULT: the red-set seam. CI's `--red` list (pr-contract.yml: completed failures at `commits/$PR_HEAD/check-runs`, excluding pr-contract and gate) and `byCommit.get(head)` (`failingCheckNames` over the same endpoint, excluding the same `OWN_VERDICT_CHECKS`) read the same runs. `inheritedReds` therefore cannot drop a red that `red` holds at the head. The extra code-scan alert names have no registry entry.
- RESULT: carry 4, the legacy list. carry-1644's control changes only from `coordinator.py:10010` to prose naming the line; no figure changes. Removing it from `legacy_control_files.json` is earned by the new barrier: M1 shows the barrier is what refuses it. Under M1, `LEGACY-CONTROL ok` at the head shows each of the 11 remaining members still needs the exemption, which agrees with the body's survey (12 at the base, 1 drift-exposed). I did not re-run the per-member kind breakdown; it is the body's.
- RESULT: the machinery_ratchet figure (`nonproduction_merges 453 <= 430 + band 5` red at main as well) was not re-derived. It is a body figure on a check outside this diff, not a code claim.
- CI: `merge_train.py classify 7ec536dbe8 --pr 4025` printed `WAIT ... pending: gate red: none` on every poll from 19:56Z to 20:27Z (ev/classify.log). There is no red at this head; `gate` is still pending, hence the `pending-ci:` line.
- Finder's harness: none is named. The PR builds carries (the R11-CARRY-PREDICT part 1 governance instruments), each pinned by a committed self-test arm in its own file, and the mutants above drive those arms. Not a finding.
- Forward-carry: both body items route to R11-CARRY-PREDICT; review_packet's carry_audit resolves them on origin/handoff/audit-r11-roster (2 routed, 0 unrouted).

## Findings

- Note: redundant-clause: `inheritedReds`'s head-red clause (`(byCommit.get(head) ?? []).includes(e.check)`) is implied by the head-carries-fix and every-commit clauses, so mutant M6 survives as an equivalent mutant. The body's "each of the five clauses has its null arm" overstates by one: the head arm is held by the every-commit clause. Harmless, as an explicit guard it reads clearly. Carry: dismissed: equivalent mutant; the behaviour is pinned by the every-commit arm and no defect follows
