# State of fix-r13-measures-honest

Base origin/main 4989674191. Code: handoff-wip/r13-measures-honest-wip, six commits by topic, complete.

Done
- All 17 findings and #4677's open part. Score calibration (660 checks) unchanged. Rule mutants of structure.py: 20 of 20 killed.
- Green so far: validate, edge, backtest, env_drift --all, boost_drift_replay, optimality, plan_view, card.mjs, card_drift, features, features_plan, arch_score, arch_score_head.

Next
- the other scripts of the scope, in parallel; stress and harness_headers alone; pins; BODY.md, TITLE.txt, RESULT.md; push to handoff-wip/r13-measures-honest.

Red by design until the owner rules: structure.py (four rows) and the CI ratchet's archscore.coordinator_private_reach 2 to 18, which one check of entities.py reads.

Ruled out
- Raising a budget row here.
- Charging `__dict__.update` or `vars(x).update` in reflective_writes: a fourth scored counter would rise.
- Counting `self._sysid.active` or a dotted view as private reach: it is the collaborator's public value.
