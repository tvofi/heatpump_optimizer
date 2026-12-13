`tools/pr/prepr.sh --self-test`'s body_push block failed four checks in `governance / instrument-self-tests` (job 151021816769 on #4240), each beside `fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'`. Cause: the 6d fixture's `origin/main` is the host checkout plus the copied predictor, and body_push's real `review_packet.py handoff` runs `tests/structure.py` on each zz-lint head merged with it (`structure_at_merge`). CI's checkout `ab8a7ce20167` (#4240's head `4d1ad069` merged into main `5c7dbfa9`) reads `FAIL class_excess_loc 16782 > 16779 (+3)`. So the packet refused with its `structure:` arm (rc 1), body_push refused, and `handoff-body/zz-lint` was never created. The fixture inherited the host tree's ratchet verdict. The fix is in the fixture: its `origin/main` commit (`pfork`) breaches its own copy of `tests/structure_budgets.json` (`class_excess_loc` 0) and re-records it with `--allow-regression` inside the throwaway clone. Every host therefore takes the over-budget path, and the real packet's structure arm passes on the merged tree. No assertion changed, the real packer still runs in the null control, and no tracked budget moves.

Evidence chain (commands run in `$S` = a scratch directory, each a `git clone --no-local` with no `merge.*` drivers configured):
- `gh api repos/tvofi/heatpump_optimizer/actions/jobs/151021816769/logs`: the checkout line `HEAD is now at ab8a7ce201 Merge 4d1ad069... into 5c7dbfa9...`. The 4 FAIL lines are the only body pushes using the real packer and real carry_audit. The stub-packer arms (`pk1`, `pk3`, the latter with the real carry_audit) pass, so the real `review_packet.py handoff` is the one returning 1.
- `git archive ab8a7ce201 | tar -x -C $D; cd $D; python3 tests/structure.py`: rc 1, `FAIL class_excess_loc 16782 > 16779 (+3)`. The same command at main `3a96a018`: rc 0, `STRUCTURE RATCHET PASSED`.
- `review_packet.structure_at_merge("origin/main","HEAD")` in a clone at `ab8a7ce201` with a `pnull`-shaped commit: the ratchet's refusal text before the re-record, `None` after it.

Darwin's failure at main (the brief) was not reproduced from this seat. The same arm refuses wherever the host's `tests/structure.py` refuses, and the planted breach makes the fixture independent of that verdict on any host.

Alternatives: stubbing `HPO_HANDOFF_PACKER` for the null-control pushes lost to this fix, because it would drop the only run of the real packer in the block. A `review_packet.py` option to skip its structure arm lost because it adds a production knob only a fixture needs.

## Head

`0d5a2f3556d9e6467cd614480b2c25450a83013a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4277.md`. The authored code head is `2a20effbc8ee89d4488443a28ee806dc612f6c7d`.

`43307d2892387225c16804e80cff20abf1ca4dfa` merges origin/main `72445a43ec` into the authored code head `2a20effbc8ee89d4488443a28ee806dc612f6c7d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`2a20effbc8ee89d4488443a28ee806dc612f6c7d`, on origin/main `3a96a0182ae717f38b73eef2bdaf41647175c013` (main had not moved from the dispatched base), measured 2026-12-13 UTC.

## Mutation proof

The diff adds only shell lines, which `mutant_run.py --diff` does not draw (`.py` added lines only), so both added fixture lines are mutated by hand, each in its own `git clone --no-local` of the head with the line deleted. Command: `bash tools/pr/prepr.sh --self-test`.
- M1, the `tests/structure.py --record --allow-regression=...` line deleted: `604 passed, 4 failed`, rc 2. The four FAIL lines are exactly the brief's: "and pushes a body the lint passes (null control: the same body without the session link)", "and that body's commit names the handoff head it describes in a Code: trailer (V147)", "and refuses a body whose carry its group does not hold, naming it and pushing nothing (CARRY 11)", "and pushes, saying so, when the roster cannot be read (rc 3 is never a refusal)". This host's tree is in budget (structure.py rc 0 at main), so the red is the planted breach, now forced on every host.
- M2, the plant line (`class_excess_loc` 0) deleted: `607 passed, 1 failed`, rc 2. The FAIL is "the fixture's origin/main is cut from a breached budget table, so its re-record runs on every host (the body_push block's precondition)".

## Null control

- Unchanged fixture on CI's own tree (`$S/red`, `ab8a7ce201`): the block's four FAILs and the three `fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'` lines, the CI log's exact pattern.
- The fix on the same tree (`$S/green`, `ab8a7ce201` plus this diff's `prepr.sh`): all ten body_push checks from the session-link arm through "refuses a body pushed from a checkout that is not the head at handoff/<topic>" read `ok`. Both runs were stopped after the block, since the rest is #4240's tree.
- Unchanged fixture at main `3a96a018`: `607 passed, 0 failed`. An in-budget host never reached the refusing arm, which is why only an over-budget checkout (a PR merge ref) read red.
- The head (`$S/head`): `608 passed, 0 failed`, rc 0. The one added check is the precondition.

## Figures

- self-test counts: `bash tools/pr/prepr.sh --self-test` in each clone named above, its final `N passed, M failed` line: main 607/0, head 608/0, M1 604/4, M2 607/1.
- CI tree ratchet: `python3 tests/structure.py` in a `git archive ab8a7ce20167978ebfe286e569071f9e9b19a1cb` export: `FAIL class_excess_loc 16782 > 16779 (+3)`.
- scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 0 script(s) run, 41 scoped out`, changed file `tools/pr/prepr.sh`.
- `python3 tests/structure.py` at the head: rc 0.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- `python3 vacuous_probe.py --repo . --head HEAD --base <merge-base>` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s)`.
- Root cause, state (d) of defect-root-cause.md: the fixture was sound while every host it ran on passed the ratchet, and that precondition changed underneath it once a pull request's merge ref ran over a budget. The countermeasure makes the fixture force the precondition's opposite on every host, so the arm cannot depend on the host again. No separate detector is built: the self-test itself is the cheapest place this shows, and it now reads the same on every host.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

