# RCA: recurring friction `gate-scoping.md` (#4792)

Date: 2026-12-25. Key: `.claude/rules/gate-scoping.md` (source `dev/governance/rules/gate-scoping.md`).
Window: `v10.4.22..771c3df737`, 138 merged pull requests, 10 release cycles.
Entries: `dev/audit/rca/r12-friction-keys/entries.txt`.

## 1. The count

`node tools/policy/policy_lint.mjs --stats --since v10.4.22` reads the key at 6 pull requests and 11
entries. Read one by one:

| theme | entries | pull requests |
|---|---|---|
| A. The body discloses that `prepr.sh` ran scoped, as ruled on 2026-11-15 | 5 | #4333 (3), #4359, #4791 |
| B. `derive_closures.sh --single tests/entities.py` did not finish on a seat | 3 | #4336 (2), #4784 |
| C. Single causes: the coverage lane's projected worst (#4332), a container's commit-signing helper (#4336), a failed `--single` run that keeps no output (#4359) | 3 | 3 |

## 2. Cause

- **A is no friction.** The rule was followed and nothing went wrong. The seats use the section to say so,
  and each of the five dismisses itself in its own line.
- **B is one mechanism.** #4336 ran the command for 33 min and was stopped by a 30-minute task limit;
  #4784 ran it for 30 min and lost its gate lease. CI last recorded that script at 1882.2 s
  (`tests/closures_recorded/tests/entities.py.json`), above the 1800 s a lease holds. It is the only script
  recorded above it, and tracing makes a run longer. `prepr.sh` and `ci_predict.py` (`repairs`) print the
  command for every under-scoped script, this one included, and `closures-autofix` did the work in both.

## 3. Process state

A: none. B: **(d)**. The remedy was sound while each script fitted a lease; `tests/entities.py` outgrew it.

## 4. Cost test, per release cycle

- B: 33 + 30 min over 10 cycles, 6.3 min a cycle. Leaving `tests/entities.py` out of the printed
  `--single` line and naming `closures-autofix` for it costs one comparison of a number `repairs` already
  reads. It passes.
- A: no cost was measured, and any refusal of such an entry would be a new check on prose. Refused.
- C: three causes, one pull request each. No countermeasure.

## 5. Countermeasure

**Proposed, not built here:** `repairs` in `tools/pr/ci_predict.py`, and the line in `prepr.sh` that repeats
it, name `closures-autofix` for a script whose recorded seconds exceed the lease. It narrows a printed
remedy and adds no refusal. Those files are outside this group's plan.

The key can cross the threshold again on theme A alone. Such a count is not a finding.
