Fix review: merge ba17cc459505cc3eb40854731b3d0ea1bb0f255b

pending-ci: gate

What is judged. Part 4 of the solve pipeline, 18316ac1 to ba17cc4595, against the design 4c03bf2c1a and its approval 4b6f2e960f. I read the whole part at 589064072a and blocked it on one regression. The one commit since then is read here, with the body.

The regression is repaired. A displace whose step ended while its topic was being sent was not recorded, and the value recorded before it still counted as in force, so a next step that planned that value sent nothing. The record is now dropped before the send and written again only where every configured output took the value.
- My own driver, displaces 2, 9, 2, 2 and one slow call (ev/back.py, ev/back.txt), minutes of step 2 on the wrong value, of 13 read: 13 at 589064072a in the three cases where the slow call is a topic's; 0 in all eight cases here.
- The new tests plan a value that returns, for both topics, each topic alone, and the topics with no curve entity, with every one of the tick's calls slow in turn, and look at every output including the supply switch. A second test covers a topic that refuses the send. The null control has no slow call.
- What else the change reaches: while a fault hold keeps a displace back, or a send fails, the published ecl110_last_payload reads empty, where it named the send before. That is what is known to be in force. At the first boundary after such a hold one repeated value may be sent. Frequency, valve and the curve entity record only what they sent and need nothing.

Read and right, from the first round: the new cut before each writer and the second pass; the answer that a write is still owed; the supply stamped with the instant its command was read; the persistent curve record put back when nothing was sent; the rewritten band, flow command and valve target give the same values. The null control in features.py note 10b now reads the newer step, which is this part's purpose; the experiment remains its control.

claims.json and claims.md say "true" again for C33 and C79. C33 is true once the branch holds batch C's present head, which has zone_learning.py in the module map; at this head alone the map lacks it.

The body (a4f3856b) names this head, the returning displace and the repeat after a fault hold, says what differs from the approved patch, and lists every other writer that records what it sent. It names its reds as the base's own, with the base run beside them. I have not repeated those runs; the 32 cells and the architecture score were read at 589064072a.

Not run by me: any whole test script, the 32 cells, the unload rows, the planted faults, the architecture score and the gate. The body's figures for them are the author's.

Notes.
- The branch stands on batch C at 18316ac1 and must take in its present head, 2566b9b8 or later. tests/structure_budgets.json is measured again there. Carry: dismissed: the join is read when it comes
- 18 sites of this part have no ledger row and wait for the mutation job; a site of the new line may be added. Carry: dismissed: the mutation job records them
