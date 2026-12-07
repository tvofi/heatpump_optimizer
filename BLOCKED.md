# BLOCKED: fixer-r11-train-throughput-4178-selftest

Code head: 51962278756082697319614095ae166ebf7bc5b6, pushed to refs/heads/handoff/r11-train-throughput-4178-selftest
(0fd1f47104 + one commit re-cutting D5 seat s6 in dev/audit/config/scopes.json; check_scopes.py --self-test
and owner_only_channel.py green at it, red at 0fd1f47104, green at origin/main 3deb75ef54; scoped prepr rc=0).
Refused body kept at handoff-wip/r11-train-throughput-4178-selftest-body 1dc2aa28f7.

Refusing command:

    bash tools/audit/seat/body_push.sh r11-train-throughput-4178-selftest <BODY.md>   (rc=1)

Last lines:

    review_packet: REFUSE carry-landed: carry 1 is cited as landed at 47e522f054, whose roster entry holds 0
    review-packet handoff: no group at 519622787560, 0 live, 0 dispatched carries, 1 refused
    body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
    body_push: REFUSED REVIEW-PACKET

Measured: `git show 47e522f054:dev/programme/rosters/wave-r11-groups.json` holds R11-TRAIN-THROUGHPUT carries
0 (body item 547df84e) and 1 (body item 44735550), as does handoff/audit-r11-roster at 3230b2e883. The reader
(review_packet.roster_carry_reader -> carries_at) resolves the group by `handoff/r11-train-throughput-4178-selftest`,
which no roster group names, so it returns 0. The `## Forward-carry` lines are the PR's existing ones and are true;
rewording them to dodge the LANDED regex would be working around the refusal, so this seat stops here. A relay that
maps this topic to R11-TRAIN-THROUGHPUT (or re-runs body_push.sh with the PR's own topic) clears it; the body is
at the -body ref above.
