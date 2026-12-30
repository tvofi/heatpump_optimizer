COMPLETE
# design-r13-gate-three-v3

The note is `DESIGN.md` on this ref, read at main dfbf802919299ce411797f86236c64797bddbb83. It replaces 9b571ad7d2 and is ready for the design reviewer.

**Four steps, each approved and built alone:** (1) writer is not reviewer; (2) the smallest trial; (3) one timed full set; (4) one door with the test box, only if the set takes under 90 minutes.

**The question that decides step 1.** Seven merges of the replay list had no valid verdict. The new check would have refused all 7 if asked at the merge call, and 0 of 7 if asked only in `gate`: no `gate` was green before the merge at any of the 14 replayed merges. So every merge asks from the switch on, and the old way goes in the next pull request.

**Until step 4** only GitHub's own `gate` lets a merge through. On 29 and 30 December that would have cost about 95 and 85 minutes more per merge at the median pace, and about 5 hours at the slow end. The queue was not the cause: jobs started 2 minutes after their run by median.

**The review's points**
1. Base branch in the record, equal to the pull request's base now: S2a refuses.
2. An empty list counts only where today's scoping agrees: S5 refuses.
3. Numbered records, created and never replaced: S4b as a replacement is refused; as number 2 it passes and prints the red before it.
4. A record run is 15 jobs and about 87 runner minutes.
5. After a red record the owning seat repairs from the log; the waiting GitHub run is left alone, so the bots still work. The nightly run covers the three jobs outside the eight.
6. The limit in one sentence, the session from the dispatcher's list, a missing parent refuses.
Question 7: all four are gone.

**Measured here**
- `spike/sessions_model.py`: 20 cases, 0 wrong; 8 parts removed in turn, all caught.
- `spike/record_model.py`: 12 cases, 0 wrong; 5 parts removed in turn, all caught.
- The second version's `attack2.py` and `mutants.py` and the review's `own.py`: output identical at today's main.
- `spike/standin_cost.py`, `spike/wait.py`, `spike/doors.py`: the costs and the state of `gate` at each merge.

**Not shown**
- Who wrote the 14 merges is recorded nowhere on origin. The 7 rest on the job texts; for #5013, #5022, #5024 and #4994 another writer is assumed.
- `sessions.py`, `record.py`, `owed.py` and `give-way` are text and small models. The chain on GitHub is what step 2 shows.
- Whether starting a cloud seat returns its session to the dispatcher was not checked. If it does not, the dispatcher's list has to be filled another way; the builder of step 1 settles this first.
- No full set was timed. No test suite was run: no repository file changed. `brief_lint.mjs` was not run on the note; its paths were checked to exist, except the new files.

**Questions for the owner:** ledger write access; merges by hand; box service host; gate runner host; record signing key; full queue afterwards.

Part one (steps 1 to 3) has about 1050 words, part two (step 4) about 500; appendices A to G follow. Seat token count: not reported by the harness.
