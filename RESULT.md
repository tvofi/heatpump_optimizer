VERDICT: DONE -- card drag check green; entities.py has one other red (below)

Commit 3812eea2085f547f2bb7da027e3b9e77a0af2bce on refs/heads/handoff-wip/r12-brc-card-drag (one commit on a924c3d201), tests/card.mjs only.

Cause: the check's set-up was outdated, not the card. At the head the plan puts the next hot water run
exactly one hour after the dragged member ends, so the one-hour move merged the two runs
(moved: 1768492800000..1768497300000). The check passes at dfbf802919, 054b8b7a3c, 62e9584943,
85255cf1e3 and 895c12a9a2 and fails at a924c3d201. The exact commit that moved the plan was not bisected
further; the card JS drag code is not in the card diff against dfbf802919.

Repair: the drag moves one quarter hour, and a new set-up check requires the gap after the member.
Mutant: card JS taking members[0] turns "dragging a shared target moves the member under the press" red.
No card drawing changed, so no golden or claim.

Runs at the commit's tree, side by side: card.mjs rc 0; card_drift.mjs rc 0; entities.py rc 1.
entities.py, 1 of 3498 failed: "every InputReader key is an options-flow entity field, so the Health card
has its label": coordinator.py:3234 reads with a tuple key, not a plain string (tests/entities.py:51791).
That file is not touched here; the red is in the head's production code and was not repaired (out of this brief).
The red history was not read here.
