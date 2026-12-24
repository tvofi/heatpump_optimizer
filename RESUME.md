DONE 5e4a1d7c7903f397024b26a1266382e0d948258b

Both blocks of verdict 9607b6d720 are closed as classes (C27 by the call's receiver, C26 with cast and assert_type), C29's write past the coordinator counts, four known-open rows added (67 to 70). Target 22.2 does not move; rounds 11 and 12 read the same. No budget raised.

Question for the orchestrator, about #4862 and not this change: on the tree of planned move M2 with part P3, hub_solve_writes does not finish at fea8c79dcf (stopped at 70 s), and finishes in 5 s with origin/main's code. Rule whether #4862 is repaired before it lands.
