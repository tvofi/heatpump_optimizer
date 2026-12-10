P-R11-BEATD-KILLPG-EPERM (orchestrator decision under mandate 6893738184, 2026-12-10 00:24Z). `kill_group` in `tools/audit/seat/beatd.py` caught only `ProcessLookupError`; on macOS `os.killpg(pgid, 0)` raised `PermissionError` for a timed-out pulse job's group (daemon log, 2026-12-03 ~21:55Z), the exception killed that job's loop thread, and the journal kept `RUNNING pulse` with no PASS for about 9.9 h. The catch now takes `(ProcessLookupError, PermissionError)`: an unsignalable group cannot be killed further, so it counts as emptied, `_run_one` drops the locks and journals PASS, and `loop` schedules the job again.

Alternatives not taken: `except OSError` would also swallow errors that are not "group gone" (none are reachable today, but naming the two keeps each one mutable on its own). A broad `except Exception` around `supervise` in `_run_one` would cover every crash class, but it needs a new outcome token in `OUTCOMES`/`LINE_RE` and in `status`, and it drops the job lock while a group may still be alive. That is a design change outside this size-S hotfix (Forward-carry).

The local overlay `beatd-killpg` in the running beat worktree (`except PermissionError: pass`, restarted 2026-12-04 ~06:43Z) stays until this merges and its landed check is re-run.

## Head

`bbd1ee3853fdee97a16e74608bd367b28a86ad59` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4215.md`. The authored code head is `355923a09e4939b8c146a3ae54fbadd2363b21c2`.

355923a09e4939b8c146a3ae54fbadd2363b21c2 (code head), measured on origin/main 44bcd608243a2333aecde2f6be61460c67f2bc58 at 2026-12-10T00:52Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/audit/seat/beatd.py:301 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/beatd.py --self-test 3e --no-mutants'`:

    PROOF tools/audit/seat/beatd.py:301 LINE_REVERT: killed by tools/audit/seat/beatd.py, which the diff changed; green on the head and on an inert edit

The in-tree mutant `m3e_kill_group_eperm_uncaught` (same revert) is part of the self-test: `ok   mutant m3e_kill_group_eperm_uncaught turns (3e) 'an EPERM group probe ends the instance with PASS and the loop runs it again' red`. Failing first: with only the production catch reverted in a scratch copy, `--self-test 3e --no-mutants` prints `FAIL (3e) an EPERM group probe ends the instance with PASS and the loop runs it again`, and the ESRCH null arm stays `ok`.

Case 3e loads the checked file as a module and runs its own `Beat.loop` in-process. It stubs only `killpg`'s signal-0 probe; the TERM and KILL stay real. It needs at least two `PASS ... outcome=timeout` lines and no exception escaping `loop`.

## Null control

ESRCH arm of case 3e: `killpg(pgid, 0)` raising `ProcessLookupError` (the pre-fix catch) also reads two PASS lines, both on the head and on the reverted copy. Every other beatd case is unchanged: `python3 -I tools/audit/seat/beatd.py --self-test` prints `beatd self-test: 166 checks, 0 failed` at the head.

## Figures

- `python3 -I tools/audit/seat/beatd.py --self-test`: 166 checks, 0 failed (at 355923a09e4939b8c146a3ae54fbadd2363b21c2).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 0 script(s) run, 40 scoped out`; only beatd.py changed.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no metric moved.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (no production code line under its scope).
- `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`: `VACUOUS-PROBE: PASS`, rule A 0, B 0, C 0.
- `python3 tests/doc_claims.py`: ALL 462 checks PASSED.

## Red checks

none

## Forward-carry

- The proposal's second defect: `beatd.py status` reads the journal's `RUNNING` while the daemon lives and raises no alarm for an instance whose pid is gone. A crash class other than EPERM would still go undetected. The fix is a status alarm, or an end-of-instance guard in `_run_one` that adds an outcome token. Neither is in this hotfix's ordered scope (kill_group only). Carry: dismissed: outside the ordered size-S scope; already recorded as the "Permanent fix" status alarm in proposal P-R11-BEATD-KILLPG-EPERM for triage

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

