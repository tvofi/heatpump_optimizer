Question: body_push.sh refuses REVIEW-PACKET on a carry-landed check that reads the wrong roster group for this topic; may the relay push the body (or map the topic), since the body cannot be repaired without dropping a true citation?

Refusing command: bash tools/audit/seat/body_push.sh r11-train-throughput-p1-pr-4178-d09 <body.md>  (exit 1)
Last lines:
review_packet: REFUSE carry-landed: carry 1 is cited as landed at 47e522f054, whose roster entry holds 0
review-packet handoff: no group at cfd31efab03a, 0 live, 0 dispatched carries, 1 refused
body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
body_push: REFUSED REVIEW-PACKET
body_push: refused body kept at handoff-wip/r11-train-throughput-p1-pr-4178-d09-body 4f9eece913dc034117f1a55b9170ed4a76a33799

Why the refusal is not the body's: review_packet.roster_carry_reader looks up the group by roster_lib.group_for_branch(roster, "handoff/r11-train-throughput-p1-pr-4178-d09"), which names no group (the group's resume.branch is fix/r11-train-throughput-p1), so carries_at() returns 0 at every sha. Measured: 47e522f054 is an ancestor of origin/handoff/audit-r11-roster and its R11-TRAIN-THROUGHPUT entry holds 2 carries (6 at the roster tip); the body cites carry 0 and carry 1 as landed there, both true. The previous seat (r11-train-throughput-4178-selftest) hit the same refusal at 51962278.

State: code handed off at handoff/r11-train-throughput-p1-pr-4178-d09 = cfd31efab03ac0f9ef05b49736c9e64ba1bba50b (merge of origin/main 2d1d24a48c into 51962278; beat_jobs.py ROWS union postmerge-drain+churn; scopes.json = main's side). Scoped prepr rc=0 at cfd31efab0. Body (refused) kept at handoff-wip/r11-train-throughput-p1-pr-4178-d09-body 4f9eece913.
