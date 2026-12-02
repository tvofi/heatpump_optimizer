# BLOCKED: R11-CARRY-LOOP-LEDGER (fixer-r11-carry-loop-ledger)

Question: `tools/pr/prepr.sh` refuses only on step `machinery ratchet`'s target (`python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`: `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`), a schedule over main's first-parent merges since the anchor in `dev/governance/config/machinery_target_budgets.json` that binds every non-production candidate and that no change to this diff can pay; the same check runs in CI as `governance / policy-docs` (`--check-event`), which `merge_train.py owed-reds` lists. Does the orchestrator or owner clear it (an exemption, a later anchor or a slower step, each an owner-confirmed raise per `dev/governance/rules/ratchet-budgets.md`), or hold this group until production merges bring `nonproduction_merges` under 435, so the head can hand off?

Code head: b20a7ac021a1fa6dc49641cb48f519a2c79af46e (merge base and origin/main 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc; `git merge-tree --write-tree origin/main HEAD` clean at the time of the run, 2026-12-02 UTC).

prepr at that head, run with `PREPR_SKIP_CLOSURES=1 MUTANT_IN_PLACE=1 MUTANT_CMD="bash -c 'python3 -I tools/audit/seat/loop_ledger.py --self-test --no-mutants && python3 -I tools/audit/seat/round_metrics.py --self-test'"`:

    REFUSE   machinery ratchet      ok nonproduction_merges 454 <= 478 + band 5; ok churn_per_kilo_product_lines 27947 <= 34898 + band 3636; FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290);
    PRE-PR: b20a7ac021a1fa6dc49641cb48f519a2c79af46e 000000001000000000000000000 rc=1

Every other step passed, the body check and diff mutants included. The same command against origin/main in push mode (`--check --head origin/main`) prints the target as `info`, exit 0: main itself is not refused; a non-production pull request is.

State: the carries are built or discharged (see the draft body on refs/heads/handoff-wip/r11-carry-loop-ledger-body); nothing else is pending. On a ruling that clears or exempts the target, the next seat re-runs prepr at this head and hands off unchanged.
