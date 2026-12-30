COMPLETE
# design-r13-gate-three-v2

The note is `DESIGN.md` on this ref, read at main dfbf802919299ce411797f86236c64797bddbb83. It is ready for the design reviewer. It replaces 0ac72c6c018.

**The rule:** `gate.gate()` keeps its present choice. A signed box record is asked for only where that choice leaves a required `tests / *` job without a verdict, and it can stand in for those eight checks only.

**Measured**
- `spike/attack2.py`: the review's sequences and the new ones, today's gate beside the patched one: 0 differences from the expected answers. All of the review's sequences answer as today.
- 76 real runs at 26 heads: without a record the patched gate gives today's answer and reasons every time; with a record no green turns red.
- `spike/mutants.py`: each of 12 parts of the rule removed in turn; every removal is caught.
- The self-tests of `gate.py` and `prelude.py` (180 and 181 checks) pass on the patched copies.
- The five heads to refuse are refused as published. With a full record and a green record run, #5013 would pass; the other four stay refused.

**The nine points, one line each**
1. Present choice kept, the record is an addition: section 2, cases 1 to 4, 6, 9.
2. A record run never owns `tests`: section 3 step 2, cases 10 and 10b.
3. Every unit outside `tests` runs at GitHub, the three body units always again, no older green for a newer event: cases 5 to 5c. 14 jobs at most, not 13.
4. A failed step after the first cancelled one is the cancel's echo: case 16, and #5013's real run.
5. Runner and steps are read (95 of 132 cancelled required jobs had no runner); cancelled while testing is run again: cases 17 to 19, and #5026's real run.
6. `body_push.sh` writes the writer, the opening tools only `relayed` rows: section 5.
7. The frozen list, made after rows have started: section 5.
8. All three facts are in sections 2 and 3. The review's condition is kept, but read at the merge base: the run title's merge commit was newer than the restored base in 4 of 14 runs.
9. Full list from a search of the tree, with six more files: Appendix D.

**Not shown**
- The chain on GitHub itself. The smallest trial is step one of the landing order.
- The reviewer rule: no writer of the ten pull requests is recorded on origin.
- The record checks V1 to V8, `owed.py`, `sessions.py` and `give-way` are text only. How long the box needs for a whole set was not timed.

**Questions for the owner:** gate runner host; box service host; record signing key; ledger write access; both doors open; full queue afterwards.

**Reproduce:** unpack `tools/ci` of dfbf802919299ce411797f86236c64797bddbb83 twice, apply `spike/rule.patch` to one, then `python3 spike/attack2.py <today>/tools/ci <patched>/tools/ci`.
No test suite was run: no repository file changed. The main part of the note is about 1400 words in six sections; appendices A to G follow.
