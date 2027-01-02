Fix done: 11dc3065021fb0aa0bb3648482de4f0effc21466

Code: refs/heads/handoff-wip/r13-blueprints-2 (fast-forward from e33cc307). Body and title: BODY.md, TITLE.txt here.
Text only: docs/automations.md says switching off and back on announces the override again; the EV blueprint description says one charger per headroom sensor.
No test, pinned text or digest quotes either sentence (the EV digest covers trigger, variables and action; manual_plan.py compares the example's YAML conditions).
At this head: entities.py exit 0, "ALL 3528 ENTITY CHECKS PASSED"; doc_claims.py exit 0, "ALL 493 checks PASSED"; structure.py exit 0, "STRUCTURE RATCHET PASSED".
A first entities.py run failed 1 of 3528 in the shallow clone (policy_lint exit 1); after unshallowing, the whole run passed. Carry: dismissed: box setup only.
Merge with main 8cc5845e0bf2 is clean; no merge made. No red history read here.
