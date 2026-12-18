# P-R11-REVIEW-MINT-AT-PENDING (orchestrator, 2026-12-17T05:35Z)

Observed: bus.sh's review gate (R11-INSTR-head-readiness part B, `review_gate` rc 3) mints no reviewer while a head's required CI is pending; the bus-ciproxy overlay lifts that only at a ciproxy PASS. Under runner starvation a ciproxy run takes 60-110 min (ciproxy METER lines 2026-12-17), so CI and review run in series; orchestrator.md section 5 says "Dispatch a fix's reviewer when the fixer pushes, not when CI settles", and the reviewer brief already carries a `pending-ci:` return that the relay posts only once CI is green at that head.
Measured cost: 2026-12-17 04:08-05:35Z no merge; #4295 and #4298 each waited ~2 h from head to reviewer start (ciproxy fired 03:00/03:10Z, reviewers 05:06/05:09Z).
Proposal: let review_gate rc 3 mint when a ciproxy run is in flight at the exact head (its comms heartbeat ref present), returning `pending-ci` in the verdict; the relay's existing refusal over a red or a moved head stays the safety.
Not applied mid-round: the instrument freeze forbids a workaround that touches a gate or a review (orchestrator.md section 5). Triage at round end.
