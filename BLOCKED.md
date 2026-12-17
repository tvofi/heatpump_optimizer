Question: prepr.sh refuses the handoff because HEAD and origin/main do not merge cleanly, and the conflict is #4301's: merge origin/main into this stacked branch now (resolving #4301's four coordinator.py/optimizer.py hunks here), or wait for #4301's repaired head and merge that (the brief's stacking order)?

Seat fixer-r11-owner-two-tank-coupling-cop-r3 stopped at its first prepr run after completing the checkpoint's owed list. Code tip: this commit's parent ad84a19b0fa2449b7ec2d3551741aaa44989c78e (stacked on #4301 at 01d0862e04 via 7920f64265). BODY-DRAFT.md beside this file is the finished body for that tip (policy_lint --pr-body clean bar the merged-tree state); it was not pushed with body_push.sh, because the head is not a clean prepr head.

Refusing command: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <scratch>/BODY.md` at ad84a19b0f, 2026-12-17T11:4xZ:
  REFUSE   merged tree            [0s] HEAD and origin/main do not merge cleanly, so no merged tree exists to check -- merge origin/main
  PRE-PR: ad84a19b0fa2449b7ec2d3551741aaa44989c78e 000000001001000 rc=1 elapsed=64s
(the run's other refusal, pr-body's unnamed `tests / coverage-ratchet` red and two unparsed Friction lines, is repaired in BODY-DRAFT.md.)

Why it is #4301's: `git merge-tree --write-tree origin/main 01d0862e04` (#4301's head alone, origin/main 2d8a4d093d) prints CONFLICT in coordinator.py and optimizer.py, the same two files; `git merge-tree --write-tree 01d0862e04 ad84a19b0f` (this branch onto #4301) exits 0. A trial merge (`git merge --no-commit origin/main` at ad84a19b0f, aborted) shows 4 hunks, all #4301's room-source code against main's hybrid settlement (#4001): `_observe_hybrid_interval` (#4301's room_kw argument against main's `_hybrid_replayed`/`_settlement_span`), `_freeze_facts` (`room_source.freeze_fields` against main's `reading=..., interval=...`), and optimizer.py's `_settlement_caps(..., room_heat_kw=)` against main's `source_price` in the end and start-gap terms. None touches this part's charging-law lines. #4301's head is still 01d0862e04 at 11:38Z (repair seat rv2 dispatched 07:57Z).

Done this seat (commits a050f8414a..ad84a19b0f over d3742dbf4f; test and ledger files only, no production line moved):
1a. entities.py P2 owners: `coordinator.py::_fold_flow_lift` dispositioned for dhw_enabled (probe presence).
1b. confounded-learner registry: ChargeOffset.observe and FlowCurveBias.fold_charge guarded; ChargeOffset.restore as the census's no_fold restore kind (as guarded it widened the writer set and refused debugger._async_finish). Census at head: 303 seams, 0 refusals (base 300, 0).
1c. features.py additions compacted to net 0 vs 7920f64265; no budget raise. `features.py`: ALL 6489 FEATURE CHECKS PASSED.
1d. 14 stale ledger marks removed (the --pin-killed refusal's list). The re-run passed the ledger check but was stopped at the 2-hour harness ceiling during baselines, before pinning; recorded in the body's Unpinned sites.
2. vacuous probe: the 4 rule-C survivors (dhw_charges 177, dhw_planner 1453/1525, flow_meter 375) gained killing checks with PROOF lines; the 16 others KILLED by features_model.py; `VACUOUS-PROBE: PASS ... C 0`.
3. optimality.py ALL 97 PASSED; entities.py 2 of 3113 FAILED at the head, the same two as at 7920f64265 (#4301's WOOD-MASONRY span home and its features_plan `_PaCoord` copy). Seam homes: the heat-price/hybrid checks moved to features_surface.py (ALL 778); features_model ALL 271; features_inputs ALL 143; features_plan green in the 177 proof; doc_claims ALL 474; structure.py PASSED.
Closures not re-derived (tests-only delta; prepr ran with PREPR_SKIP_CLOSURES=1).

To resume: after the merge decision, re-run prepr scoped with BODY-DRAFT.md (re-stamp `## Head`), then push handoff/r11-owner-two-tank-coupling-cop-r3 and run body_push.sh r11-owner-two-tank-coupling-cop-r3.
