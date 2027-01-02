Fix review: merge 08c11494b81cf482f8b8258b740f578d51ec0f3c
Docs: docs/configuration.md line 2210 and debugger.py line 16 say five self-tests, six run (main says the same); the docstring of `booked` in tests/replay.py says "from the first cycle to the last", it counts from cycle to cycle; export.py "WHAT IT KEEPS" does not name the settings kept in their own grammar. None holds the merge.

Live review of R13-REPLAY-HOME against base 4989674191, done while the fix was built. FOUND.tsv holds each finding and the run that closed it, probes/ the commands. Each result is from my own run unless it says otherwise.

1. Findings: 11, all sent before the freeze. Seven would have held the merge (F1 to F5, F7, F8; F5 in two halves), four are notes. Ten are repaired, each closed by my own rerun. F9 stays as a named limit: past the recording's end the forecast is the last recorded weather, the tool prints WEATHER ENDS (seen in my run at the head) and the pull request names it.
2. Writes: debug_replay.py run at the head on a download of a home I had run, under an audit hook (p36_tool_audit.py), writes two files and removes both: fixture.json in its own temporary folder, and the empty try-out file Python's tempfile makes to see that the folder for temporary files can be written. It opens no socket and starts no process; the only other handle it writes is the pipe to its stand-in worker in the same process. The stores, learners and entities it changes are those of its stand-in home. A replay of 12 cycles gave the same at an earlier head (p2_audit.py).
3. Private content: the answer goes to the owner's side alone, whatever it is, as the rule for that dimension asks.
4. A home I ran cycle by cycle, then its own download replayed, about 2800 fields compared in each cycle:
   - prices from an entity, 12 cycles: 0 fields differ; options saved at a cycle's instant: 0.
   - prices fetched, with a grid fee by rules: no quarter at another price, none extra, and one missing only before the recording began; no offender.
   - a home that had learned for 12 hours, was stopped and started and ran 10 hours more, replayed from its own stores: 20 cycles, no offender, 2 fields differ, both the counter my probe itself moved. Without the stores 616 to 693 differ, so the repair of 5382 is what makes them equal.
5. Where the replay is not the home, as its text says: options saved between two cycles act at the next cycle (171 to 289 fields); after 52 minutes off it runs a cycle the home never ran (361 to 466). A home with nothing learned teaches its price prior from the whole first day, the replay from its own window (130 to 235).
6. That download through the tools: debug_replay.py over the whole window, 44 cycles, no offender, pass; from noon with --trace, 20 cycles, pass; regret_oracle.py reads the metered cost (3.414619740495, both).
7. Finders' harnesses, base then head: 5320 h5_self_tests reload_lost 1, 0; 5206 drift_reach 2 of 10 states vacuous, 0; 5470 replay_events cost error -4.58 %, -0.00 %; 5430 release_dhw_house exit 1 with no solve seen, exit 0 with 48 solves. 5266, 5335, 5471 and 5476 have no harness on a ref; the functions they name hold at the head (p33_twins.py).
8. At the head: tests/debug_collect.py passes; replay.controls() 65, none failed; regret_oracle.py --self-test 96 arms, all pass; release_speed.py --self-test 16, all pass.
9. My nine mutants against tests/debug_collect.py: eight killed. One lives, DebugCollector.restart without `self._owed = False`; its only effect is that the next finished collection runs its self-tests once more.

Note: debug_replay.py prints "the replay runs this tree without a stop" also when a cold restart was planted and replayed, and booked=0 also when no span could be judged.
Note: seeded from the snapshot ring, as for a cut window, the first cycle differs in 512 fields and the tool names the stores it lacks; the price prior then counts that day twice, since a snapshot holds no last learned day. The same at base.
Note: install_replay.py --baseline v11.2.0, the example in its docstring, cannot run on this tree: that release lacks a constant tests/harness.py reads. It says so and exits 1; the same at base.
Note: SETTLE_S is 20 s of wall time; whether a loaded machine can pass it is not measured.

Left, not run to the end by me: no_default_units of 5414 (the builder reports 6, then 0; I read the code), install_replay.py --self-test (stopped at 900 s on a loaded machine, before it printed a result), --baseline v12.0.0, the mutation ledger at the head, mut_run2.py, a heated home on fetched prices replayed from its own stores, and the ten more days read for each entity on a real large recorder.
