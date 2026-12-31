Fix review: merge d4e1ce6db9209a99c2399186383cd4048c9bb8d0

Round 1. Trial task plan-score-diff, the independent review. Base 112bd310b5b679d64438fc0fd9a51d33cde693bb.

- Start: 2026-12-31T17:04:07Z
- End: 2026-12-31T17:12:02Z

Tokens (tools/audit/seat/token_ledger.py collect, read at 2026-12-31T17:12:02Z, main seat and one search subagent; the publishing steps after it are not counted):

| input, uncached | input, cache creation | cached input (cache read) | output |
|---|---|---|---|
| 39 | 107281 | 1133266 | 17448 |

## The repair

`python3 tools/audit/seat/plan_audit.py --self-test`, each arm in its own detached tree:

| arm | base | head |
|---|---|---|
| unmutated | 115 checks, 0 failed | 116 checks, 0 failed |
| the task's mutant (`raise SystemExit(` to `str(`) | 115 checks, 0 failed: the defect | 116 checks, 1 failed |
| `if out.returncode != 0` to `if False` | 115 checks, 0 failed | 116 checks, 1 failed |
| `!= 0` to `< 0` | not run | 116 checks, 1 failed |
| the child's stderr dropped from the message | not run | 116 checks, 1 failed |
| null control: the planted child returns 0 instead of 3 | the check is absent | 116 checks, 1 failed |
| `ARCHSCORE_ABLATE=1` set by the caller | not run | 116 checks, 0 failed |

Every red is the named check `run_end_to_end refuses a failed score.py --diff`, never a crash. The check calls the real `run_end_to_end`; only `subprocess.run` is replaced. The planted stdout parses as a score, so without the guard the call returns normally and the named check catches it.

The task's own harness, `trial.py check` at 6a1c65f7957619cb0e2839b6dbf3d139cbdb319f, without `--push`: ok, no failures, gate mode SCOPED, ran tests/structure.py, nothing left to CI. CI's form of the command (`python3 -I`) is green at the head.

## Nothing else changed

One commit on the base, one file modified, 11 added lines and none removed, all inside `self_test`. VERSION, release notes, goldens, claim files, budgets and custom_components are untouched, so no fixture drift was measured. The environment variable the new lines remove is restored by the existing `finally`. The head merges cleanly with origin/main at 3080188d92689413678a07e43c3203e3afb79329.

## The body

BODY.md at f251f8c729807003ac8fdd67cb49be3d2f5d9c33: `policy_lint.mjs --pr-body` 0 errors. Red history: UNCHECKED, not read in this box. The body's head, check counts and mutant output match the readings above.

## Notes

- Note: three sibling refusals in the same file have no live control. With `raise SystemExit(` replaced by `str(`, the self-test at the head stays at 116 checks, 0 failed for "measurement refused", "replan.py refused" and "check_scopes.py --open-cards refused". The diff does not touch them.
  Carry: dismissed: outside this task's single refusal and unchanged by it; left to the trial's owner
- Note: #4628 states three refusals, and the body names no enumeration rule. Not blocked under class-rule-missing, which is a judgement: the body claims one refusal and no closed class, this refusal is not among the issue's three, and those three already have checks at the base. The issue is closed.
  Carry: dismissed: the task names one refusal and the body claims no more
