# BLOCKED: body_push refused CARRY-LANDED (rc 4) for r11-friction-rca-1219

Code head: `6cf55e91f7840bf64b98e5d91b7bf7a1f6cb7c19` on `refs/heads/handoff/r11-friction-rca-1219` (pushed), one commit on `origin/main` `82fd691f54742ebb498b9e79363e1ec14a6a2eda`.

The refused body is kept at `handoff-wip/r11-friction-rca-1219-body` `809ec7d6152bad4a2e55abaa28afc357af1343c8`. `policy_lint.mjs` (0 errors / 58 files), `brief_lint.mjs` (0 errors / 43 files) and `prepr.sh --body-check` (rc 0) passed at this head.

What is owed, outside this seat's refs: land the body's two `## Forward-carry` items on group R11-ROUNDEND-PROPOSAL-TRIAGE on the round's roster branch (`carry_audit.py land-ops`; exit 4 is the state the relay folds), then re-run `bash tools/audit/seat/body_push.sh r11-friction-rca-1219 <BODY.md from the kept ref>` from a checkout at the code head. This seat pushes no roster ref, so it stopped here.

## body_push output

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 6cf55e91f784, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-ROUNDEND-PROPOSAL-TRIAGE body item 01f9fbfa: not in its brief or carries: '- P-R11-FRICTION-REVIEW-EARLY-RED, P-R11-DISPATCH-UNIT-REDS, P-R11-FRICTION-MUTATION-RULE-C, P-R11-F'
CARRY-MISSING R11-ROUNDEND-PROPOSAL-TRIAGE body item 5647209b: not in its brief or carries: '- P-R11-FRICTION-PIN-KILLED-CLAUSE (policy, `dev/governance/rules/ci-autofix.md` line 79), with the '
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
remote: 
remote: Create a pull request for 'handoff-wip/r11-friction-rca-1219-body' on GitHub by visiting:        
remote:      https://github.com/tvofi/heatpump_optimizer/pull/new/handoff-wip/r11-friction-rca-1219-body        
remote: 
body_push: refused body kept at handoff-wip/r11-friction-rca-1219-body 809ec7d6152bad4a2e55abaa28afc357af1343c8
```
