Design review: approve 20f639408a8f58adabc4b23feb56df2bae609beb

Difference review of `2ebfb4aea1..20f639408a` against the verdict at `b3c6200d1d`. The code was read and run at the note's base, `326e712f4c`. No finder harness was rerun. One scope ruling is still open (below).

## The revise point

1. **class-open, siblings of `--grace-hours`: resolved** (`design.md` 2 C, 4, 5 and 6). The three options the first review named, and two more, each have a disposition and a reason, and their files are in section 6.
   - `spike/unread_flags.py` gives the rows of `spike/readings.md` at `326e712f4c`, and the same rows at `638ef80fdb`.
   - A separate, cruder scan of the tree's Python files outside the rounds' evidence found no option the note misses. Its extra candidates (in `tests/mutation_table.py`, `record_row.py`, `roster_queue.py`, `cancel_superseded.py`) are read through `getattr`. It does not see an option that is read and then ignored; the note says the same of its own scan.
   - The five `CHOICE` rows that are switches were read at their parsers: each is a required switch or one arm of an exclusive group.
   - With `spike/spike_repo_option.patch`, the self-tests of `handover_prompt.py` (20 checks), `plan_table.py` (28) and `state_docs.py` pass, and `--repo x/y` exits 2 in the first two. Without its `state_docs.py` part, that self-test fails, as the note says. Both documents are byte-identical on the round 12 roster.
   - No tracked caller other than `state_docs.py` was found passing `--repo` to the two tools, and none passing `--once` or `--target`. Leaving `--base` in `tools/ci/gate.py` and correcting its docstring is right: `ci.yml` line 399 passes it and `tests/entities.py` line 24926 pins that line.
   Carry: dismissed: resolved in the second note (item D5-k2-28)

## The first review's notes

- Owner review, both forms of `wired()`, the name in a plain list, the router's comparison, and the price of the nightly step are in the note as asked (6, 2 B, 2 D, 2 F).
  Carry: dismissed: taken into the note (item first-review-notes)
- The second wrapper script is right. Run directly on `tools/ci/selftest_step.sh`, untraced: with `-e` dropped only `false; true` turns to exit 0; with `pipefail` dropped only `false | true` does; `true; true` exits 0 throughout.
  Carry: dismissed: taken into the note (item D11-s3-03)

## Decisions

- **Order against R12-GOV-scan-coverage: ruled.** decision, orchestrator, 2026-12-25: "R12-GOV-selftest-seat merges first, R12-GOV-scan-coverage second and drops the duplicate mutant step." This is the order section 6 proposes, so the design does not change. This group wires `mutant_guard.py --self-test`. The sentence "The fixer waits for the ruling" is met.
  Carry: dismissed: ruled by the orchestrator (item serial-order)
- **Open, decision: orchestrator.** Whether the tools of D11-s3-01 outside this group's files get groups of their own (section 4). No ruling was given to this review. The answer does not change this group's shape, and the interim carry stands, but `design-review.md` holds the fixer until the ruling is quoted here.
  Carry: R12-CLASS-CLOSE-GOV (item D11-s3-01)

## Notes for the fixer

- 2 A: `spike/reach.py` writes to the fixed names `/tmp/reach.log` and `/tmp/o`. R12-GOV-scan-coverage, which now merges second, extends `tmp_paths.py --check` to `dev/audit/harnesses`, and that check refuses a fixed name under `/tmp`. Land `r12_refusal_reach.py` with a `mkdtemp` path.
  Carry: R12-GOV-selftest-seat (item D11-s3-01)
- Section 4, "Expected after p1: only `--base`" holds for the real rows only. The scan also prints about 38 rows that are not defects. Let the landed `r12_unread_flags.py` name those with their reasons, or give the expected full row list in the body, so that a reader can tell a new row from an old one.
  Carry: R12-GOV-selftest-seat (item D5-k2-28)
- 2 C: the comment above the `plan` list in `state_docs.py` speaks of "the OWNER/REPO the other generators carry". After the edit only `resume_doc.py` takes it. Correct the comment in the same commit.
  Carry: R12-GOV-selftest-seat (item D5-k2-28)
- 2 C: the `--target` text is already on the register as D5-s6-04 (round 11, low, not filed). Name it in the body.
  Carry: R12-GOV-selftest-seat (item D5-k2-28)
- Section 6, shared files: the roster and the sibling designs also share `governance.yml` and `selftest_closures.json` with R12-GOV-metrics and R12-GOV-scan-coverage, `nightly.yml` with R12-GOV-ci-hazards and R12-GOV-metrics, and `class_ratchet.json` with several groups. The second to merge records `selftest_closures.json` again.
  Carry: R12-GOV-selftest-seat (item serial-order)
