Fix review: blocked e41f2537218d3dbec7be3838d114c66a750f9a90 seat-stopped: orchestrator CMD 1 STOP received before any review step ran; no review judgment is made at this head

bus-nonce: d3c03bbab18bcac84d2cbbd8b4159881

## Block

The seat stopped on the comms inbox's command, received during setup:
`CMD 1 STOP PR #4175 is moving from 249f4f50 to the remerge5 handoff 32d797c2; a delta reviewer is staged at the new head. Stop now and write no verdict.`
None of the brief's review steps ran. This return is not a review of the code. It exists because the brief requires every way a turn ends to push its ref.

## Evidence

- Setup: cloud-setup.sh --check OK; role pack rendered from origin/main.
- review_packet.py render printed two REFUSE lines before the stop. head-ready: classify was unreadable (rc 2), because GitHub GraphQL is refused from this session. head-note: the body's ## Head does not name e41f2537218d3dbec7be3838d114c66a750f9a90.
- Conflict recorded: the command's "write no verdict" half conflicts with the brief's rule that every ending pushes a verdict to probe/rev-4175-d3c03bba, and the comms addendum says a stopping seat ends the way its brief says. It is pending owner confirmation. This return carries no merge or code judgment.
