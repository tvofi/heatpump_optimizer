Fix review: blocked d82171779cbfe3edd5e870d68826eca1437d51dd mutation-vacuous: drop main-pid test, stopped not a kill; and a signal to the run leaves its drivers alive

# review-r13-ci-time-1

Round 1. Head `d82171779cbfe3edd5e870d68826eca1437d51dd`, base `3e0d92eee2`, main `718a1296a7`. The rule itself is sound: I found no false kill in today's drivers. One small repair round is needed. The effect on the median is about zero.

## Findings that block

1. **A signal no longer reaches the drivers.** Group SIGINT or SIGTERM: with an ordinary run 0 drivers are left, with a stoppable run 1 of 1 is left. After the first Ctrl-C the parent also goes on waiting for the driver (measured for 7 s, then ended by the probe; by the code it waits until the driver ends or times out). `harness/sig.py`; it drives `run_script` in a thread pool, not the whole program.
   - Who meets it: a person or seat running `mutation_table.py` by hand. `prepr.sh` does not call it. On GitHub the runner ends with the job; I did not test a cancelled job there.
   - Leases: the only leased driver, `tests/stress.py`, is not stoppable, so no orphan holds a lease. Processors and memory are held.
   - **Smallest repair:** no new session. When it stops, the shim kills its own descendants (from `ps`), then itself. 11 lines added, 2 removed, one file: `harness/repair.diff`. With it, all six signal cases leave 0 drivers, and the new check still passes, its child holding the pipes included.
   Carry: dismissed: repaired in this group before it opens
2. **Two lines of the rule can be deleted and no check fails** (`harness/mut.py`, 12 mutants, 10 killed; the two new checks run alone, cut out of `tests/entities.py`).
   - `os.getpid() == main`: without it, a failure in a forked child ends the run as a kill. One more planted driver pins it (`forked_child` in `harness/probe.py`).
   - `if run.stopped: return True` in `killed()`: needed when the failing line was printed into a redirected stdout (by reasoning, not run). One more planted driver pins it.
   Carry: dismissed: repaired in this group before it opens
3. **The two `stop=True` arguments in `main()` are pinned by nothing** (by reading). Delete both and the feature is off with everything green: the fake `_mut_an_run` swallows the argument through `**_kw`. Let the fake record `stop` and assert it.
   Carry: dismissed: repaired in this group before it opens

## 1. Can a stopped run read as killed where the whole run would not?

| attack | whole run | stopped run |
|---|---|---|
| failure taken back (`R.failures -= 1`, or saved and restored) | lives | **killed** |
| `__file__` expected to be absolute (the shim gives a relative one) | lives | **killed** |
| forked child, child process, another module's counter, `R` bound anew, `R.check` replaced | lives | lives |
| failure in a thread; crash before any check | killed | killed |
| baseline already red | lives against its own baseline | killed, but never read |

- The first two occur in none of the 13 drivers: a search found no write to `R.failures` and no second binding of `R`, and the builder's clean runs pass. If one came in and showed on clean code, the null control would refuse the run loudly. It would be missed only if it showed on a mutant alone.
- Red baseline: `baseline_refusal` ends the run before any verdict, lazy drivers included.
- The null control runs with the stop and can be stopped; that reads as killed and refuses the run, as it should. A baseline never gets the stop.
- **Same mutants, whole and stopped** (`harness/equiv.py`, six drivers): 29 of 29 pairs give the same verdict: 6 clean runs, none killed, and 23 pinned mutants (21 killed both ways, two living both ways though the ledger pins them: `dhw_planner.py:2068` under `optimality.py`, `optimizer.py:1252` under `optimality.py`; I did not look into why, and this branch does not cause it). The 23 took 1107 s whole and 754 s stopped, 32 % less.

**The 28 others** (Python; `tests/md_tables.mjs` is a 29th entry). Ten would pass in substance: they have a module-level `R` and their `main()` returns `R.close(...)`. They are out only because the test accepts nothing but a literal `sys.exit(R.close(...))`: `arch_score`, `arch_score_head`, `assistant`, `block_duty`, `boost_drift_replay`, `boost_duration`, `config_flow_steps`, `doc_claims`, `finite_boundary`, `setup_check`. Together about 2140 recorded seconds against about 11900 for the 13. `guard_pins` and `harness_headers` keep `R` inside `main()`; `stress.py` has other exits; the rest have no such counter. Leaving them out is safe.
   Carry: dismissed: safe omission, small gain

## 3. Part 1c

- No pull request found whose changed grader is no longer run. The new job has the old conditions: pull request, grader changed, `coverage` not skipped. If `graders-head-copy` fails before it names the change, the new job is skipped, but that job is red itself.
- Neither job is in a gate list (`gate.py` REQUIRED, `prelude.py` UNITS, `required-contexts.json`), before or after. A red one does not refuse the merge, as before.
- `pr-contract` needs the whole `tests` workflow, so the gate still waits for both jobs. When the grader changes, nothing is gained.
- Four mutants of this part, all killed. `tests.yml` belongs to @tvofi: it needs that review.

## 4. The effect

The last 30 first-attempt pull request runs of `ci.yml` that ran the tests and were not cancelled, without `record/autofix`, 24 to 31 December, replayed over the workflow's own `needs` with each job's recorded queue time (`harness/dag.py`, `logs/timings.txt`).

**`mutation` is the last job in 3 of 30 runs, `mutation-autofix` after `mutation-pins` in 4.** `closures` is last in 12, `graders-head-copy` in 5. In 16 of the 30, mutation and its pins take 2 minutes or less.

| change | median, min | off the median (95 % of resamples) | off the mean | runs over 1 min faster |
|---|---|---|---|---|
| today | 98.0 | | | |
| part 5 at the measured 4 % | 98.0 | 0.0 % (0 to 2.0) | 0.8 % | 6 |
| part 5 at the modelled 29 % | 98.0 | 0.0 % (0 to 7.1) | 5.2 % | 7 |
| part 1c | 98.0 | 0.0 % (0 to 4.8) | 1.1 % | 5 |
| both, 4 % | 98.0 | 0.0 % (0 to 5.4) | 1.9 % | 11 |
| both, 29 % | 98.0 | 0.0 % (0 to 11.0) | 6.3 % | 12 |
| `closures` halved | 82.6 | 15.7 % (4.5 to 30.9) | 13.0 % | 14 |
| `coverage` halved | 98.0 | 0.0 % (0 to 8.2) | 1.9 % | 5 |
| **`closures` and `coverage` halved** | **67.5** | **31.1 % (14.5 to 40.0)** | 19.3 % | 19 |
| those two, the self-tests halved, 1c, and part 5 at 29 % | 64.7 | 33.9 % (25.7 to 41.2) | 26.8 % | 27 |

- **Only the 25 runs that ended with a green gate** (all I had): median 88.0 min; part 5 at 4 % takes off 3.7 %, at 29 % 16.2 % (0 to 23.4), part 1c 0 %; `closures` and `coverage` halved 39.8 %. The part 5 figures rest on 3 runs, one of them near the median.
- "Halved" is an assumption, not a measurement: what two even shards would give without their overhead. The design replays 28 % after its part 3.
- **Is the code worth keeping?** Under 2 % at the measured saving, so not for the median.
  - Part 1c: keep. It is small, and removes a wait from 5 of 30 runs.
  - Part 5: keep only with the repair above. It helps the runs that carry new mutants, where the mutation work took 41 to 191 minutes in 10 of the 30, and it lowers the load on seats' machines. If the repair takes more than one round, drop it.
- **Build next: design parts 2 and 3 together, the sharding of `closures` and `coverage` with the two scripts cut.** `closures` first. Part 2 alone makes some heads slower, by the design's own table.
   Carry: R13-OWNER-CI-TIME

## 5. Join with main

`git merge-tree` is clean (tree `9736837c50`). Read back both ways: join minus main equals the branch's own diff, join minus head equals main's diff since the base. No version, production, golden, budget or closure file is touched.

## Not done

- `tests/entities.py` whole, the gate, `prepr.sh`, and anything on GitHub. The 3500 of 3500 is the builder's figure.
- The body lint's red history was not read; there is no pull request yet.
- The builder's 4 % and the 38 pins were not run again; the pairs above are my own sample.
- My first signal probe killed its own shell by a wrong match; the figures come from the corrected one.
