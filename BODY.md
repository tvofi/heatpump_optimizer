# Pre-PR Receipt: `prepr-r12-instr-owed-lines`

- Target commit: `8d3c9d573d0c30c988ded367e06b1ce03e594645` (`refs/heads/handoff/r12-instr-owed-lines`)
- Target tree: `ff36b4aec4977788c62952ebf919ea1fbe42ca03`
- Body source: `6fd9373e2a6433957e9016e83d67ebbd25adfa85:BODY.md` (`refs/heads/handoff-body/r12-instr-owed-lines`)
- Command: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`
- `rc=1`
- Summary: `PRE-PR: 8d3c9d573d0c30c988ded367e06b1ce03e594645 000000000000000000100000000 rc=1 elapsed=1694s; full log: /tmp/prepr-log.Slu1kjpz (PREPR_VERBOSE=1 prints it on stdout)`
- Receipt ref: none (`skip receipt: rc=1, so none written`; `git ls-remote origin "refs/prepr-receipts/8d3c9d573d0c30c988ded367e06b1ce03e594645*"` returned empty)
- Refusals / failures:
  - `    |            PREDICT governance / instrument-self-tests SELFTEST SCOPE UNDER-SCOPED step post-merge-bookkeeping: files misses ['tools/audit/seat/head_ready.py', 'tools/policy/fixtures/required-contexts.json'] -- `python3 tools/ci/selftest_scope.py record --step post-merge-bookkeeping` adds what the step reads now`
  - `  REFUSE   ci predict             [1355s] CI PREDICT: 1 predicted red(s) on governance / instrument-self-tests against a8912b46825f -- repair before the handoff; the lines above name each arm's repair`
