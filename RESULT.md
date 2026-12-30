COMPLETE

# r13-derived-done

Read at roster 1ae00e7c83, main dfbf802919. Code: the commit below this one.

## The rule (tools/audit/seat/roster_lib.py, done_why)

1. A group reads done only if it has a carry and every carry is marked `[implemented: <sha>]`.
2. Each sha is on origin/main and its commit touches one of the group's `files`.
3. Anything else reads carries-open, in `show_roster` and `load_roster_file`, for rosters from round 13.
4. `roster_edit.py` writes an unproven done as carries-open at every push, and refuses in a shallow clone.
5. `postmerge.py close-group` closes issues only of a group that reads done, and keeps one an open group also lists.

## The cases asked about

- Carry dismissed for a stated reason: open. The mark holds a reason and no commit.
- Carry moved to another group: open, for the same reason. A group moved to the next round is not at done, and the rule changes no other stage.
- Carry re-cut under another hash in a batch merge: open while the mark holds the old sha, which is not on main. Drop the carry, append it again and mark it with the sha on main (`mark-carry` refuses a second mark). A batch merge commit on main keeps the branch's own commits on main, and those read done.
- Group with no carry: open. Resume commits cannot stand in: the zero-carry groups marked done in error record commits that are on main.

## Real rosters (ev/test_real.py; before the rule it fails with AttributeError on done_why)

```
df66eba7823: 14 groups marked done and later reopened; the rule says open for 14; done: []
959f9dc24d8: 19 groups marked done and later reopened; the rule says open for 19; done: []
370822a417: 4 groups marked done and later reopened; the rule says open for 4; done: []
  every carry implemented: R12-OWNER-PROCESS-FLOW-CARD: done
  every carry implemented: R12-ONE-ENGINE-P1: done
  every carry implemented: R12-OWNER-INSTALL-REPLAY: done
3 of 3 groups with every carry on main read done
PASS
rc=0
```
473d73d2f8: not checked. No commit of that hash is in the full clone, and GitHub answers "No commit found" for it.

## Self-tests

```
roster_lib rc=0 roster_lib self-test: 150 checks, 0 failed
roster_edit rc=0 roster_edit self-test: 337 checks, 0 failed
postmerge rc=0 postmerge self-test: 100 checks, 0 failed
```

## To settle before merge

- Applied to the round-12 roster, 152 of 155 done groups would read open. The code reads round 12 as written (DERIVED_DONE_ROUND = 13).
- A round-13 group can read done only after at least one carry is appended and marked implemented. Nothing adds that carry automatically.
- If dismissed or moved carries should count as discharged, that is one condition in `done_why`; as ruled above they do not.
- `close-group` is a new command: before it postmerge.py closed no issue. A pull request's closing keyword still closes issues on GitHub without it.
- Budgets: no budget file changed. The gate, prepr.sh and the policy lint were not run.

## Groups where the rule differs from the roster at 1ae00e7c83

Counts: no carry 102, first unproven carry is moved 21, first unproven carry is unmarked 17, first unproven carry is dismissed 12.

| group | roster | rule | carries | reason |
|---|---|---|---|---|
| R12-SEAM-kernel-time | done | open | 0 | no carry names a commit |
| R12-SEAM-dead-state | done | open | 0 | no carry names a commit |
| R12-SEAM-inputs-freshness | done | open | 0 | no carry names a commit |
| R12-SEAM-inputs-guards | done | open | 0 | no carry names a commit |
| R12-SEAM-entry-config | done | open | 0 | no carry names a commit |
| R12-SEAM-store | done | open | 0 | no carry names a commit |
| R12-SEAM-plant-laws | done | open | 0 | no carry names a commit |
| R12-SEAM-plant-shape | done | open | 0 | no carry names a commit |
| R12-SEAM-learners-sysid | done | open | 0 | no carry names a commit |
| R12-SEAM-learners-admission | done | open | 0 | no carry names a commit |
| R12-SEAM-learners-dhw | done | open | 0 | no carry names a commit |
| R12-SEAM-money-tariff | done | open | 0 | no carry names a commit |
| R12-SEAM-money-settlement | done | open | 12 | carry 0 is moved: it names no commit |
| R12-SEAM-money-scenario-hybrid | done | open | 0 | no carry names a commit |
| R12-SEAM-solver-publish | done | open | 0 | no carry names a commit |
| R12-SEAM-solver-dhw-legs | done | open | 13 | carry 0 is moved: it names no commit |
| R12-SEAM-modes | done | open | 0 | no carry names a commit |
| R12-SEAM-actuation-release | done | open | 0 | no carry names a commit |
| R12-SEAM-actuation-lifecycle | done | open | 4 | carry 0 is moved: it names no commit |
| R12-SEAM-actuation-feedback | done | open | 12 | carry 0 is moved: it names no commit |
| R12-SEAM-actuation-step | done | open | 0 | no carry names a commit |
| R12-SEAM-cycle | done | open | 0 | no carry names a commit |
| R12-SEAM-config-flow-input | done | open | 3 | carry 1 is dismissed: it names no commit |
| R12-SEAM-config-validation | done | open | 8 | carry 1 is moved: it names no commit |
| R12-SEAM-entity-metadata | done | open | 0 | no carry names a commit |
| R12-SEAM-services-repairs | done | open | 0 | no carry names a commit |
| R12-SEAM-blueprints | done | open | 0 | no carry names a commit |
| R12-SEAM-card-data | done | open | 0 | no carry names a commit |
| R12-SEAM-card-visual | done | open | 0 | no carry names a commit |
| R12-SEAM-test-barriers | done | open | 1 | carry 0 is moved: it names no commit |
| R12-SEAM-test-gates | done | open | 0 | no carry names a commit |
| R12-SEAM-structure-counters | done | open | 0 | no carry names a commit |
| R12-GOV-merge-integrity | done | open | 0 | no carry names a commit |
| R12-GOV-scan-coverage | done | open | 7 | carry 0 is moved: it names no commit |
| R12-GOV-selftest-seat | done | open | 4 | carry 0 is dismissed: it names no commit |
| R12-GOV-selftest-policy | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-GOV-ci-hazards | done | open | 0 | no carry names a commit |
| R12-GOV-metrics | done | open | 13 | carry 0 is moved: it names no commit |
| R12-GOV-record-contracts | done | open | 0 | no carry names a commit |
| R12-GOV-policy-dedup | done | open | 0 | no carry names a commit |
| R12-GOV-supply-chain | done | open | 0 | no carry names a commit |
| R12-TEXT-docs-setup | done | open | 7 | carry 0 is unmarked: it names no commit |
| R12-TEXT-docs-mechanics | done | open | 8 | carry 0 is unmarked: it names no commit |
| R12-ARCHSCORE-COUNTERS | done | open | 0 | no carry names a commit |
| R12-GOV-identity-exemption | done | open | 0 | no carry names a commit |
| R12-INSTR-REF-PRIVACY-ATTRIB | done | open | 0 | no carry names a commit |
| R12-INSTR-PREPR-SIMPLIFY | done | open | 0 | no carry names a commit |
| R12-CI-STRESS-SCOPE | done | open | 0 | no carry names a commit |
| R12-RATCHET-LOCAL-ROWS | done | open | 0 | no carry names a commit |
| R12-INSTR-OWED-LINES | done | open | 0 | no carry names a commit |
| R12-DESIGN-REVIEW-READINESS | done | open | 0 | no carry names a commit |
| R12-EVAL-COVERAGE | done | open | 0 | no carry names a commit |
| R12-EVAL-D12 | done | open | 0 | no carry names a commit |
| R12-EVAL-D16 | done | open | 0 | no carry names a commit |
| R12-0018-TRIM-DEFINITIONS | done | open | 0 | no carry names a commit |
| R12-EVAL-COVERAGE-READ | done | open | 0 | no carry names a commit |
| R12-EVAL-ROUND-METRICS | done | open | 0 | no carry names a commit |
| R12-EVAL-CONVERGENCE-FIELDS | done | open | 0 | no carry names a commit |
| R12-EVAL-CLOUD-TRANSCRIPTS | done | open | 0 | no carry names a commit |
| R12-EVAL-RULE-YIELD | done | open | 0 | no carry names a commit |
| R12-EVAL-REGRET-INSTALLS | done | open | 0 | no carry names a commit |
| R12-EVAL-R-WORKFLOWS | done | open | 0 | no carry names a commit |
| R12-EVAL-DX0-READ | done | open | 0 | no carry names a commit |
| R12-OBJECTIVE-THRESHOLDS | done | open | 0 | no carry names a commit |
| R12-HARN-D15-INPUTS | done | open | 0 | no carry names a commit |
| R12-HARN-D2-M5 | done | open | 0 | no carry names a commit |
| R12-HARN-D6-M2 | done | open | 0 | no carry names a commit |
| R12-HARN-D14-GH | done | open | 0 | no carry names a commit |
| R12-D6-UNIT-ROWS | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D15-M1 | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D15-M8 | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D15-M9 | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D2-M5 | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D6-M2 | done | open | 0 | no carry names a commit |
| R12-CATCHUP-D14-M3M4 | done | open | 0 | no carry names a commit |
| R12-CLASS-R11-RESIDUE | done | open | 0 | no carry names a commit |
| R12-TRIAGE-FRICTION | done | open | 0 | no carry names a commit |
| R12-P3-REPLAN | done | open | 0 | no carry names a commit |
| R12-NZONE-SCHEMA | done | open | 1 | carry 0 is moved: it names no commit |
| R12-NZONE-LEARNER | done | open | 8 | carry 0 is moved: it names no commit |
| R12-NZONE-PHYSICS | done | open | 4 | carry 0 is moved: it names no commit |
| R12-NZONE-SOLVER | done | open | 4 | carry 0 is moved: it names no commit |
| R12-OWNER-PROCESS-FLOW-OVERHAUL | done | open | 0 | no carry names a commit |
| R12-SEAM-plan-breach-surface | done | open | 0 | no carry names a commit |
| R12-SEAM-climate-state | done | open | 0 | no carry names a commit |
| R12-INSTR-CLASS-BARRIERS | done | open | 0 | no carry names a commit |
| R12-MOVE-M1-INPUT-BOUNDARY | done | open | 3 | carry 0 is dismissed: it names no commit |
| R12-MOVE-M3-DUPLICATION | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-SEAM-card-visual-F | done | open | 15 | carry 11 is moved: it names no commit |
| R12-SEAM-learners-sysid-F | done | open | 7 | carry 0 is moved: it names no commit |
| R12-SEAM-money-tariff-F | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-SEAM-test-gates-F | done | open | 3 | carry 0 is moved: it names no commit |
| R12-SEAM-learners-admission-F | done | open | 0 | no carry names a commit |
| R12-SEAM-money-scenario-hybrid-F | done | open | 2 | carry 1 is moved: it names no commit |
| R12-SEAM-plant-shape-F | done | open | 2 | carry 0 is moved: it names no commit |
| R12-EVAL-REGRET-INSTALLS-F | done | open | 0 | no carry names a commit |
| R12-FINDERS-LATE | done | open | 0 | no carry names a commit |
| R12-SEAM-actuation-release-F | done | open | 3 | carry 2 is dismissed: it names no commit |
| R12-SEAM-entry-config-F | done | open | 0 | no carry names a commit |
| R12-SEAM-inputs-freshness-F | done | open | 7 | carry 1 is dismissed: it names no commit |
| R12-SEAM-structure-counters-F | done | open | 2 | carry 0 is moved: it names no commit |
| R12-SEAM-services-repairs-F | done | open | 4 | carry 0 is moved: it names no commit |
| R12-GOV-inherited-red | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-TEXT-act-wrong-first | done | open | 0 | no carry names a commit |
| R12-TEXT-tools-stable | done | open | 0 | no carry names a commit |
| R12-GOV-ledger-tools | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-SEAM-modes-F | done | open | 5 | carry 0 is moved: it names no commit |
| R12-HARN-D15-REPLAY | done | open | 0 | no carry names a commit |
| R12-MOVE-M4-OPTIONS-SCHEMA | done | open | 3 | carry 0 is unmarked: it names no commit |
| R12-MOVE-M5-CARD-SPLIT | done | open | 5 | carry 0 is moved: it names no commit |
| R12-INSTR-UNTRACKED-TASK | done | open | 0 | no carry names a commit |
| R12-INSTR-STALE-STEP-PRECISION | done | open | 0 | no carry names a commit |
| R12-SEAM-cycle-lifecycle | done | open | 2 | carry 0 is dismissed: it names no commit |
| R12-MOVE-M2-SOLVE-PIPELINE | done | open | 1 | carry 0 is dismissed: it names no commit |
| R12-OWNER-HOME-PATH | done | open | 0 | no carry names a commit |
| R12-MOVE-M6-SOLVE-FRAME | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-POWER-SWITCH-ON-STOP | done | open | 0 | no carry names a commit |
| R12-OWNER-EMITTER-CONDUCTANCE | done | open | 7 | carry 0 is unmarked: it names no commit |
| R12-OWNER-SLOW-DEVICE-FALLBACK | done | open | 5 | carry 0 is unmarked: it names no commit |
| R12-OWNER-CIRCULATION-PLANNING | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-CARD-MODULES | done | open | 6 | carry 0 is unmarked: it names no commit |
| R13-PREP-PER-ROOM-DESIGNS | done | open | 0 | no carry names a commit |
| R12-OWNER-BATCH-BUILDER | done | open | 0 | no carry names a commit |
| R12-OWNER-SPECIAL-CASE-AUDIT | done | open | 0 | no carry names a commit |
| R12-OUTSIDE-REPORT-LEARN-WHY | done | open | 0 | no carry names a commit |
| R12-OWNER-NIGHT-MINIMUM | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-MOVE-M8-LEARNER-STATE | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-LEARNED-EDITS | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-SIMPLIFY-P03 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P07 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P12 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P15 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P16 | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-EMITTER-P2 | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-COMBI-LAYERED-P0 | done | open | 3 | carry 0 is unmarked: it names no commit |
| R12-SIMPLIFY-P01 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P02 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P04 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P06 | done | open | 0 | no carry names a commit |
| R12-SIMPLIFY-P09-SHORTFALL | done | open | 0 | no carry names a commit |
| R12-OWNER-ARCHSCORE-RECALIBRATION | done | open | 0 | no carry names a commit |
| R12-MOVE-M7-STORE-SCHEMA | done | open | 1 | carry 0 is unmarked: it names no commit |
| R12-OWNER-EMITTER-P3 | done | open | 2 | carry 0 is unmarked: it names no commit |
| R12-OWNER-STATELESS-DOCS-P2-MOVES | done | open | 0 | no carry names a commit |
| R12-ONE-ENGINE-P2 | done | open | 2 | carry 0 is unmarked: it names no commit |
| R12-ONE-ENGINE-P3 | done | open | 0 | no carry names a commit |
| R12-OWNER-RELEASE-SPEED | done | open | 0 | no carry names a commit |
| R12-OWNER-PROPOSAL-TRIAGE | done | open | 0 | no carry names a commit |
| R12-OWNER-PROPOSAL-BUILD | done | open | 0 | no carry names a commit |
| R12-OWNER-FINDER-PAIRS | done | open | 0 | no carry names a commit |
| R12-GOV-selftest-refusals | done | open | 0 | no carry names a commit |
| R12-OWNER-PLATINUM-STRICT-TYPING | done | open | 0 | no carry names a commit |
