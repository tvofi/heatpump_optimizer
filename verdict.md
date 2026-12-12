Fix review: blocked ee1f4a5ee894e51138e9ff032dee5eaa4f9a22e2 metric-gamed: tests/stress_budgets.json single-zone DHW rows are raised for the thermostat 0.20x seed, which wins no single-zone cell on any kernel; gated two-zone only it keeps all 95 optimality checks green on SkylakeX Haswell Sandybridge Nehalem

bus-nonce: 9ec4acb1e7ea99997e5c3ba1470cfee5

Round 2 of the reviewer seat on #4240. This is a delta review over the reviewed head 9c0110ab69 (fix-review.md step 12). It also judges the raise, which round 1 deferred to this round ("the next reviewer judges the payments then").

## Block

metric-gamed (fix-review.md step 14: "On a raise, judge each listed payment and hunt one it missed: one that truly improves the code is metric-gamed too").

`## Raise justification` raises the DHW rows of `tests/stress_budgets.json`, single-zone rows included (the body names `flat/1z/dhw.ratio 14.33 -> 16.48` first). It also raises `SOLVE_BUDGET_RATIO`/`SWEEP_BUDGET_RATIO`, the owner replay `cpu_ratio` and the replay job's `timeout-minutes`. On single-zone DHW installs, `_dhw_space_starts` at the head runs six starts against main's five. The extra start is the reference thermostat's energy at 0.20x (`ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)`, carried on every install).

Payment 4 gates the 0.35x seed to two zones because "A single zone's 0.35x seed won no cell measured". The same measurement holds for the 0.20x seed, and the body does not try that payment:

- Mutant gate20 (ev/mutant_gate20.diff) moves the 0.20x thermostat seed inside `if two_zone`, so a single zone keeps main's five starts. Run with `tests/optimality.py` under `cloud-setup.sh --kernels`, it prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none`, with `ALL 95 OPTIMALITY CHECKS PASSED` on each kernel (ev/optimality_gate20_kernels.log).
- On Haswell every `dhw_seed_gap` RESULT matches the head's to the digit (ev/optimality_gate20.log vs ev/optimality_head.log). The only change is the single-zone cells' start count: `flat-48h` and `combi` go from `candidates=6` to `candidates=5`, with f_prod unchanged (166.536939, 88.122746). The two-zone cells and the finder's cells are unmoved (winter_typical 87.776365, winter_moderate 106.856303, flat 108.632169).
- No test in the tree pins the single-zone 0.20x seed. `tests/optimality.py`'s structural check covers only the 0.35x seed. The `features.py:38808` hit is the space-only path. So the D12 single-zone DHW row is green with or without the seed. The row's behaviour is untested, and its cost is raised.

Gating the seed is a payment that truly improves the code. It removes a start that wins no measured cell, on the same rule the body applies to the 0.35x seed, and it returns single-zone DHW installs to main's start count. The single-zone DHW stress rows should then need no raise. The owner replay is two-zone, so `cpu_ratio` and the replay timeout are not paid by it.

To clear the block, do one of these:
- gate the 0.20x thermostat seed to two zones, re-derive the single-zone DHW rows of `tests/stress_budgets.json` and the `stress.py` ratios on the six-start/five-start split, and pin the gate as the 0.35x seed's is pinned;
- or show a single-zone cell on some kernel where the 0.20x thermostat seed wins, add it to the race, and keep the raise.

## Findings

- Note: comment-stale-carry: the race comment in `tests/optimality.py` (head line 970) still reads "The seam is carried to #3785, not pinned". The seam was actually routed to roster group R11-D0-GUESS-ENERGY-SEED, cut 2026-12-12 on `handoff/audit-r11-roster`, which is also where the body's `## Forward-carry` points. This is a paperwork-only test comment. Carry: dismissed: the re-cut this block owes rewrites the line
- Note: the previous verdict's three items are resolved at this head. The block (the guess-energy 0.20x seam) is dispositioned with per-kernel measurements and carried. Its carry is in R11-D0-GUESS-ENERGY-SEED's brief, which states the control (the seven-start set reads 81.60, and the eighth start opens a basin ftol 1e-6 does not keep) as a precondition: "add the seed only after re-deriving the #921 check's bound and its premise ... on all four kernels". `vacuous_probe.py` now reads `PASS -- rule A 0, B 0, C 0` (ev/vacuous_probe.txt). The stale `R11-SEAM-product-text` comment in `claimed_drift.txt` is out of the three-dot diff after the main merge. Carry: dismissed: resolved by this head, verified here

## Evidence

- RESULT head: ev/HEAD.txt = ee1f4a5ee894e51138e9ff032dee5eaa4f9a22e2. The PR's live head reads the same through the REST pulls API. Role contracts are unchanged against main (ev/roles_drift_lines.txt: 0).
- RESULT delta: `review_carry.py 9c0110ab69 ee1f4a5ee8` prints FRESH-REVIEW. Compared with the PR's own three-dot diff at 9c0110ab69, the own diff at the head changes only `tests/optimality.py`, `tests/structure_budgets.json` (lower, rebased on main), `tests/closures.json`, the mutation ledger and `tests/golden/claimed_drift.txt` (main context). `custom_components/` is byte-identical in the own diff, so no production delta widens the scope. The other files in `git diff 9c0110ab69 ee1f4a5ee8` arrive through main merges.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0 at origin/main dc0facbae7 (ev/merge_tree.txt).
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are absent from the three-dot diff.
- RESULT optimality at head, Haswell: `ALL 95 OPTIMALITY CHECKS PASSED`. `stop-prod 80.22`, `stop-rule 81.60`, and every `dhw_seed_gap` reads +0.000000. The headroom check is ok (ev/optimality_head.log).
- RESULT A2 reproduced (body's way (a)): b1b40f8de5's production patch applied to the head (ev/mutant_seed.diff) gives `1 of 95 OPTIMALITY CHECKS FAILED`. The one red is `the production stop rule (ftol) buys a materially better plan [ftol 1e-6 80.22 vs loosened 1e-3 both sites 78.47 (-2.23% gap, bound 0.84%)]`, and `dhw_seed_gap[flat] f_prod=108.459112 candidates=8`, matching H1 and A2 to the digit, on Haswell (ev/optimality_seed.log).
- RESULT headroom check (M2) kills its mutant for its reason: dropping `np.minimum(..., headroom)` in `ranked` (ev/mutant_clip.diff) gives `1 of 95 ... FAILED`, `every start of the DHW path's space set lies inside the DHW charge's headroom [a start exceeds the headroom by 2.000 kW]`, and nothing else red (ev/optimality_clip.log).
- RESULT gate20 (the block) on four kernels: ev/optimality_gate20_kernels.log; Haswell alone: ev/optimality_gate20.log.
- RESULT CI: `merge_train.py classify ee1f4a5ee8 --pr 4240` read `rc=3 WAIT ... pending: gate red: none` on every poll to 14:05 UTC (ev/classify_last.txt). A blocked verdict does not wait on it. `review_packet.py` refused head-ready because classify was unreadable through GraphQL at render; the REST-backed classify loop read WAIT.
- Not re-derived: K4 on SkylakeX, Sandybridge and Nehalem for the probe (round 1 read Haswell), R1/R2 (owner replay), and S1-S3 (stress re-scale), because the block makes the raise's figures moot until re-derived. The A2 run reproduces Haswell only. The body's SkylakeX red was not re-run.
