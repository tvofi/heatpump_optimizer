The nightly stable arm refused the typing lock as soon as a newer Home Assistant was released. It now prints a notice for 72 hours, counted from the oldest stable release newer than the pin, and refuses after that. If neither PyPI nor the image gives a time it warns and passes.

Also in this change:
- Decision 0011 gets an amendment naming three classes of automated pull request that `hpo-approver` may approve and merge through `gate`; `CLAUDE.md` gets one line for it.
- Dependabot waits 3 days before proposing a release in `/tests` and `/tests/pwlane`, and no longer moves `homeassistant`.
- `tests/requirements-build.txt` becomes code-owned by `@tvofi`.

This is the first of two pull requests. The second (`ha-typing-bump.yml` and `tools/ci/ha_typing_bump.py`, the class 3 the amendment names) follows and stands on this one. Merge both on the same day, this one first: between the two nothing moves the `homeassistant` pin, and the nightly goes red 72 hours after the next release.

`CLAUDE.md`, decision 0011 and `CODEOWNERS` are policy or code-owned paths: the merge needs the owner's approving review.

The notes under Forward-carry come from the review verdicts `review-r13-ha-deps-3` (which passed `b1b9164b`) and `-4` (on the second pull request's head). The open ones concern files this diff does not hold and go to the group `R13-HA-DEPS`.

## Head

`f197fdfd2b6169f03e2c85917d686f78f5131f7b`: `b1b9164b92287970e9893061f45876520b3d63c3` (reviewed: merge) with `origin/main` `d04c3bef186f3f4df0bc8d4eead12773a32b869c` merged once, no conflicts. `git diff` of the branch's own added and removed lines is identical before and after the merge (`git range-diff`: every commit `=`).

Measured at this head, on a Linux box:
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` printed `MODE: FULL`; one script failed, `tests/stress.py`, on one scenario's CPU time (`summer/1z/space/valve`, over its own budget factor). Run again alone it passed every check. The diff touches nothing under `custom_components/`.
- `node tools/policy/policy_lint.mjs --budgets`: rc 0.
- `python3 tests/structure.py`: rc 0.
- `node tools/policy/brief_lint.mjs`: rc 0.

The red history of the branch's commits was not read on this box.

## Approval

Not yet given. `CLAUDE.md` and decision 0011 change what a seat may do, so the owner's approving review on this pull request is required before the merge. The amendment's text is as reviewed at `b1b9164b`.

## Mutation proof

The block's `R.check` in `tests/entities.py` (`a typing pin behind the latest stable Home Assistant warns during the 72h grace window, ...`) was run by itself: its statements cut out of the file unchanged, with a stub `R`. Each mutant below printed `FAIL` for that check, rc 1:

| mutant | what moved |
|---|---|
| age from the newest release past the pin (`min(times)` to `max(times)`) | `superseded` became `grace` |
| `age_h <= grace_hours * 100` | `73h`, `fallback_73h`, `superseded` became `grace`; command exits `[0, 0]` |
| no time readable returns `grace` | `both_unreadable` became `grace` |
| `--grace-hours 72` removed from `nightly-ha/action.yml` | only the run-line text pin catches it |
| `image_created` fallback removed | `fallback_73h`, `fallback_1h` became `unread` |

`/tests/requirements-build.txt` removed from `CODEOWNERS`: `python3 tools/pr/dependabot_merge.py --self-test` printed `FAIL  the tree's CODEOWNERS owns workflows and requirements-build.txt, not other pip locks`, 1 failure.

## Null control

The same harness on this head: the check prints `ok`, rc 0, and the self-test reports 0 failures. With `tests/typing_ruler.py` and `nightly-ha/action.yml` taken from `d04c3bef`, the block ends `TypeError: stable_pin_status() got an unexpected keyword argument 'grace_hours'`, rc 1.

## Figures

none

## Red checks

none

## Forward-carry

- G1, a pin nothing requires passes every condition (second pull request; the fourth review found it repaired at `fb51262c`). Carry: dismissed: repaired on the second pull request's head
- `check_scopes` units of dimension D5 over the cap (`tools/audit/check_scopes.py`; main is over on its own, this change adds 3 units to one seat). Carry: dismissed: the overrun is main's own and needs a re-cut of the audit scopes
- Fourth review N1, code in `check` can save caches for `main` (second pull request's workflow). Carry: R13-HA-DEPS
- Fourth review O1 and O2, what `check` can report and the 6 hour wait for Home Assistant itself (second pull request). Carry: R13-HA-DEPS
- Fourth review N2, decision 0011 does not name the switch `HA_TYPING_AUTOMERGE` (one line in the decision, with the second pull request). Carry: R13-HA-DEPS
- Fourth review N3, one guard line survives its mutant (second pull request's workflow). Carry: dismissed: a redundant guard whose loss pushes nothing

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
