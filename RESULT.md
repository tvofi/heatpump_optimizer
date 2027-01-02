Fix done: ca34e95a6c09bc54f4516a6024721729587d6b71

Code: refs/heads/handoff-wip/r13-blueprints-2 (fast-forward from e33cc307). Body and title: BODY.md, TITLE.txt here.
Text only: docs/automations.md says switching off and back on announces the override again; the EV blueprint description says one charger per headroom sensor.
No test, pinned text or digest quotes either sentence (the EV digest covers trigger, variables and action; manual_plan.py compares the example's YAML conditions).
Main moved and conflicted in tests/features_actuation.py (two appended blocks, both kept, main's first); merged at 8cc5845e0bf2. Carry: dismissed: resolved here, reviewer reads the merge.
At this head, exit 0 each: entities.py 3530 passed; doc_claims.py 493 passed; structure.py ratchet passed; features_actuation.py 795 passed; features_plan.py 725 passed.
Merges cleanly with main 307d9a2dff98. Red history not read here; scoped gate and features.py not run here.
An entities.py run failed 1 of 3528 in the shallow clone (policy_lint exit 1); passed after unshallowing. Carry: dismissed: box setup only.
