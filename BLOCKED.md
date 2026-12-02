# R11-INSTR-mutation-proof: blocked on the machinery target

Question: `tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` refuses this branch, and only this refusal stands between it and a clean `prepr.sh`. The branch has no product lines, so it is a machinery candidate. The output is `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`. The target binds every non-production pull request at this base, not only this one. Which remedy applies? (a) The owner rules a later anchor or a slower step for the round's instrument groups, which is a raise of `dev/governance/config/machinery_target_budgets.json` and the owner's call. (b) The orchestrator holds this group until production merges bring main under 435. (c) An exemption entry in this pull request. I cannot honestly write (c) today: the outcome this group is measured on (the share of mutation-class blocks, and the minutes to the next verdict) has only a before figure, and no "after" exists until the probe is in use. Also, prepr runs the ratchet with no PR number, so an exemption never clears prepr.

State at b1ffebeb56494e8ac328be20f6b1e4efa8066e87 (code complete, pushed on this ref):
- `python3 -I tools/audit/seat/mutant_run.py --self-test`: 123 checks, 0 failed.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: ALL 2853 ENTITY CHECKS PASSED (at bbe2f5531a; the only later commit records tools/ci/selftest_closures.json).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/pr/ci_predict.py --only selftest-scope`: no red predicted.
- `prepr.sh --body-check`: pr-body, carry, figures and preflight all ok.
- `prepr.sh` otherwise: the machinery ratchet is the one REFUSE. The full run stopped at my own 3500 s timeout after `ci predict` (898 s). Its one red there, selftest-scope, is repaired at b1ffebeb56.
- Body ready at the seat's scratch (`fixer-r11-instr-mutation-proof/body.md`). On an answer, it goes to handoff/ and handoff-body/ unchanged, except the Head line.
