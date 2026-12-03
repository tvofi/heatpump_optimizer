Fix review: blocked 381bed1abde5d18fa5dccd3831f2b03234e3584d introduced-red: governance / instrument-self-tests step "Show the verdict bus refusing its own fixtures" fails CARRY-LANDED-SENTINEL because the widened group-id shape now reads R10-LIVEx as a group; three sibling group-id readers are still upper-case only

bus-nonce: 60165e14d3aae076497d7050975317f9

## Block

- **The diff introduces a red (fix-review.md step 11; defect-root-cause.md: an `instrument-self-tests` red at the head is the pull request's finding, a block).** `python3 tools/audit/seat/merge_train.py classify 381bed1abde5d18fa5dccd3831f2b03234e3584d --pr 4062` prints `RED ... introduced: 1` / `INTRODUCED Show the verdict bus refusing its own fixtures` (ev/classify.txt). In job 144578190504, `bash tools/audit/seat/bus.sh --self-test` reads `bus self-test: 250 checks, 1 failed`. The failing arm is `FAIL a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)` (ev/bus-selftest-excerpt.log). The cause is this diff. That fixture's premise is that `Carry: R10-LIVEx` "names no group", and that held only under the old upper-case `GROUP_TOK`. At the head, `carry_audit.GROUP_TOK.match('R10-LIVEx')` is True where the old shape gives False, and `seg_dests('Carry: R10-LIVEx')` returns `['R10-LIVEx']` (ev/bus-sentinel-cause.txt). So the dispatch is refused CARRY-MISSING. The fixture needs a sentinel token that is not group-shaped under `roster_lib.GROUP_NAME`, for example one ending in a non-alphanumeric character, plus a check that the token stays prose under the new shape. The body's `## Red checks: none` predates this run. Cheaper detector: `bash tools/audit/seat/bus.sh --self-test` runs locally and reads `carry_audit`. It belongs to the scope a `carry_audit.py` edit selects, and running it before the handoff would have shown the red.
- **class-open: axis group-id readers unenumerated (e.g. tools/audit/seat/plan_page.py `_DELIVERY_TITLE`).** The body says that "`roster_lib.GROUP_NAME` is now the single shape of a group id where prose names one", but it names no rule that enumerates the readers. Its 936-of-936 figure enumerates roster ids, not the code that reads them. A grep of `tools/` for group-shaped regexes finds three more readers in production instruments. They are neither in the diff nor given a disposition in the body, and each still reads only upper-case segments (ev/class-open-siblings.txt):
  - `tools/audit/seat/plan_page.py` `_GROUP_ID`: for the title `R11-SEAM-store-cells: carries` it finds `['R11-SEAM']`, which is not a group, so `group_of_pr` names nothing.
  - `tools/audit/seat/plan_page.py` `_DELIVERY_TITLE`: for the same title it returns `None`, so the `delivered` map misses the merge.
  - `tools/audit/seat/review_strength.py` `GROUP_RE`: on a delivery row naming `R11-SEAM-store-cells` it gives `R11-SEAM`, so the group lookup misses.
  
  `roster_lib.GROUP_NAME` returns the whole id for all three inputs. `R11-CARRY-PREDICT` reads correctly under every reader, which is the null control. These readers are the same defect as carry 7 (194 of 194 round-11 ids at the head under `GROUP_TOK`), seen by a different reader.

## Findings

- Surviving mutant: `tools/plan/replan.py` `ABSORBED_RE` reverted to the old upper-case shape `absorbed into ([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)` survives `python3 -I tools/plan/replan.py --self-test` (`self-test: 0 failed`, ev/mutant-replan-absorbed.txt). Every `absorbed into` fixture uses an upper-case id. The body names this line as part of carry 7, but no arm pins its lower-case reach. An arm with `absorbed into R10-SEAM-low-case` would kill it. Carry: R11-CARRY-PREDICT-P2
- Follow-up: for `bus.sh` CARRY-LANDED-SENTINEL, the replacement token must be checked against `roster_lib.GROUP_NAME` itself, so that a later widening of the shape cannot silently turn the sentinel into a destination again. Carry: R11-CARRY-PREDICT-P2

## Evidence

- Head reviewed: 381bed1abde5d18fa5dccd3831f2b03234e3584d (ev/HEAD.txt). It matches the PR's live head and the body's `## Head`. The base is a5ce51741d5acbdb578cc77242b1d65a3e17c617. `git merge-tree --write-tree origin/main <head>` exits 0: no conflict.
- Role contract: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current. This is the first review round.
- `python3 tools/audit/seat/merge_train.py owed-reds` includes neither `governance / instrument-self-tests` nor `tests / nightly-status`. The `nightly-status` failure is not owed. The instrument-self-tests red blocks under defect-root-cause.md's `instrument-self-tests` clause, through classify's INTRODUCED line, and not as an owed red.
- Carry 7 mutants, each applied to `tools/audit/carry_audit.py` at the head with `python3 -I tools/audit/carry_audit.py --self-test` (ev/mutants-carry7.txt):
  - the old upper-case shape: 2 failed, killed;
  - the O-brief exclusion dropped: 1 failed, killed;
  - `\Z` dropped: 1 failed, killed.
  
  Unmutated: `454 checks, 0 failed` (ev/carry-selftest-head.txt).
- Figures re-taken from the current `origin/handoff/audit-r11-roster`:
  - `GROUP_TOK`: 194 of 194 at the head and 138 of 194 at the base. The body's 192/192 and 136/192 were taken against a roster that has since gained 2 groups; the direction is the same.
  - Dashed roster ids matched by `GROUP_NAME`: 938 of 938. The body's figure is 936.
- Carry 8 and 9 mutants (the `git show` census line deleted; the settle predicate replaced by `true`) and the `prepr.sh --self-test` runs at the head and the base were still running when the block was settled. They were stopped and not read, so the body's 581/4, 572/13, 576 and 585 figures are **not re-derived** here. Partial logs: ev/prepr-selftest-head.txt, ev/prepr-selftest-base.txt, ev/mutant-carry8.txt, ev/mutant-carry9.txt.
- `VERSION`, `custom_components/`, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff.
- No finder's harness is named in the packet. Carry 10's `friction_keys.mjs` figure was not re-run because the block does not turn on it.
