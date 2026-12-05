# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head 466d22f48bdaac0af9061c17c9dbcd12799d18cc is pushed to refs/heads/handoff/r11-toolchain-freshness.
`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <BODY>` at that head: rc=0 (body check 0 errors, carry audit 6 routed).
`node tools/policy/policy_lint_mutants.mjs` standalone at that head: rc=0, `MUTANTS ok`.
The refused body is kept at refs/heads/handoff-wip/r11-toolchain-freshness-body d5e3042fe003a8b59c37ed2297f0c7d0e103a7ea.

Refusing command: `bash tools/audit/seat/body_push.sh r11-toolchain-freshness BODY.md`, last lines:

```
CARRY-STATUS R11-TOOLCHAIN-FRESHNESS body item 64fa579d: a status line on its own carry, lands nothing: '- Carry 1 (items 3a999745): the section 3 freshness sites are built here (pr_args.sh, train.sh, reme'
CARRY-STATUS R11-TOOLCHAIN-FRESHNESS body item b935dd14: a status line on its own carry, lands nothing: '- Carry 2 (items 927492ae, TRAIN-NO-RECARRY-AFTER-RED-FIX): `merges_as_is` in `tools/audit/seat/merg'
CARRY-STATUS R11-TOOLCHAIN-FRESHNESS body item cd1f23c3: a status line on its own carry, lands nothing: "- Carry 3: the no-copies check at merge (the design's evidence row D, a composed pair in the train's"
CARRY-STATUS R11-TOOLCHAIN-FRESHNESS body item 01d93bc0: a status line on its own carry, lands nothing: '- Carry 4 (item 51f57968): the three in-process `classify_at` readers of merge_train.py (`classify_c'
CARRY-MISSING R11-TOOLCHAIN-FRESHNESS body item da3c93c4: not in its brief or carries: '- Part B of the brief, the product and machinery pair of `tools/ci/gate.py status` read by `tools/au'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

Routing note: carry_audit.py check refused R11-CARRY-MERGE-TRAIN-P3 as a destination (`resume.stage done ... valid targets: none live after R11-TOOLCHAIN-FRESHNESS`), so every unbuilt item (carry 1's remainder, part B, carries 2-4) is routed to this group, which keeps them.
