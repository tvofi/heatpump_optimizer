Fix review: merge 3a5e8745c3d535aeaa3081517c588b011414fc0e

bus-nonce: 41534dd6e7ec77faace6f7961e7ece0a
pending-ci: gate

Round 1, full review at the head named above; merge base c2f41ca8ac4ee9382702b0d19c31ab8dfb575871, origin/main read at 11aa1bc382dc793619841bf3cf6b18c4fb30905b.

RESULT mutation-proof=red-as-claimed ledger-at-head=rc0 ledger-at-base=rc2 merge-tree=clean policy-lint=0 structure=passed

## Findings

- The re-keyed seed ledger is refused again once this head is merged with current main: `pump_arbiter.py` moved by three lines there (1647 is now 1650, 553 is now 556), so `product_reads.py operation` on the merged tree exits 2 at row 3. Re-keying those two numbers on the merged tree makes it exit 0 with `RESULT read=operation universe=644 examined=4 moved=4 reached=2`. No CI check reads this ledger, so the train will not show it. It is not a block: the merge is conflict-free, the read refuses and does not misread, and the brief's new step 1 has each D16 seat re-cut the ledger at its own baseline. Carry: dismissed: D16.md step 1 in this diff re-keys or drops stale seed rows at the round's baseline, and the card's read is taken from D16's ledger at the close, not from this seed
- The tightened oracle section drops the words "the oracle half" from "imports nothing from `pump_arbiter`". Read alone, the new sentence could be taken to bar the whole harness, which has to drive the arbiter. The section heading ("The oracle is the plan") and the clause "grade it against itself: void" keep the scope. Carry: dismissed: the scope survives through the heading and the reason clause, and the wording is under the owner's required review of this file
- Found while running the packet, not caused by this diff: `tools/audit/seat/review_packet.py` `unread_state()` builds its path from `git()`, which returns stdout unstripped, so the unread counts land in a directory named `.git` plus a newline at the checkout root. The state is written untracked into the working tree, not into the git directory. Stripping the `rev-parse` output fixes it. Carry: R11-CARRY-MACHINERY-CHECK

## Evidence

- Mutation proof, step 1: with the merge base's ledger at this head, `operation` exits 2 with the REFUSE line the body quotes (ev/op-baseledger-at-head.log). At head it exits 0 with `universe=686 examined=4 moved=4 reached=2` (ev/op-head.log), and all twelve per-row outcomes match the body.
- My own mutants: 1647 changed to 1648 is refused, exit 2 (ev/mut-off1.log). A ledger with no rows is refused, exit 2 (ev/mut-empty.log), as the brief's new text says.
- Re-key correctness: line 630 at the ledger's recording commits and line 553 at head are the same `log_held` call, the flow-unit branch of `_space_target`, not its neighbour at 565.
- Card E12-D16 names exactly the two paths changed and asks for the ledger format, the re-cut and the re-key or drop; all three are in the diff. Its null control, an unchanged ledger keeps refusing, holds.
- Class: the rule is `enumerate.py d16-writes --cells` against the ledger's rows. Every row names a printed item at head, 686 cells.
- Brief: `enumerate.py --briefs` ok for 17 lines at head. `policy_lint.mjs` 0 errors across 58 files at head and on the merged tree. D16.md 94/95 lines and 1491/1523 tokens, no cap raised. `rules_sync --check`, `brief_lint.mjs` and `tests/structure.py` pass. The closure selection reads MODE: SCOPED, 1 script run, 43 scoped out.
- VERSION, the manifest, the notes heading, the claim files, golden fixtures and `custom_components/` are untouched by the three-dot diff.
- `env_drift.py --all` at head: exit 0, NO UNCLAIMED DRIFT and NO STALE FIXTURE over 57 scenarios (ev/drift.log).
- Not re-run here: `tests/entities.py`, `field_coverage.mjs` and the mutation table, cited from this head's CI, whose `tests / fast`, `governance / policy-docs` and `tests / mutation` runs succeeded. Mutation has no production line to draw a mutant from.
- Red checks: two `gate` runs failed at this head, jobs 158361570964 and 158337318005, both with "run(s) [51237754750] at this head are still being judged; their gate decides". The body answers the first; the second has the same cause.
- The packet's two refusals come from GraphQL being unavailable in this session.
- This diff changes policy, so it still needs the owner's approving review.
- CI: the last classify reading, after about 25 minutes of polling, is `WAIT 3a5e8745c3d535aeaa3081517c588b011414fc0e pending: gate red: none`. The latest `gate` job, 158422890375 in run 51237754750, was cancelled at 08:49:30Z and that run is complete, so the context moves only on a re-run.
