Question: the stacked head cannot pass `tools/pr/prepr.sh` while the predecessor heads are unmerged. Hand off as-is for the PR to open after they merge (when their lines leave this branch's diff against main), or re-cut this part onto main alone?

Code head: ce76e47d0a125f07c173dfbd154088f24bbaaea5 (origin/main 2f8bf99881 + wood heater P2 19644267e6 + two-tank P2 ba2494d8d8 + #4341 88a9de2396 + #4339 17971e40a3, then this part's docs commits; #4324 merged into main as 2f8bf99881).
This part's own commits (git diff --stat cca7e49dd4 7117eabb91) touch only README.md, docs/*.md, docs/index.html, docs/img/card/setup-{dark,light}.png and the D6 register; doc_claims.py ALL 475 PASSED, D6 claims_false=0, card_browser ALL PASSED.

Refusing command: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh <BODY.md>  -> exit=1
Last lines (each from the predecessors' production diff, which the brief forbids this seat to edit):
  REFUSE   merged structure  ... (tests/structure.py at 898f677960af, HEAD merged with origin/main)   [class_excess_loc 16449 > 16447, dead_top_level_symbols 1 > 0]
  REFUSE   ci predict        CI PREDICT: 1 predicted red(s) on tests / closures against 2f8bf998816f
  REFUSE   pr-body           check `budget-raise-gate` is red ... tests/structure_budgets.json: module_excess_loc: 21593 -> 21603 (a cap went up)
  REFUSE   unpinned sites    `## Unpinned sites` omits: custom_components/heatpump_optimizer/coordinator.py:977 CMP_BOUND; ... (178 sites, valve_store.py, dhw_planner.py, coordinator.py)

Re-run at ce76e47d0a (after re-recording tests/features_dhw.py's closure with --single, which cleared the ci-predict closures red): exit=1 with
  REFUSE   merged structure  (tests/structure.py at ce76e47d0a12, HEAD merged with origin/main)
  REFUSE   pr-body / unpinned sites: answered in the body (tests / mutation and budget-raise-gate named; the 178 predecessor sites listed), but the merged-structure regression is in the predecessors' production code and cannot be paid from this part's files.
Code is at refs/heads/handoff/r11-docs-truth-audit-p2 (ce76e47d0a). The body is at refs/heads/handoff-wip/r11-docs-truth-audit-p2-body (8a5804df79) because body_push refused it:
  bash tools/audit/seat/body_push.sh r11-docs-truth-audit-p2 <BODY.md>  ->  body_push: REFUSED BODY-LINT
  ERROR [pr-body] the diff raises 1 cap(s) (tests/structure_budgets.json: module_excess_loc: 21593 -> 21603 (a cap went up)) and the body has no `## Raise justification` section
The raise is in a stacked predecessor head, not this part's commits, so this seat cannot write its justification (payments tried, archscore dS) honestly. Every other refusal is answered in the body, and ci_predict now prints no closures/fast/governance/instrument red.
Predecessor heads audited (FINISH RULE delta base): #4324 e7d54695 (merged as 2f8bf998, no docs delta), wood heater P2 19644267e6, two-tank P2 ba2494d8d8, #4341 88a9de2396, #4339 17971e40a3.
