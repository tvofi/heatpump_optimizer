Fix review: merge 7b2942eddc6beb2a832d5fa7df286f9381cea106

pending-ci: gate

This head joins ba17cc459505cc3eb40854731b3d0ea1bb0f255b, whose merge verdict follows below and still holds, with batch C at 2566b9b875c265c57adfe1d76c4a1964a90e7d49. Read as a join.
- The tree is the one git's own merge gives; I made the merge myself, in both directions, and got the same tree. No hand resolution. In every file of this part but the budget table, code and tests, the changed lines are the same against batch C as they were before.
- tests/structure_budgets.json: module_excess_loc 20241, one below batch C's. The author reports tests/structure.py passing at that figure; I did not run it.
- The names the tests, harnesses and tools take from production: the same few missing as in batch C, none added.
- tests/ci_ratchet.py's architecture table: 24 of 25 rows within their limit; coordinator_private_reach reads 6 against 2. It comes from batch B through batch C, and is repaired in batch B at 139858e66b6d99e83b0952e17694190f6b140898.
- Ten ledger rows name a line that is gone. They are the ten that batch B's ledger commit deletes.
So tests/ci_ratchet.py stays red and tests/entities.py does too, until batch C's later head is joined. These reds are the base's, not this part's.

What is judged. Part 4 of the solve pipeline, 18316ac1 to ba17cc4595, against the design 4c03bf2c1a and its approval 4b6f2e960f. I read the whole part at 589064072a and blocked it on one regression. The one commit since then is read here, with the body.

The regression is repaired. A displace whose step ended while its topic was being sent was not recorded, and the value recorded before it still counted as in force, so a next step that planned that value sent nothing. The record is now dropped before the send and written again only where every configured output took the value.
- My own driver, displaces 2, 9, 2, 2 and one slow call (ev/back.py, ev/back.txt), minutes of step 2 on the wrong value, of 13 read: 13 at 589064072a in the three cases where the slow call is a topic's; 0 in all eight cases here.
- The new tests plan a value that returns, for both topics, each topic alone, and the topics with no curve entity, with every one of the tick's calls slow in turn, and look at every output including the supply switch. A second test covers a topic that refuses the send. The null control has no slow call.
- What else the change reaches: while a fault hold keeps a displace back, or a send fails, the published ecl110_last_payload reads empty, where it named the send before. That is what is known to be in force. At the first boundary after such a hold one repeated value may be sent. Frequency, valve and the curve entity record only what they sent and need nothing.

Read and right, from the first round: the new cut before each writer and the second pass; the answer that a write is still owed; the supply stamped with the instant its command was read; the persistent curve record put back when nothing was sent; the rewritten band, flow command and valve target give the same values. The null control in features.py note 10b now reads the newer step, which is this part's purpose; the experiment remains its control.

claims.json and claims.md say "true" again for C33 and C79. C33 is true at this head: batch C brings zone_learning.py into the module map.

The body (a4f3856b) names this head, the returning displace and the repeat after a fault hold, says what differs from the approved patch, and lists every other writer that records what it sent. It names its reds as the base's own, with the base run beside them. I have not repeated those runs; the 32 cells and the architecture score were read at 589064072a.

Not run by me: any whole test script, the 32 cells, the unload rows, the planted faults, the architecture score and the gate. The body's figures for them are the author's.

Notes.
- Batch C has moved on to ff89bc11, which brings the repair of the reds above. Carry: dismissed: that join is read when it comes
- 18 sites of this part have no ledger row and wait for the mutation job; a site of the new line may be added. Carry: dismissed: the mutation job records them
