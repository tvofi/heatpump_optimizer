Fix done: 8ef45c567198e4c7623eeb3fdc1b214b400bd2f7

Branch handoff-wip/r13-ha-rules at that head; merge base f67d358409ef8a012915dd41788f54f71f779ac5 (holds the removal, #5811). Measured 2027-01-02.
Not met / to know:
- Real-HA lane is not all green. 2025.6.0: 70 of 72 (hb:positive_control, run:exit_status; the review saw the same; base not re-run by me). 2026.12.4: 71 of 72 (log:no_integration_traceback), base f67d3584 fails the same one, 6 tracebacks at each.
- tests/ha_floor_names.json was recorded from the installed 2025.6.0 wheel through a scratch driver, not by `ha_floor.py record` (it fetches home-assistant/core, outside this box's scope). Diff: StaticPathConfig and its module added, cv.entity_id gone (unreached since the removal). Carry: dismissed: re-record with gh gives the same answers
- No PR body lint, prepr.sh or closures run: no pull request.
Findings answered:
- 1: both frontend.py shims gone; the check names a register_static_path reach or a dict-style lovelace anywhere (base frontend: 2 hits, head: 0). Carry: dismissed: done here
- 2: repaired, not carried: resource_mode read first, mode second. Carry: dismissed: done here
- 3: three harnesses follow async_setup_services (r12_d6_coordinator_claims, D5 service_fields, D4 service_icons), not two. The 5158 finder's harness (bffc10b21e, rename applied to a temporary copy) reads 0 at head, 3 at base: __init__._async_register_services is now a @callback taking the imported module. Carry: dismissed: done here
- 4: totals line 47 done, 7 exempt. Carry: dismissed: done here
- 5: stale ledger rows removed (three, plus two frontend rows this change orphaned). Carry: dismissed: done here
- Unpinned: coordinator.py:4537 (entities.py), debugger.py:649 (debug_collect.py), inputs.py:270 (features_inputs.py). Carry: dismissed: done here
Also repaired, unseen by the review (entities.py was red): P6 probe list, N-log-flood count, floor record, features.py 3 lines over its frozen count. Carry: dismissed: done here
- round9 D6 s1 claims.py and s2 services_claims.py stop at base and head alike. Carry: dismissed: broken before this change
Run: scoped gate (GATE_SCOPE=auto, drift against the merge base) 43 passed, 2 scoped out, rc 0, with entities.py and doc_claims.py whole; structure ratchet passed; mutation_table passed; no budget file changed; no golden claimed.
