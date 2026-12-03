Fix review: merge 36d23f1644044c5a61af0584126647ed6cd70820

bus-nonce: 059b171a4be93d47fa0cfcc29fac0ce4
pending-ci: gate

## Findings

- The new self-test check pins `LEASE_WAIT_S > timeout_s` (900) but the beat's kill releases the flock only up to KILL_GRACE_S (10 s, beatd.py:112) later, so a future LEASE_WAIT_S of 901-910 would pass the pin and could still refuse a fold during the grace window; the shipped 960 clears 910 by 50 s. Carry: dismissed: no reachable defect at the shipped constant, a pin-margin gap only under a future edit into a 10 s band

## Evidence

- Round: first (no prior reviewed head). Reviewed head 36d23f1644044c5a61af0584126647ed6cd70820 in a detached worktree; `ev/HEAD.txt`. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty: contract current.
- Merge with main: `git merge-tree --write-tree origin/main 36d23f16` exits 0 (tree 63f6302a22), no conflict.
- Diff (three-dot): carry_fold.py `LEASE_WAIT_S` 600 -> 960 plus a self-test check reading the roster-drain row from beatd.jobs.json; roster_lib.py comment only; selftest_closures.json adds beatd.jobs.json to the body-patch step; the delivery row. VERSION, manifest version and the notes heading untouched; no claim file, golden or budget moved.
- Mutation proof (`ev/mutants.txt`): LEASE_WAIT_S back to 600 -> `carry_fold self-test: 12 checks, 1 failed` on the new check; at 900 (equal to timeout_s) -> 1 failed; roster-drain timeout_s raised to 1000 in beatd.jobs.json -> 1 failed; restored -> 12 checks, 0 failed. The body's three survivors (961, `>` to `>=`, the check's own STMT_DEL) are equivalent or self-referential as the body says.
- Null control: the existing `null control: a free lease runs the fold once` and held-lease refusal checks pass at the head (12 checks, 0 failed).
- The bound is real: beatd.py runs a row with `start_new_session=True` and on timeout_s does `killpg` SIGTERM then SIGKILL after `KILL_GRACE_S = 10.0`; `writer_lease` uses `os.open` (non-inheritable fd), so the flock ends with the drain process. Worst hold from the fold's start is 900 + 10 s plus the 1 s poll, below 960. Sibling waiters: carry_fold `leased` is the only `writer_lease` caller with a nonzero wait (roster_queue.drain_pass and its self-test take 0), matching the body.
- Callers of carry_fold (scout, verified against the grep): cloud_relay.sh:989 `carry_fold_arm` (no timeout wrapper; tick_loop.sh runs the relay detached), governance.yml:934 self-test (job timeout 2700/7200 s), ci_probe.py:576 self-test. None times out below 960 s, so the longer wait is not cut short by a caller.
- Figures re-derived at the head: roster-drain timeout_s `[900]`; `ROSTER_PASS_BUDGET_S = 450` (beat_jobs.py:201); roster_lib self-test 131 checks 0 failed; `tests/structure.py` STRUCTURE RATCHET PASSED. Carry 6/7 dismissals (`ev/carry67-selftests.txt`, `ev/carry67-names.txt`): postmerge 42 checks 0 failed, roster_queue 114 checks 0 failed, orchestrator_tick 413 checks 0 failed at this head (the body's 410 is at its own base, before the main merge); each named check and mutant (`#3470's body yields exactly the two marks`, `marks_by_index`, `two_hits_taken`, `stage_not_queued`, `a BLOCKED.md tip owes`, `a pass of six ops is one write`) is present in the tree.
- Not re-derived: the body's `MODE: FULL` / `MODE: SCOPED -- 1 script(s)` gate-scope lines and the prepr.sh run (CI's heavy runs are cited, not re-run).
- Finder's harness: none named; this is an instrument constant whose harness is carry_fold's own self-test, run above at both values.
- CI at this head: `merge_train.py classify 36d23f16 --pr 4060` read `WAIT 36d23f1644044c5a61af0584126647ed6cd70820 pending: gate red: none` on every run from 20:01Z to 20:33Z (`ev/classify-log.txt`); `tests / closures` still in_progress at 20:34Z, and the `gate` aggregator has two concluded-failure runs that classify does not count as a red while it waits. `tests / nightly-status` is red but outside `merge_train.py owed-reds` (`ev/owed-reds.txt`), so no answer is owed and it does not block.
- Unrelated to this PR: the main checkout had an untracked `.git\n/` entry. This seat did not create it and left it untouched, since its brief allows writes only to its return ref.
