Question: the fix for D0-s1-01 that keeps every DHW cell's objective breaches tests/stress.py's solver-work and per-scenario CPU budgets. Do you confirm a budget raise in tests/stress_budgets.json (and the 1.80x unchanged-plan work factor), or should the fix take the narrower seed set and give up objective on the cells listed below?

Seat: fixer-r11-reintake-dhw-seeds, group R11-REINTAKE-dhw-seeds. Code head: b10865212935b4b7382228f28fefa95c306e478a (refs/heads/handoff/r11-reintake-dhw-seeds). Merge base 0718b3c629e8df7da8167fb20d604ccd7ca593e5.

Refusing command: `PYTHONPATH=tests/hastub python3 tests/stress.py` at the head (GOLDEN_REF origin/main = the merge base), `5 of 123 STRESS CHECKS FAILED`. Its last lines:

    FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 8546 ms of CPU = 369x the 23.2 ms reference measured beside it (budget 268x)]
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/2z/dhw at 130.9x its reference vs its own budget 101.6x (recorded 33.9x x 3); ... winter/pv, winter/pv+cycle, winter/tariff, shoulder/pv, shoulder/1z/dhw, flat/1z/dhw, winter_mild/2z/dhw, light_new/winter]
    FAIL no scenario's solver work grew on an unchanged plan  [shoulder/tariff+pv took 2808 solver evaluations against the baseline's 1468 = 1.91x, over the 1.80x factor, on an unchanged plan; shoulder/tariff+pv+cycle 1.81x; summer/2z/dhw 1.86x; winter/tariff 1.89x; ...]
    FAIL no scenario's simulate work grew on an unchanged plan (#1229)  [shoulder/tariff+pv 1.89x; shoulder/tariff+pv+cycle 1.83x; winter/tariff 1.92x; winter/tariff+pv 1.92x]
    FAIL its report costs less than one reference solve  [report 79.9 ms vs reference solve 61.3 ms]

The control: the same command at the merge base passes every one of these on this box. The worst scenario is shoulder/tariff+pv+cycle at 206.6x its reference, budget 268x.

Why there is no free payment (measured, `dev/audit/harnesses/r11_dhw_seeds_sweep.py cells`, 64 DHW cells of round 11's D0-s1, shipped objective_value against the merge base):
- B, shipped at the head: the space-only path's thermostat-anchored seeds plus the DHW path's own guess-energy and half-headroom seeds, one shared builder. 18 cells down, 2 up, sum -2.642. The finder's cells: winter_typical 88.534 -> 87.776, winter_moderate 107.087 -> 106.856. The flat null is unmoved. CPU over the 64 cells is x1.70, and the stress budgets above fail.
- A: the thermostat-anchored seeds replace the guess-energy ones. 20 down, 12 up, sum -1.864, CPU x1.17. flat/dhw-48h rises +0.505 and the flat two-zone null +0.1185. stress.py on A: `4 of 123 STRESS CHECKS FAILED`. A re-plans 21 of 54 scenarios, so only 33 are judged against a floor of 40, and production-call coverage is 14 of 20 families against 15. The whole sweep costs 53.28x against 52.44x. The worst scenario, 241.8x, sits under 268x. A therefore needs a stress ruling too.
- C: thermostat seeds plus the half-headroom start: 19 down, 8 up, sum -2.585, CPU x1.27. The flat null still rises +0.1185.
- D: B without the half-headroom start: against B, 1 down, 5 up (flat/dhw-48h +0.386), sum +0.609.
- Per-seed winners (each first-call candidate refined alone, 40 optimizer.py cells): every seed in B is the unique best on some cell. low_E wins winter_typical 2z, deep_E winter_moderate 2z, ranked_E winter_extreme 2z, seed_power winter dhw-48h, half shoulder dhw-48h, lower flat dhw-24h. So no subset keeps the objective, and the cost is the number of descents.

What I need: a ruling between (1) a raise of the stress budgets B breaches (owner-confirmed before the push, CLAUDE.md rule 2 / budget-raise-gate), (2) variant A or C, accepting the listed up-cells, or (3) another direction (for example a cheaper descent for the added seeds, which is a design change outside this group's brief). The code at refs/heads/handoff/r11-reintake-dhw-seeds is B. Its PR body records all of the above.

---

Second stop: `bash tools/audit/seat/body_push.sh r11-reintake-dhw-seeds <BODY.md>` exits 4. The body passed `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` first (`PRE-PR: b10865212935b4b7382228f28fefa95c306e478a 00000000000000000 rc=0`). Its last lines:

    review-packet handoff: R11-REINTAKE-dhw-seeds at b10865212935, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-REINTAKE-dhw-seeds body item e4261f6b: not in its brief or carries: '- The `stress.py` budget ruling, raise or narrow. Carry: R11-REINTAKE-dhw-seeds (pending owner rulin'
    CARRY-MISSING R11-REINTAKE-dhw-seeds body item 1fe84a15: not in its brief or carries: '- The `warm` residual at winter_moderate (`race.py` 1.12748 at the head): a longer polish from the b'
    CARRY-MISSING R11-REINTAKE-dhw-seeds body item 0da25e32: not in its brief or carries: "- coordinator.py/summer_negative/coord_all_features: +0.4400 end-to-end while the first call's gap f"
    CARRY-LANDED: 3 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-reintake-dhw-seeds-body 912552fcebc62f610328e3d3ac8132eb541cce1e

The three carries name this group, each pending a ruling: the owner's on the stress budgets, the orchestrator's on the warm residual, and the orchestrator's on the coordinator cell. The relay folds them; the code head stays b10865212935b4b7382228f28fefa95c306e478a.
