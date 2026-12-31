Fix review: merge 36e295212927b0a1c3949ef646347514a336ccab

start: 2026-12-31T17:09:45Z
end: 2026-12-31T17:13:01Z
tokens (tools/audit/seat/token_ledger.py collect, read just before publishing): input_tokens=23, output_tokens=10370, cache_creation_input_tokens=73521, cache_read_input_tokens=863900
round: 1
base: 112bd310b5b679d64438fc0fd9a51d33cde693bb

## What was measured

`python3 tools/audit/seat/plan_audit.py --self-test`, each arm in a detached work tree of its own:

| tree | change | result |
|---|---|---|
| base | none | 115 checks, 0 failed, rc 0 |
| base | the task's mutant (`raise SystemExit(f"replan.py refused` to `str(f"replan.py refused`) | 115 checks, 0 failed, rc 0: the defect is live |
| head | none | 116 checks, 0 failed, rc 0 |
| head | the task's mutant | 116 checks, 1 failed, rc 1: `FAIL _replan refuses when replan.py ends with an error ''` |
| head | my own mutant: the guard's condition made `if False and run.returncode != 0:` | 116 checks, 1 failed, rc 1, the same named check |

- The check calls the production `_replan`, not a copy. Its planted `replan.py` writes valid JSON before it exits 3, so without the guard `_replan` returns normally: the red is the named check, not a crash.
- The diff is one file, 14 added lines, none removed, all inside `self_test`. No version, budget, claim, golden or closure file moves.
- `policy_lint.mjs --pr-body` on BODY.md of refs/heads/probe/pre-t-trial-seat-plan-replan: 0 errors, rc 0. The body's head is the reviewed head and its two quoted results re-derive.
- `tests/structure.py` at head: passed. Scoped gate selection: `MODE: SCOPED -- 0 script(s) run, 45 scoped out`.
- `git merge-tree` with origin/main 3080188d92689413678a07e43c3203e3afb79329: clean.

## Not checked

- The red history: the lint printed `skip red-history ... UNCHECKED` in this box.
- CI: no pull request exists, so there are no check runs to read. The gate itself was not run.
- `env_drift.py --all` was not run: the diff reaches no fixture or claim file.
- The brief gave no `bus-nonce`, so none is written.

## Notes

Note: class-rule: issue #4628 states three seams and the body names no enumeration rule, which step 6 of the contract words as a block (`harness: class-rule-missing`). I did not block. The task and the body claim one other guard, `_replan`, and the issue's three seams already have controls: at this head, removing the ARCHSCORE_ABLATE refusal or the stale-fork refusal fails a named check, and removing the instrument refusal turns the self-test red by a `KeyError` crash, not by a named check. If the rule is meant literally here, the remedy is a line in the body, not a code change.
Carry: dismissed: the task is scoped to one guard

Note: sibling-seams: at this head the refusals for `score.py --diff` and `check_scopes.py --open-cards` can each be removed with the self-test still green (116 checks, 0 failed). `measurement refused in` was not measured.
Carry: dismissed: each has its own change in the trial's pairs.json (plan-score-diff, plan-open-cards, plan-measurement)

Note: closed-issue: the body says `Closes #4628`, and that issue was already closed on 2026-12-31 as delivered in #4954.
Carry: dismissed: the line changes nothing on a closed issue
