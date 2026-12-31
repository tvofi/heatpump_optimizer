# build-r13-one-source-rule

VERDICT: DONE

- Commit: `22d999276556354638078380f8edbd40afd321ca` on `handoff-wip/r13-one-source-rule`, authored hpo-fixer, merge base `1af297f6c854e45624b49a455e2abf0f089fa3ee`. No pull request opened. main has since moved by one dependabot merge; not rebased.
- Three changes from `proposed-wording.diff` applied cleanly; no other sentence changed. `rules_sync.mjs --check`: ok, nothing to regenerate.
- Lint: 0 errors. Budgets: green, no cap raised. architect-planner.md sits exactly at its line cap (89/89); fixer.md is 313/315 lines.
- Gate (GATE_SCOPE=auto): 5 scripts passed, 42 scoped out (not a full gate).
- Quotes of replaced sentences: none in live text or tests. Archived round-11 evidence only: `dev/audit/rounds/round11/D13/s2/window.json` ("no concept duplicated"), `dev/audit/rounds/round11/D7/s3/REPORT.reply.md` ("Duplicated shapes"), `dev/audit/rounds/round11/D7/s3/m8_enum.py` ("seam rule written as code").
- BODY.md: the licence box is left unticked for whoever opens the pull request.
- The body was not run through prepr.sh or the body lint.

## rules_sync --check

```

RULES-SYNC ok: every generated rule is the generated form of its source
```

## policy_lint.mjs (tail)

```
fatal: Not a valid object name audit-round2-evidence
  skip     required-contexts     ruleset 22628467 field `bypass_actors` is declared in `ruleset_unrecorded`; it is UNCHECKED this run, not confirmed
  skip     required-contexts     ruleset 23937752 field `bypass_actors` is declared in `ruleset_unrecorded`; it is UNCHECKED this run, not confirmed
  skip     required-contexts     ruleset 28726563 field `bypass_actors` is declared in `ruleset_unrecorded`; it is UNCHECKED this run, not confirmed
  skip     required-contexts     ruleset 28726572 field `bypass_actors` is declared in `ruleset_unrecorded`; it is UNCHECKED this run, not confirmed

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 0 error(s) across 58 policy file(s)

FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/
```

## policy_lint.mjs --budgets

```
file                                           lines cap  ~tokens  cap always
tests/README.md                                  437  800     6563  6686 
dev/governance/roles/fixer.md                    313  315     5193  5216   key tools/audit/briefs/fixer.md
dev/governance/roles/orchestrator.md             262  295     4216  4251   key tools/audit/briefs/orchestrator.md
dev/audit/README.md                              245  321     5341  6059   key tools/audit/README.md
CLAUDE.md                                        219  221     3614  3616   yes
.claude/workflows/web-fragments.md               153  168     2419  2427 
dev/governance/rules/defect-root-cause.md        151  151     1862  1865   key .claude/rules/defect-root-cause.md
dev/governance/roles/fix-review.md               139  140     2635  2775   key tools/audit/briefs/fix-review.md
dev/governance/dimensions/D11.md                 125  126     1908  1939   key tools/audit/briefs/D11.md
dev/governance/rules/ratchet-budgets.md          114  114     1623  1664   key .claude/rules/ratchet-budgets.md
dev/governance/roles/COMMON.md                   113  115     1687  1715   key tools/audit/briefs/COMMON.md
.claude/skills/steward/SKILL.md                  110  135     1305  1533 
dev/governance/rules/finding-propagation.md       99  101     1336  1336   key .claude/rules/finding-propagation.md
dev/governance/dimensions/D16.md                  94   95     1491  1523 
dev/governance/rules/ci-autofix.md                89   96     1443  1469   key .claude/rules/ci-autofix.md
dev/governance/roles/architect-planner.md         89   89     1325  1325 
dev/governance/dimensions/D13.md                  82   84     1172  1217   key tools/audit/briefs/D13.md
dev/governance/roles/root-cause.md                80   81      960   985   key tools/audit/briefs/root-cause.md
dev/governance/dimensions/D0.md                   76   76     1109  1112   key tools/audit/briefs/D0.md
dev/governance/dimensions/D12.md                  73   74      995   997   key tools/audit/briefs/D12.md
dev/governance/dimensions/D1.md                   72   72      986   989   key tools/audit/briefs/D1.md
dev/governance/rules/comment-readback.md          67   68      874   883   key .claude/rules/comment-readback.md
dev/governance/rules/writing-for-agents.md        65   65      830   836   key .claude/rules/writing-for-agents.md
dev/governance/dimensions/D8.md                   63   63      909   915   key tools/audit/briefs/D8.md
dev/governance/dimensions/D9.md                   63   65      900   901   key tools/audit/briefs/D9.md
dev/governance/dimensions/D2.md                   62   65      840   869   key tools/audit/briefs/D2.md
dev/governance/dimensions/DX0.md                  59   60      797   799 
dev/governance/roles/designer.md                  56   60      858   878 
dev/governance/rules/claim-files.md               53   53      676   681   key .claude/rules/claim-files.md
dev/governance/dimensions/D4.md                   53   53      667   678   key tools/audit/briefs/D4.md
dev/governance/roles/design-review.md             52   53      778   778 
dev/governance/rules/gate-scoping.md              51   61      790   794   key .claude/rules/gate-scoping.md
dev/governance/roles/standing.md                  50   50      545   553 
dev/governance/dimensions/criteria/D4-criteria.md    48   52      613   656 
dev/governance/dimensions/D5.md                   48   48      619   624   key tools/audit/briefs/D5.md
dev/governance/dimensions/D3.md                   46   46      589   600   key tools/audit/briefs/D3.md
dev/governance/dimensions/criteria/D9-criteria.md    44   49      585   641 
dev/governance/roles/proposal-triage.md           43   43      613   616 
dev/governance/rules/brief-citations.md           42   42      792   893   key .claude/rules/brief-citations.md
.github/PULL_REQUEST_TEMPLATE.md                  42   42      336   336 
dev/governance/dimensions/criteria/D5-criteria.md    39   43      506   546 
dev/governance/roles/verifier.md                  39   39      609   612   key tools/audit/briefs/verifier.md
dev/governance/dimensions/D15.md                  38   40      832   832 
dev/governance/dimensions/D7.md                   38   45      556   607   key tools/audit/briefs/D7.md
dev/governance/dimensions/D17.md                  37   37      444   450 
dev/governance/roles/standing-dispatch.md         35   39      488   509 
dev/governance/roles/standing-merge.md            34   37      467   507 
dev/governance/dimensions/D14.md                  34   35      460   472   key tools/audit/briefs/D14.md
dev/governance/dimensions/D6.md                   32   35      486   487   key tools/audit/briefs/D6.md
dev/governance/dimensions/D10.md                  31   32      400   410   key tools/audit/briefs/D10.md
dev/governance/roles/judge.md                     29   30      467   469   key tools/audit/briefs/judge.md
dev/governance/roles/evaluator.md                 27   27      361   361 
dev/governance/roles/plan-review.md               27   27      360   360 
dev/governance/rules/delivery-status-tracking.md    25   35      575   766   key .claude/rules/delivery-status-tracking.md
dev/governance/dimensions/criteria/D10-criteria.md    23   30      373   425 
AGENTS.md                                         12   13      166   183 
dev/governance/roles/standing-roster.md            7    7       81    92 
dev/governance/roles/standing-tick.md              6    6       83    83 

always-loaded: ~3614 tokens, cap 3349 +band 500 = 3849
corpus:        ~70508 tokens, cap 71488 +band 500 = 71988
role fixer     ~6266 tokens, cap 5852 +band 500 = 6352
role record    ~7147 tokens, cap 7405 +band 500 = 7905
role policy    ~9877 tokens, cap 9958 +band 500 = 10458

The working band applies to the five aggregate caps only; every per-file cap above is compared exactly. Re-record an aggregate down when it falls more than 500 below its cap, and on any reclassification.
```

## Gate (tail)

```
  MODE: SCOPED -- 1 script(s) run, 44 scoped out.
  [21:06:41] ok     python3 tests/env_drift.py --claims-only 1af297f6c854e45624b49a455e2abf0f089fa3ee (0s)
  [21:06:46] ok     python3 tests/closure.py selftest (5s)
  [21:35:10] ok     python3 tests/entities.py (1704s)
  [21:35:18] ok     python3 tests/layout.py (7s)
  [21:38:31] ok     python3 tests/harness_headers.py (193s)
5 TEST SCRIPT(S) PASSED; 42 SCOPED OUT AND NOT RUN
```
