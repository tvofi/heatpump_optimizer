COMPLETE
# design-r13-gate-three

The note is `DESIGN.md` on this ref (`design/r13-gate-three`), read at main dfbf802919299ce411797f86236c64797bddbb83. It is ready for the design reviewer.

**Order:** test-box, then writer-reviewer, then one-door. The old way is deleted last.

**Replays**
- Door rule: computed over the real check runs of 26 heads. All 5 record replays are refused; #4975, #5030 and the other 19 healthy merges pass (`spike/replay.out`, 0 differences).
- Control: each required name at each passing head turned red, then cancelled with no record. The count and the number not refused are in `spike/perturb.out`.
- Reviewer rule: **not replayed.** No writer session is recorded on origin for any of the ten pull requests, so on that data #5023, #5026 and #5027 would be refused too. The fixture needs ten writer rows from the dispatcher's ledger.

**Found on the way**
- `pr-contract` had not run at any of the five refused heads. A gate-only run must therefore run it, and the other GitHub-only names, itself. Those still wait for hosted runners.
- The recorded solver values are compared inside `tests / fast` today, so a record for `fast` would replace them. The note gives them a job of their own.
- GitHub gives no reason for `cancelled`. The rule covers every cancelled job, not only those that lacked a runner.

**Not proven**
- That re-running only the `gate` job of a cancelled run is enough. In 12 past runs a cancelled gate later ended green, but how it was re-run was not read.
- #4975's evidence in the new format. Its 12 commands were not re-run here; its old record lacks start, seconds, end mark, log hashes, machine, versions and tested tree.
- `spike/replay.py` reads each name by itself, while `gate.gate()` reads each unit from one run. Both agree on these heads, by outcome only.

**Questions for the owner:** gate runner host; record signing key; draws per record; ledger write access.

**Contract:** the note is longer than the two pages of `designer.md`, because the brief asks for the exact format and named replays (Appendices A and B). `brief_lint.mjs` takes wave plans only, so the note's paths were
checked for existence instead: all exist but the three programs marked (new). No test suite was run: no code changed.
