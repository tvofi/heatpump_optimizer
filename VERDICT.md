Fix review: merge a86d37979880a5b40d4b692183f7cda78cb87b4f

bus-nonce: 30c4a8fd238654485e7b3f880443a3c0
pending-ci: gate, tests / coverage-ratchet, tests / graders-head-copy

## Evidence

Re-fire of the earlier reviewer's verdict at e740b519fcd6b487040569ceff88f1c64d243794 (probe/rev-4016-rev4016-, tip 1d3ce4ae1543), which was not relayed because its nonce was malformed. This review covers only `git diff e740b519 a86d3797` and whether that verdict's findings and red are resolved.

- Head: a86d37979880a5b40d4b692183f7cda78cb87b4f (ev/HEAD.txt).
- Interdiff: I compared the PR's own three-dot diff at both heads (`git diff $(git merge-base origin/main H)...H`): 9 files at the old head, 11 at the new one. The two-dot range e740b519..a86d3797 is mostly main merged in (v10.1.16 stamp, #4006, #4012). That is main's own content and is not reviewed here. The PR's own changes since the old head are three:
  - a86d3797 rewraps one check name in tests/features.py. Both sides parse to an identical AST, and the file goes from 106610 to 106609 lines, matching `tests/features_frozen_budgets.json` `lines: 106609` (ev/ast_rewrap.txt).
  - Two pins in the mutation ledger, `duty_switch.py/solve_fields.RETURN_DEL.98c0f222` and `solved_fields.RETURN_DEL.e198e258`. These are the `mutation-autofix` `--pin-killed` repair that the earlier verdict's `## Red checks` named for the two unpinned RETURN_DEL sites (duty_switch.py:672 and :681). I re-ran both mutants on a `git archive` of the head (ev/mutants.txt). The solve_fields RETURN_DEL fails the R11-OUTSIDE-HONEST-STARTS-RUNS features block (rc=1, SolveInputs `**None`). The solved_fields RETURN_DEL passes that block, because its what-if check is a source inspection, but fails `tests/block_duty.py` with 1 of 168 checks failed ("a what-if reads the live solve's charge flag and running reading, on a copy of its state"). The clean head passes both: features block 62/62 and block_duty 168/168. Both sites are killed, so the pins are honest. The pin's `killed_by: tests/features.py` is the mutation lane's own measurement and I did not re-derive it.
  - `tests/structure_budgets.json` `module_excess_loc` is now 21803 -> 21800, where the old head had 21808 -> 21805. It is the same -3 earned by the change, re-based on main's newer value (origin/main reads 21803). `recorded_at` stays 95e30c6d.
- Merge: `git merge-tree --write-tree origin/main a86d3797` returns rc=0 with no conflict against origin/main 1951a954 (ev/merge_tree.txt).
- Role contract: `git diff a86d3797 origin/main -- dev/governance/roles/` prints nothing.
- Earlier findings: both were wording notes on docstrings, carried as dismissed. Neither docstring is touched by the interdiff, so both carry unchanged with their dismissals; see below.
- Unchanged code: the earlier verdict's harness runs at both ends, its null control, its mutants MA–ME, its class check and its archscore figure all covered production code that the interdiff does not touch. They carry unchanged and I did not re-run them.
- Non-success checks at this head per the check-runs API at 02:28 UTC (ev/checkruns.txt): `tests / replay` and `tests / nightly-status` failure, and `gate` failure. Neither tests context is in `merge_train.py owed-reds` (ev/owed_reds.txt), so neither is answered here nor a block. classify decides, and it reads the head as below.
- CI: `merge_train.py classify a86d3797... --pr 4016` was polled every ~60 s from 01:58 to 02:28 UTC and printed `WAIT a86d37979880a5b40d4b692183f7cda78cb87b4f pending: gate red: none` (rc=3) every time (ev/classify.log). At 02:28, `tests / coverage-ratchet` and `tests / graders-head-copy` were still queued; the `pending-ci:` line names them and the required aggregate `gate`.

## Findings

- Note: comment: `pump_signals.with_dhw_under_way`'s docstring glosses `running` as "``running``, ``duty_switch.running_now``". The same docstring's later sentence states the source; untouched by the interdiff. Carry: dismissed: the later sentence in the same docstring states the source; no behaviour or check turns on it
- Note: comment: `solve_fields`'s docstring lists "before the first edge" among the no-class cases, though a pending first reading carries a class; untouched by the interdiff. Carry: dismissed: wording only, behaviour matches the docstring's governing rule
