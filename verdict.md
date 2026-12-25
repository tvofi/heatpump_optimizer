Design review: revise 2ebfb4aea18ce115219b146e67cbd18baae73a39 class-open: the note sweeps no siblings for the dead --grace-hours flag, and three more documented flags are parsed and never read

Read at the design SHA. Code read at the note's own base, `326e712f4c`. Roster row read on `handoff/audit-r12-roster`. The finder's harnesses were not rerun as such. What was run is named with each point. This is the first review round.

The seams, the row shape, the two-part split and the evidence table fit the findings and ADR-R12-016. One point needs a change.

## Confirmed

- The site counts of all 19 tools in section 4 match the finder's `refusal_sites.py` at the base.
- Emptying each refusal of `ci_priority.py` in turn leaves 10 of 13 green, as the note says.
- With the spike applied, section B's first universe returns the four unwired scripts and the wired `codeowners_gap.py`, and the second returns exactly the finder's five. A wider sweep over workflow run lines, `tests/`, `.claude/` and `.githooks/` found no further executed `dev/` script with an unwired self-test of its own.
- The four `dev/` self-tests, `remerge_main_selftest.py` and `r10_bash_kill_hook_drive.py` are green unplanted, in 0 to 4 s.
- `mutant_run.py` with the spike draws a same-length string change, a format-spec change and a line inside a triple-quoted constant. It draws nothing for a comment, spacing or docstring change.
- The spike's wrapper check goes red when `-e` is dropped from the untraced branch (186 checks, 1 failed); the base self-test stays green (185 checks).
- No job of `governance.yml` restores `selftest_wiring.py`, `selftest_scope.py` or `mutant_run.py` from the base commit, so no grader split is owed.

## Revise point

1. **class-open: the class of D5-k2-28 has siblings the note does not name.** `design.md` section 2 C and section 4. `designer.md` step 5 asks for the sibling sites by a command; section 4 does this for the refusals only. A scan of `tools/` for an `add_argument` whose value nothing reads finds three more flags that the usage documents and that have no effect:
   - `tools/audit/seat/handover_prompt.py:157`, `--repo` (usage at line 4). The rendered repository comes from the roster (line 89).
   - `tools/audit/seat/plan_table.py:297`, `--repo` (usage at line 4).
   - `tools/ci/gate.py:461`, `--base`. The docstring (line 13) says it is cross-checked, and the refusal at line 484 lists it as required. That refusal tests only `--kind` and `--pr`, and the claim built at line 486 leaves it out.

   Fix wanted: put the enumeration command in section 4. For each of the three, say wire, remove or correct the text, with its row, or say why it is out of scope and where it is carried. `tools/ci/gate.py` is code-owned and is the merge gate, so carrying it is a fair answer. Add the files taken to the roster row.
   Carry: R12-GOV-selftest-seat (item D5-k2-28)

## Decisions needed

- **decision: orchestrator.** Order against R12-GOV-scan-coverage. Section 6 puts this group before it; section 6 of that design (`fbacc1afa0`) puts itself before this one, for `tools/audit/fold_ledger.py`. Both designs also wire `mutant_guard.py --self-test` into CI. That group's design verdict (`7b4c1b1a1d`) already asks for this ruling. Whichever group goes second drops the wiring. The fixer waits for the ruling.
  Carry: R12-GOV-selftest-seat (item serial-order)
- **decision: orchestrator.** Whether the tools of D11-s3-01 outside this group's `files` get groups of their own. The note routes this correctly in section 4, and its interim carry to R12-CLASS-CLOSE-GOV stands until the ruling. That group is size M with an empty `files` list, so it cannot absorb the remainder as it stands.
  Carry: R12-CLASS-CLOSE-GOV (item D11-s3-01)

## Notes for the fixer

- Section 6, owner review: p1 needs tvofi's review too, not only p2. `.github/CODEOWNERS` lines 119 and 125 own `.github/workflows/` and `tools/ci/`, so `governance.yml`, `nightly.yml`, `selftest_scope.py` and `selftest_scope_mutants.sh` are code-owned. `selftest_closures.json` is not (line 131).
  Carry: R12-GOV-selftest-seat (item owner-review)
- Section 2 E: the check sees `-e` go but not `pipefail`. With `-eo pipefail` cut to `-e` in the untraced branch, the spiked self-test still passes (186 checks, 0 failed). Add a second script, `false | true`, to the same check, and a second `wrapper` mutant.
  Carry: R12-GOV-selftest-seat (item D11-s3-03)
- Section 2 B: `wired()` in `selftest_wiring.py` matches only `tools/` paths followed by `self-test`. It must also accept `dev/` paths. For the second universe it must accept a run line that names the control with no `--self-test`, or `remerge_main_selftest.py` stays `UNSTARTED` after it is wired. The spike has neither.
  Carry: R12-GOV-selftest-seat (item D11-k3-27)
- Section 2 B: in the spike, any string constant in a Python file that holds the control's name counts as loading it. A plain list of file names would then exempt a control. No file is exempted that way alone today. Plant one: named only in a list, still `UNSTARTED`.
  Carry: R12-GOV-selftest-seat (item D11-s3-02)
- Section 2 D: `tools/audit/seat/mutant_router.py:250` compares two mutants through the same masked `_code`. By reading, `mutate_line` never edits inside a string, so the filter above it seems to keep equal-length strings from being confused. Confirm it and say so in the body.
  Carry: R12-GOV-selftest-seat (item D5-s5-01)
- Section 2 F: without class names the step runs all 27 classes, not the three. The other 24, counts included, took 105 s here, so add about two minutes to the note's 578 s when judging the 150 min limit.
  Carry: R12-GOV-selftest-seat (item D14-s2-05)
- Section 6, serial: the roster also gives `merge_pr.sh` and `orchestrator_tick.py` to R12-GOV-merge-integrity, `fold_ledger.py` and `orchestrator_tick.py` to R12-GOV-record-contracts, and `bus.sh` to R12-GOV-ci-hazards. The second to merge re-runs that tool's self-test and re-counts its sites.
  Carry: R12-GOV-selftest-seat (item serial-order)
