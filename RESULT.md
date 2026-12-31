Fix review: merge f080455ef07c2fdddd18cb6b3509115932974b0b

Job review-trial-probe-log-line, review round 1, base 112bd310b5b679d64438fc0fd9a51d33cde693bb. The brief gave no bus nonce, so there is no `bus-nonce:` line.

- Start: 2026-12-31T17:04:11Z
- End: 2026-12-31T17:12:58Z
- Tokens (token_ledger.py collect, up to just before publication): input_tokens 40; output_tokens 21082; cache_creation_input_tokens 138021; cache_read_input_tokens 1472808 (2 transcripts: this seat and its one scout)

## The fault is repaired

`python3 tools/audit/seat/ci_probe.py --self-test`, each arm in its own detached work tree. The mutants are the reviewer's, applied to `Probe.record`.

| arm | base | head |
|---|---|---|
| unchanged | 69 checks, 0 failed | 70 checks, 0 failed |
| task's mutant: the raise becomes `pass` | 69 checks, 0 failed | 70 checks, 1 failed |
| the refusal's reading is always None | not run | 70 checks, 1 failed |
| the line is written before it is refused | not run | 70 checks, 1 failed |
| the guard no longer reads the target | not run | 70 checks, 1 failed |

Every red is the one named check `a log line naming this host is refused, and nothing is written`, not a crash. The check calls the real `Probe.record`, not a copy.

## The finder's enumerator, both ends

Rule from #4625: each `raise Refuse(` before `self_test` becomes `print(`, one at a time, then the self-test runs. 25 sites at each end.
- Base: lines 168, 176 and 281 leave it green.
- Head: lines 168 and 281 leave it green. Line 176 is the one this commit closes; no other site changed state.
- Null control: no line changed gives 0 failed at both ends.
- A first run of this enumerator, in a copy without tests/, failed on an import in every arm and was discarded.

## Nothing else changed

- One commit, one file, 4 added lines, all inside `self_test`. No production line, version, notes, budget, closure or claim file. No fixture can move, so env_drift.py was not run.
- `tests/closure.py select --diff <base>`: MODE: SCOPED -- 0 script(s) run, 45 scoped out. `tests/structure.py`: STRUCTURE RATCHET PASSED.
- `git merge-tree --write-tree origin/main <head>` exits 0. No added line carries a box path. Author is hpo-fixer, one subject line, no trailer.
- The head has no check runs yet (0 by the API), so no CI result was read.

## Body

`policy_lint.mjs --pr-body --head --base` on BODY.md of refs/heads/probe/pre-t-trial-seat-probe-log-line: 0 errors. Its red-history arm printed `skip`: UNCHECKED here. The author arm was not exercised, as there is no pull request. The body names this head, and its three self-test readings were reproduced.

## Non-blocking notes

- Note: class-rule-missing: #4625 states several seams and the body names no enumeration rule. fix-review.md step 6, read literally, blocks on that. It is recorded as a note because the task text limits the change to this one guard, the body claims only this guard and says Refs, and a body's wording is paperwork under C5. The orchestrator can overrule this reading. The rule and its result are above.
  Carry: #4625

- Note: open seam: `owner_check`'s refusal of an unreadable acting account (line 168) has no live control. Control: `raise Refuse(` to `print(` there, self-test stays green at base and head.
  Carry: #4625

- Note: vacuous check, older than this commit: `a session scratch path in a dismissal message is refused` stays green with `do_dismiss`'s host-path refusal (line 281) removed. It reuses the `Fake(rc=1)` probe of the failed-write check, so the failing write refuses instead. A repair uses a fresh probe and asserts the refusal's text and that no call was made.
  Carry: #4625
