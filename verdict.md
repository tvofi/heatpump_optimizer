Design review: revise da0c34aa817112b21a229e3f31d3907bea1b4226: class-open -- p3.1 hides real handoffs and misses the second reader of the same rule, and p1.1 breaks an environment-matrix row

Group R12-GOV-metrics, note `design.md` at the head above, base `3ed506859c`. Second review. Both points of the first verdict (`6fc0d0e86d`) are answered and hold; the three below are new. Points 1 and 2 were already in the first version, and the first review missed them.

## Revise points

1. **p3.1, `owes_pr` is false for too many topics (class-open).** The note returns false for `audit-` and `prepr-` "under an optional round prefix". Topics of that form do head pull requests: of 1923 merged `fix/<topic>` heads in the base's first-parent history, 79 match, among them `audit-r11-land-D3L2` (#3991), `r11-prepr-step-timing` (#3908) and `r10-prepr-cap` (#3051). An undelivered handoff of such a topic would no longer be listed by `bus.sh orphans`: a silent zero, and against the row's control that a real undelivered handoff stays listed. The finder's family is narrower: `audit-r<N>-` followed by `find`, `reverify`, `verify`, `judge` or `gaps` (`orphan_precision.py:26`, `a953fade52`).
   Fix wanted: name the return families exactly. Measured: `^(audit-r\d+-(find|reverify|verify|judge|gaps)|prepr-r\d+)-` matches 0 of the 1923. Add `audit-r11-land-x` and `r10-prepr-cap` to p3's control row as topics that stay listed.
   Carry: R12-GOV-metrics (item D14-s1-82)

2. **p3.1, the second reader of the rule is missing (class-open).** `handoff_level` in `tools/audit/seat/ledger.py` (`:555`) decides the same question for the relay's `handoff-no-pr` level, through its own `STATE_REF` (`:121`), which exempts only `audit-r<N>-plan` and `audit-r<N>-roster`. Run against the live refs on 2026-12-24, `ledger.py level` lists 171 owed refs, and 87 of them are in the return families of point 1. The note does not name the file, so the class stays open there and two vocabularies remain.
   Fix wanted: put `tools/audit/seat/ledger.py` in p3, have `handoff_level` read `owes_pr`, and say whether `STATE_REF` moves into `topic_grammar.py`. Decide the live `audit-r12-catchup-*` and `audit-r12-plan-*` topics (9 owed lines) in the same rule. Give it an evidence row: a return topic is not owed, a real handoff is.
   Carry: R12-GOV-metrics (item D14-s1-82)

3. **p1.1, `RECORD: n/a` breaks a row of the environment matrix (class-open).** `tools/policy/policy_lint_envmatrix.mjs:292-294` runs `--record --since origin/main` in a clone whose origin is a local path. Enumeration fails there ("no github remote on origin"), and the row requires `RECORD: 0 merged pull request`. Measured in such a clone: the base prints that line; with the note's line it prints `RECORD: n/a (no github remote on origin); 0 merge(s) read from subjects, not judged`, which the row's pattern does not match.
   The order matters. On a pull request the `env-matrix` job runs the head's matrix over the base's `policy_lint.mjs` (`.github/workflows/governance.yml:1961-1978`). Left alone, the row passes on the pull request and fails on main; changed to expect only `n/a`, it fails on the pull request.
   Fix wanted: name the file in p1 (it is code-owned), choose a form that passes over both programs, such as a row accepting either line, and add the matrix run on the head's own files to the p1.1 evidence row and to the "fixer's to run and quote" paragraph.
   Carry: R12-GOV-metrics (item #4507)

## Decisions, routed and still open

- `decision: owner` -- #3656: does a reading of 20 past dispatches satisfy the 20-dispatch shadow?
  Carry: #3656
- `decision: orchestrator` -- attach `carry-shadow.jsonl` and the train log with `green-at` to the p3 dispatch, or #3961 and carry 0 return blocked.
  Carry: #3961
- `decision: orchestrator` -- correct the row's text on #3758, which does not close from this group.
  Carry: #3758

## Notes for the fixer

- Section 1 says only p1 touches `.github/workflows/governance.yml` and needs tvofi's review. Section 6 registers new self-tests in `instrument-self-tests`, and each tool there has its own step in that file (`flow_metrics.py` at `:947`, `topic_grammar.py` at `:1109`). So p2 and p3 touch it too and need that review; correct the sentence in the next version.
  Carry: R12-GOV-metrics (item #4517)
- p1.5: `push_verdict` asks for the survivor list only when the first line says `mutation-vacuous:` literally (`tools/audit/seat/survivor_list.py:41`). A verdict posted as `test-gap` or `mutation-survivor` would pass the new word check and skip that one. Test the folded word there, or refuse the alias at posting and fold it only on read.
  Carry: R12-GOV-metrics (item #4511)
- p2.2: the exit 2 belongs in the command's own entry, not at import. `tests/entities.py:39338` loads `dora_keys.py` as a module with none of the four variables set.
  Carry: R12-GOV-metrics (item D13-s3-01)
- Section 8 omits `tools/pr/app_comment.sh`, which R12-GOV-selftest-policy (`design/gov-selftest-policy` `a3260dd261`, part D) also edits: it gives every refusal there an asserted row. The new class-word refusal needs one in the same form. That design puts itself first on `policy_lint.mjs`.
  Carry: R12-GOV-metrics (item #4511)

## What was checked

- **First verdict's point 1.** Prototype on the base, fallback widened and `narrow` dropped: `agreement_py.py --run` reads `divergent=0`, and the linter's own run passes (299 pins, 0 errors). The four modes' behaviour after a failed enumeration is now stated; `--sunset` keeps the header `tests/entities.py` reads, and the run summary keys on `merge-enumeration`, which stays.
- **First verdict's point 2.** Prototype with `_GOV_CI_JOBS` and `sweep-self` in `GOV`: `divergent=0`; the same with a planted `ci.yml` job: 0; `sweep-self` in `GOV` alone: 1, refused. As the note says.
- **Figures.** The section 2 readings are unchanged from the first version, where they were re-run on the base and stood. They were not re-run this time. #4513 to #4517 remain by reading.
- **Base.** `origin/main` is one stamp commit ahead and moves no file named here.
- **Cost.** Three pull requests still fit size L with the two added files.
- **Product.** Nothing reaches `custom_components/`; no setup matrix, card view or golden is owed.

Helper agents made part of the reads (322,327 tokens). The seat's own count is not reported by its harness.
