Fix review: merge cdf1ffdfd28b7215dc9963719359e0af12a42011

bus-nonce: 9ee0324eb26e3277ddf10233a090b3d5

## Summary

Round 2. Round 1 (verdict/3988 at 7b45a0cf1c) blocked 7fea239749 with `tests-red` on the `tests/doc_claims.py` comment ratchet. This head resolves that: the delta from 7fea239749 is the split sentence in the `tests/guard_pins.py` block comment, the `tests/closures.json` rows the autofix recorded (`pins-fabric/run.sh` inert read, `guard_pins.py` seconds, one `process_worker.py` closure entry), and a main merge (ev/delta_7fea239_to_head.txt). `review_carry.py` prints FRESH-REVIEW, so this seat re-ran the whole review at this head. The PR only changes tests: it edits no file under `custom_components/`, no `VERSION`, no `RELEASE_NOTES.md`, no budget file and no golden or claim file.

## Evidence

- RESULT head: PR head read back from the API = cdf1ffdfd28b7215dc9963719359e0af12a42011, the SHA measured here (ev/HEAD.txt).
- RESULT merge: `git merge-tree --write-tree origin/main cdf1ffdf...` exits 0 (ev/merge_tree.txt). The merge base is c037279b0b.
- RESULT CI: `merge_train.py classify cdf1ffdf... --pr 3988` -> `GREEN ... pending: none red: none`, read twice (ev/classify.txt, ev/classify2.txt). None of the required checks is red at this head, so no `## Red checks` answer is owed. The body still answers the reds from the earlier head (fast 3/3 doc_claims, closures UNDER-APPROXIMATED, closures-autofix).
- RESULT step 1 mutation proof: `run.sh guard_pins` at this head read NULL SURVIVED, 34 of 34 KILLED, rc=0 (ev/run_guard_pins.txt). Before side, checked on a sample at base c037279b0b (no pins): NULL SURVIVED, and 1165914e, 355c3d7d, a7dd3153, 425a9196 and 738102c9 all SURVIVED (ev/run_base_sample.txt). So the pins cause the kills.
- RESULT reviewer mutants: these were planted by this seat, not taken from the fixer's spec (ev/reviewer_mutants.json, ev/run_reviewer_mutants.txt). They apply other edits to the same lines: COP step 0.05->0.04, house-loss gate +0.05 K, `not vent_changed`, margins returned unconditionally, COP baseline count +1, and defrost window 3.0->2.0. All six are KILLED, with NULL SURVIVED. One more mutant, `damp <= 1e-9` -> `damp <= 1e-3`, SURVIVED (see Findings).
- RESULT step 14 ledger rows earned: `run.sh ledger_guard_pins` covers 38 sites, reads 34 KILLED, and the four SURVIVED are exactly 8a040c32.CMP_BOUND.1, 13bad77a.CMP_BOUND.2, ff55e496.CMP_BOUND.1 and e00915fb.CMP_BOUND.2 (ev/run_ledger_guard_pins.txt). The 28 new `coordinator.py` `killed_by` rows are the 32 anchors less those four CMP_BOUND anchors. No row is written for an anchor with a survivor. The BOOLOP rows for 13bad77a and e00915fb are single-site and KILLED.
- RESULT re-point: `run.sh ledger_features_surface` reads 40 KILLED and 1 SURVIVED (`learned_zone_temperature.3e72e988.GUARD_OFF`, which is the row the body holds back). `run.sh ledger_features_plan` reads 2 of 2 KILLED. The 38 `fabric_learning.py` row diffs change only `killed_by` and `reason` (ev/run_ledger_features_*.txt).
- RESULT part F / null controls: `run.sh features_surface` reads NULL SURVIVED, 12 KILLED, and 74dbcc2e, CTRL_eqconst and CTRL_comment SURVIVED, which matches the body (ev/run_features_surface.txt).
- RESULT figures: every `## Figures` line was re-derived at this head and matches: 34/34, 12/13 + 2 controls, 38 sites/34 KILLED, 41/40, 2/2. `tests/guard_pins.py` printed `ALL 285 GUARD PIN CHECKS PASSED` in 11.6 s.
- RESULT step 4/5: the diff touches nothing under `tests/golden`, no claim file, no `VERSION`, no manifest and no notes heading.
- RESULT step 6 class: the class is the group's 47 judged findings. 34 are pinned, and 13 are returned to the judge as part F, with the counts measured above. The four surviving sibling CMP_BOUND sites lie outside the 34 and are carried to #3916 part 2. No seam was found undispositioned.
- RESULT step 10 carry: `carry_audit` at the head (review packet) reports 16 items, all 16 routed (#3916, #3755), 0 bad destinations.
- RESULT step 1 finder's harness: the review packet names no finder harness. The judge's probes are the finder's instruments, and the body discloses that the proof specs are the fixer's re-location of the judge's D3-FOLD.json patches (e8aefbb452). This seat re-ran those specs and added its own mutants, listed above.

## Findings

- Note: stale-body: the kill table marks 1a24365a (BOOLOP 13bad77a) and ff56936f (BOOLOP e00915fb) "unpinned (sibling site survives)", but the PR writes `killed_by` rows for both BOOLOP anchors, and those rows are earned: each is a single site and KILLED. Only the four CMP_BOUND anchors are unpinned. Carry: dismissed: paperwork only; the ledger rows are correct and measured here
- Residual: reviewer mutant `if damp <= 1e-9:` -> `if damp <= 1e-3:` in `_confidence_margins` survives `tests/guard_pins.py` (ev/run_reviewer_mutants.txt). The pin tests a damping in (0, 1e-9] and 0.4, so it does not bound the threshold from above. The finding's own GUARD_OFF mutant is killed. Carry: dismissed: near-equivalent, a damping of at most 1e-3 yields margins of at most 1e-3 x sigma (2e-3 C at sigma 2 C), below any plan-visible effect, and this is not the judged mutant
