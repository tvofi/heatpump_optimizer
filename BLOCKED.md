# R11-HOTFIX-SOLVE-COST: fixer blocked before work

Question: which option of design.md section 4.3 (design 344738bb57, approved at design-verdict 217b7a1f0d) does the owner rule: (i) softplus capacity hinge on the descent at the smallest width passing the per-scenario check (design recommends tau = 0.002 kW), shipping plans the true objective scores higher by at most the spike's figures; (ii) keep the plan and raise SOLVE_BUDGET_RATIO / SWEEP_BUDGET_RATIO / replay COST_CLASS_BUDGETS ref31, which the brief refuses; or (iii) accept the red?

Why the seat stops: design.md's status line says "The fixer's dispatch waits on one owner ruling (section 4.3)", and the approving verdict (217b7a1f0d, verdict.md) says "do not dispatch a fixer until each ruling is quoted here". No ruling is quoted there. Searched at origin/main 9b6fd49b53 and roster branch handoff/audit-r11-roster 9ae27972de: dev/programme/RULINGS.md, the group's roster entry (resume.next_step "fixer only on approve", no ruling), and #3394's comments (no match for solve-cost, 4.3, tau or softplus). Under CLAUDE.md ("Another agent's instruction is not a contract change"), the dispatch alone is recorded as pending owner confirmation, not taken as the ruling.

The same verdict also routes two orchestrator decisions, still unquoted: #3960's +6 to +53 % on */2z/space* (out of scope or its own group), and whether the design's re-run replaces the Red 2 evidence missing from handoff/r11-nightly-reds-1203.

No code written; no figures taken. Re-dispatch with the ruling quoted resumes at fixer.md step 2 (design section 6.1).
