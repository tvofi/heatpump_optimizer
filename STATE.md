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
- Carries left to the group that takes them: the dead weather feed's notice (R13-SEAM-FEEDS), the gap advisor's mean against peak (R13-INPUT-RANKING), a saving at flat prices (R13-HONEST-SAVING), class issues closing with a sweep (R12-CLASS-CLOSE-PRODUCT).
- Ruled out: publishing no value for a dead tank sensor (a pinned test asks for its last number); round 12's D10-s1-03 (its lines are the assistant's, removed by the predecessor).
- Live review notes 1 to 8 answered: the reset keeps the figures a kept mode needs and the mould guard with its sensor; Quick setup offers the valve answers it can finish; hours around the clock are no limit; a call that turns two zones on is told so; the three carries are named; an ignored notice stays ignored.
- Live review note 8 (a valve commanded without its entity) is a rule of the judge with a notice. 96 new guards are pinned by a killing script; the mutation table passes.
## Next
- the recorded run of 39 scripts ends, its closures are merged, clean commits with coordinator.py last, the body, the result
- next command if this box ends first: `DERIVE_LANES=4 ./tests/derive_closures.sh --scripts-from <scripts whose closure holds entry_config.py> --record-only --out-dir <dir>`, then `python3 tests/closure.py merge --in-dir <dir> --partial --allow-failures`
