# fix-r13-settings-table: state
Code: refs/heads/handoff-wip/r13-settings-table-wip. Base: origin/main 4989674191 + refs/heads/handoff-wip/r13-assistant-removal-wip 1b11535e78 (moved once, one test added; merged in, the surface checks run again).
## Done
- the table (`setting_ranges.py`), the judge (`setting_rules.py`), form, services, learner, store, notices, texts in six languages, docs; 33 own checks green
- option rows compared over 12 kinds of house; the group checks green except the named ones below
- an extra 400 calls per update, brought by the #5407 prototype, found by cycle_lane and removed
## Red by the predecessor alone
- doc_claims: finish-setup menu anchor, "18 services" in architecture.md, one history phrase; entities: the same count; setup_check `_qag7_last16_pins`; card_drift: six setup states
## Named, not taken
- `const_modules_over_50` 4 -> 5: the table names every setting. Needs the owner's yes.
## Next
- full re-run at the head, mutation pins, clean commits with coordinator.py last, body, result
