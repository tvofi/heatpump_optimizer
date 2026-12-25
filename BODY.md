The graders now read the scope they name and refuse what they could not read or prove. This is part p2 of two of R12-GOV-scan-coverage (design 93919064ff). It is stacked on p1 at fedb7f04fae3213cbeea0944badaad4ff467c5d8, whose instruments these graders run, and merges after it.

- `mutant_guard.py --check` runs in `wave-script`, on every run. Closes #4635 and closes #4636
- `fold_ledger.py check` runs the offline `--self-test` of every program under `dev/audit/` that a `detector` field cites, and refuses `UNCONTROLLED` unless a planted defect is found and the null finds none. Closes #4633
- `fold_ledger.py check` refuses a status that disagrees with its fields: `open` with a detector, `detector` without one, `barriered` without a barrier, an undefined status. Closes #4560
- `harness_headers.py` looks for the live marker in `dev/audit/harnesses` too, and the marker is a line, not a word in prose. The executed set is the same nine harnesses. Closes #4632
- `harness_headers.py` reads pins and numeric imports inside module-level `try`, `if` and `with`; a tree without `.git` says which two refusals it skips; a linked worktree's `.git` file is planted.
- `check_scopes.py --warn-cap` runs in `wave-script`, on every run: only the `ledger.max_units` cap warns, because separate pull requests can each add to it; every other refusal is red. Closes #4639

#4639 as filed was not reproduced at the round's baseline: the live check exited 0 with 0 unclassified. The missing CI step was real, and is what this adds. The warning does not name the merge that spent the cap: the cap is a state, and a push run can be cancelled. One refusal can still pass on two pull requests and fail after both merge: an exclusion or `static` entry matches nothing once each has deleted part of what it matched. That is rare and one line repairs it.

Decision 0013 lets `wave-script` run no unowned program of the pull request before its graders. The two steps therefore stand at its end, after the base's graders, and `mutant_guard.py` gets a code owner. The design's review suggested the start of the job; that would have broken the decision.

**Left out: the frontier harness's CPU grade (design 2.11).** The code is ready on `handoff-wip/gov-scan-coverage-frontier`. The design records the lowest ratio read on the CI runner and on an arm64 Mac, and neither was available to this seat; the readings of one Linux box are below. No issue depends on it.

## Head

e183b398607836c465d61c6213a35104054e0928

## Approval

n/a: this change edits no policy file. The lint sees the policy files of the unmerged batch this branch is stacked on (99585f95dd); they are approved where that batch merges.

## Mutation proof

By hand, each restored afterwards:

| mutation | red |
|---|---|
| the harness glob, the recursion or the line marker removed from either reader in `harness_headers.py` | the planted marked harness, or the prose mention |
| a `try`, `if`, `with` or `importlib` arm removed from the pin walk | the case planted for it |
| `uncontrolled` gutted, or its rc, planted, null or timeout test removed | the stub for that case |
| any one of the four status rules removed | its planted entry |
| `--warn-cap` silences more than the cap | a second defect in an over-cap dimension still exits 1 |
| the undecodable-file refusal removed from `blob_units` | the planted bad file |

## Null control

A working stub detector and the committed register give no violation; the prose mention of the marker is not discovered; pins and import in one `try` body pass; without the switch an over-cap seat exits 1 as before.

## Figures

- `python3 -I tools/audit/fold_ledger.py check`: 0 violations at the head. On the register before p1 it names `pulse_replay.py` and the three classes whose status was wrong.
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --warn-cap`: rc 0 with one warning, D5 s8. Without the switch: rc 1 on the same line.
- `python3 dev/audit/harnesses/mutant_guard.py --check`: 0 defects.
- `python3 tests/harness_headers.py`: all checks passed.
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: gap 0.
- Frontier ratio, three readings on one shared Linux box (`handoff-wip/gov-scan-coverage-frontier`): 24.48, 21.69, 20.23. `NDRAW` 32 for 16: 46.84, refused at 1.5 times the lowest.

## Red checks

- `python3 tools/audit/check_scopes.py --repo .`, D5 s8 over its cap by 10 units: red at 99585f95dd without this diff. In CI it is the new step's warning.

## Forward-carry

- dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: the ratio needs one reading on the CI runner and one on an arm64 Mac, taken with the WIP commit's `harness_headers.py`; record the lowest, and stop if the highest is 1.5 times the lowest or more. Carry: dismissed: a question to the orchestrator on this group, because the carry audit still reads the round-11 roster
- dev/audit/harnesses/r10_slot_floor_twins.py: prints `disagreeing_probes=10` from an `AttributeError` in its `_observe`, before and after its pin repair. Carry: dismissed: sent to R12-GOV-selftest-seat through the orchestrator, because the carry audit still reads the round-11 roster

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
