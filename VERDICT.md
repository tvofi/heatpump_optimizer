Fix review: blocked efb14342dcfd38d925d8849c98a22d54e37d5946 code-defect: class_wait_s 900 lets a waited class job be spawned then SIGTERMed, beatd times it from before the wait

bus-nonce: 1e97f6eb4e1caf9103ed7f6262f541bf

Round 4 (the body's re-cut). Head measured: efb14342dcfd38d925d8849c98a22d54e37d5946 (tree equal to e7cc8d53cba8, `git diff e7cc8d53 efb14342` empty).

## Block

- `tools/audit/seat/beatd.py` `run_one` takes `t0 = time.time()` before `_run_one` waits up to `class_wait_s` in `cl.take(...)`, and `supervise(job, t0)` measures `timeout_s` from that same `t0`. At `class_wait_s` 60 the wait could eat at most 60 s of a class row's 600-900 s budget. At 900 it can eat all of it: `gantt` and `verdict-audit` (`timeout_s` 600) waiting more than 600 s behind `plan-beat`, `roster-drain` or `disk` (900) are spawned and SIGTERMed on their first poll (`outcome=timeout`, not `busy`). Any shorter wait shortens the run budget by the wait: `roster-drain` (`timeout_s` 900, `ROSTER_PASS_BUDGET_S` 450) waiting more than 450 s gets killed partway through a pass on the orch checkout. That happens only when a peer holds the class lock that long, not at the 96 s median the carry measured, but a hung peer will do it. The new pin says "a class job waits out its peers, not busy", but it checks only the table's number. It never checks that a job that waited out a peer then gets its own `timeout_s`.
  - Repro (scaled, beatd.py at this head, `ev/class-wait-timeout-repro.txt`): the peer holds the class for 9 s, the waiter has `timeout_s` 6, `class_wait_s` 15. Result: `b-short ... dur=9 rc=-15 outcome=timeout`, and the job never wrote its start line. At `class_wait_s` 2 the same table gives `outcome=busy` (the old behaviour). Second run: peer 7 s, waiter `timeout_s` 10 with 6 s of work. Result: `start short` logged and no `end short`, `dur=11 rc=-15 outcome=timeout`, so the job was killed 3 s into its work.
  - What resolves it: start the run's timeout clock once the class lock is taken (or pass the post-wait start to `supervise`), plus a beatd self-test arm where a waited job keeps its full `timeout_s`, with a null control at the old accounting. Alternatively, record in the body why spawn-then-kill is acceptable. The carry text did not consider the interaction ("roster-drain's next slot was not delayed" measures the slot, not the run budget). Carry: R11-CARRY-BEAT-RECORD

## Findings

- Follow-up: `tools/audit/seat/beatd.py`'s docstring still gives the example table as `"class_wait_s": 60`. Accurate as the engine default, but it is the only place a reader is told what the wait means, and it does not say the wait counts against `timeout_s`. Fold into the block's fix. Carry: R11-CARRY-BEAT-RECORD
- Residual: mutant R8-PERPAGE-DEL (drop `?per_page=100` from the `thread_holds` read) survives `record_beat.py --self-test` (30 checks, 0 failed). It is equivalent under `--paginate`: the same comments are read in more pages. It costs API calls, not correctness. Carry: dismissed: equivalent mutant, behaviour unchanged under --paginate

## Evidence

- Mutation proof re-run singly at this head (`ev/mutants.txt`, `git status` clean after). KILLED under `record_beat.py --self-test`: every mutant the body lists (pre-post read, post-refusal read, sha conjunct, generic prefix, unreadable to True, E-SLURP-DEL, E-PAGINATE-SLURP-DEL, C-CODE-CHECK-DEL at the `thread_holds` site, D-ISINSTANCE-DEL, R-STARTSWITH-IN, R-PREFIX-NOSPACE). My own extra mutants were also killed: unreadable to False, pre-post return to raise, post-refusal return dropped, `any` to `all`. KILLED under `beat_jobs.py --self-test --no-mutants`: `class_wait_s` 900 to 60 and 900 to 899 (172 checks, 1 failed).
- Null control at the unmutated head: `record_beat self-test: 30 checks, 0 failed`; `beat_jobs self-test: 172 checks, 0 failed`.
- The `thread_holds` prefix matches the production line: `TEMPLATE = "Merged #{pr} {sha} ({group}). ..."` (record_beat.py:55). gh 2.89.0 supports `--paginate --slurp`.
- Figures re-derived: longest class-row `timeout_s` = 900 (jq). Scope `MODE: SCOPED -- 1 script(s) run, 37 scoped out.` STRUCTURE RATCHET PASSED (`ev/structure-closure.txt`).
- `git merge-tree --write-tree origin/main efb14342dcfd38d925d8849c98a22d54e37d5946`: rc 0, so no conflict. Role-contract drift since the merge base: empty.
- VERSION, the manifest version and the RELEASE_NOTES heading are untouched (`ev/diffstat.txt`). No claim file or golden fixture moved. No `custom_components/` diff, so no kernel run was owed.
- CI: `merge_train.py classify efb14342dcfd38d925d8849c98a22d54e37d5946 --pr 4079` printed `GREEN efb14342dcfd38d925d8849c98a22d54e37d5946 pending: none red: none` (rc 0). `tests / nightly-status` is red but is not in `owed-reds`, so it is neither answered nor a block.
- Finder's harness: none named (packet). This is a carry build, and the self-test arms are the fixer's.
- carry_audit at the head (packet): 2 routed, 0 unrouted.
