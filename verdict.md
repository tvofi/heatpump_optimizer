Fix review: merge 7e9b1872065ec69f87e831337e06ea628af5601c
pending-ci: gate

First round of the fix review of R12-GOV-selftest-seat, part 1, against design 20f639408a. Base: main at 638ef80fdb, which the head merges cleanly. Read together with R12-GOV-scan-coverage at fedb7f04fa. The full gate, tests/entities.py and the whole nightly step were not run here.

## Merge order

The ruling (orchestrator, 2026-12-25) holds in the diffs. This branch adds the only `mutant_guard.py --self-test` step; scan-coverage changes no workflow. In the two merged locally there is one such step, `selftest_scope.py static` reads 138 gated steps and 0 problems, and `selftest_wiring.py --check` names nothing.

## Measured

| check | base 638ef80fdb | head |
|---|---|---|
| finder's `unseen_selftests.py` (sha1 1cc1c496) | 5 | 0 |
| finder's `step_errexit.py` (sha1 ede729e8), blind controls | 4 of 4 | 2 of 4, the two that do not test the wrapper |
| `r12_unread_flags.py` (the fixer's), options with no effect | 5 open, 39 known | 0 open, 39 known |
| `r12_refusal_reach.py` (the fixer's) | not re-run | inherited_red.py: 2 sites, 0 surviving; rc 0 with ci_priority.py |

- My mutants, each in its own clone, all red: either new list taken out of the exit of `selftest_wiring.py`; `grace_hours` not passed on; `-e` and `pipefail` dropped from the untraced wrapper; the old masked comparison in `mutant_run.py`; exit 0 in either driver; one stale anchor put back; `--repo` passed again by `state_docs.py`. Null, a comment only: green.
- `r10_roster_sync_mutants.py` run whole: 29 plants, none bad, tree restored. The deep-link plants were not run; its anchor check passes (614 checks).
- The self-tests of all changed tools pass, `selftest_scope_mutants.sh` refuses every mutant, the structure ratchet passes, and the architecture score is dS +0.0000.
- No budget is raised: `inherited_excess_loc` goes 811 to 810. Versions, notes, claim files and policy files are untouched.
- The departures the body lists are sound. Not wiring the two scripts that have no self-test mode is right, because the word ran nothing in them.

## Findings

1. Note: check-cost: `selftest_wiring.py --check` took 0.10 s at the base and 44 s here (48 s in a second reading), on a 4-core box. The body gives seconds for the new steps and not for this one. `controls()` calls `loads()` for each control and each file, and each call parses the file and walks its tree again: 4451 parses. Parse each file once, or skip a file whose text does not hold the control's stem. The result is right, so this does not block.
   Carry: R12-GOV-selftest-seat
2. Note: conflict-unnamed: against scan-coverage, `git merge-tree` conflicts in three files: `r10_deeplink_mutants.py` and `r10_roster_sync_mutants.py`, which both designs name, and `dev/audit/harnesses/r10_seat_selftests_mutants.py`, which neither design nor body names. Both branches add a refusal of an unknown name at the same line. The second to merge keeps one, the `mutant_guard.select` call.
   Carry: R12-GOV-scan-coverage
