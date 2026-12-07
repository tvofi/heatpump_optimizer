Question: the ruled variant m (mandate 6893738184: two-zone DHW set re-anchored, one-zone set main's, five starts) closes D0-s1-01's finder cells but turns tests/optimality.py red on all four kernels in two places, one of them a shipped-objective regression on a two-zone DHW cell. No five-start two-zone set measured below closes both finder cells without regressing that cell or the wood-unsensed D12 row. Which do you rule? (1) Ship m and accept both reds: #921's stop-rule check and the D0-s1-01 section's wood-coil-unsensed row, with the #921 cell's shipped objective +0.797 (+0.75 %). (2) Allow a sixth two-zone start (main's set plus the thermostat anchor(s)), which the ruling's "five starts, no budget raise, no allowance rows" refuses. (3) Close the group as not fixable within main's work at five starts.

Seat: fixer-r11-reintake-dhw-seeds-r3, group R11-REINTAKE-dhw-seeds, PR #4174. Code tip dbfa6e50d5 on refs/heads/handoff/r11-reintake-dhw-seeds-r3: r2's tip 5fbc6138c2 with origin/main 7c3931e760 merged in (merge-base 7c3931e760), variant m in `_space_starts` (two zones [guess, PR(G), PR(0.2E), PR(0.35E), off]; one zone [guess, PR(G), H/2, PR(0.35G), off], main's set), the DHW path handing it `dhw=(headroom, G)`, G = sum(min(init_base, headroom)) dt as main computed it. tests/stress.py and tests/stress_budgets.json byte-identical to origin/main. No budget raised.

The refusing measurement. `OPENBLAS_CORETYPE=<k> OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/optimality.py`, head (dbfa6e50d5's tree) and merge base 7c3931e760 with the head's tests/optimality.py copied in, each kernel:
- head, every kernel: `FAIL the production stop rule (ftol) buys a materially better plan [ftol 1e-6 83.27 vs loosened 1e-3 both sites 83.10 (-0.21% gap, bound 0.84%)]` (Haswell, Sandybridge 83.27; SkylakeX 83.30; Nehalem 83.35). Base, every kernel: ok, production 80.22, loosened 81.60.
- head, every kernel: `FAIL DHW wood-coil-unsensed` f_prod 111.212520 vs challenger 111.156625 (Haswell; +0.0559 on all four). Base: gap +0.000000 on all four (111.156625 Haswell).
- the finder cells: head gap +0.000000 on all four (winter_typical 87.776365, winter_moderate 106.856303 Haswell); base +0.758088 / +0.230915 (Haswell), +0.603 / +0.216..0.463 elsewhere.
- `FAIL DHW flat` on Nehalem at head and base alike (pre-existing, not this diff).
- totals: head 2 of 93 failed (3 on Nehalem), base 2 of 93 (3 on Nehalem), different checks.
The #921 cell's shipped objective (not score_plan's priced space cost), `_dhw_setup(True, price="winter_moderate")` solved once, Haswell: head 107.265778, base 106.468952; DHW energy identical (7.6027 kWh), space energy 69.93 -> 72.13 kWh.

Two-zone five-start sets, shipped OptimizationResult.objective_value, Haswell, one zone left at main's set in every row (scratch driver monkeypatching optimizer._space_starts; `main` is main's set through the same driver, which reproduces the base's c921 figure to 6 digits, its null control):
  set (two-zone, between guess and off)  winter_typical winter_moderate c921      wood-unsensed flat2z/priced-stops/wood-coil
  main [PR(G), H/2, PR(.35G)]            88.534453      107.087218      106.468952 111.156625    unmoved
  m    [PR(G), PR(.2E), PR(.35E)]        87.776365      106.856303      107.265778 111.212520    unmoved
  n    [PR(G), H/2, PR(.35E)]            87.776365      107.087218      106.468952 111.212520    unmoved
  o    [PR(G), H/2, PR(.2E)]             88.817030      106.856303      106.468952 111.212520    unmoved
  p    [PR(G), PR(.35E), PR(.35G)]       87.776365      107.117280      107.265778 111.156625    unmoved
  q    [PR(G), PR(.2E), PR(.35G)]        88.534453      106.856303      107.265778 111.156625    unmoved
Reading: dropping H/2 costs c921 +0.797; any 0.2E/0.35E anchor beside H/2 costs wood-unsensed +0.056; no five-start row closes both finder cells and leaves c921 and wood-unsensed at main.

What holds at the tip: flat-fee null control (tests/features.py `# --- #1 null control` block, features_block.py) ok on SkylakeX, Haswell, Sandybridge, Nehalem (`cloud-setup.sh --kernels`: red on none). `env_drift.py --all 7c3931e760` (Haswell): NO UNCLAIMED DRIFT, 56 scenarios, with r2's four claims withdrawn (claimed_drift.txt byte-identical to main). tests/features.py's cold-start block (#224 stage 3) rewritten for m: one-zone set, two-zone set and space-only set pinned by literal starts; `mutant_run.py --probe` PROOF on optimizer.py 2178 LINE_REVERT, 2219 GUARD_OFF, 2220 STMT_DEL/CONST_SWAP, 2235 CONST_SWAP, 2239/2243 STMT_DEL, 2240 CMP_BOUND/CONST_SWAP, 2246 GUARD_OFF/CONST_SWAP, 2247 CALL_DEL/CONST_SWAP; 5674 LINE_REVERT/STMT_DEL and 5934/5942 STMT_DEL killed by the D0-s3-02 block. The four stale `_space_starts` pins are deleted.

Not done at this stop: `tests/structure.py` reads `FAIL class_excess_loc 16967 > 16966 (+1)` and `FAIL module_excess_loc 21669 > 21661 (+8)` against main's budgets (unpaid; the payment depends on the ruled set); the owner replay cost against 589.7; the D0-s1-01 section of tests/optimality.py still holds the wood-coil-unsensed row as a hard check; prepr.sh; body_push.sh.

---

Second stop: `bash tools/audit/seat/body_push.sh r11-reintake-dhw-seeds-r3 BODY.md` refuses the code tip dbfa6e50d5 with REVIEW-PACKET. Its last lines:

    review_packet: REFUSE structure: tests/structure.py refuses the head merged with main: message: main's history keeps it and never a pull-request body.
    review-packet handoff: no group at dbfa6e50d596, 0 live, 0 dispatched carries, 1 refused
    body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
    body_push: REFUSED REVIEW-PACKET
    body_push: refused body kept at handoff-wip/r11-reintake-dhw-seeds-r3-body 2ee6ea8da016c268c02c5727e38cacc9fd566ef0

The refusal is the structure ratchet above (`class_excess_loc` +1, `module_excess_loc` +8 against main's budgets). Its payment is code in `_space_starts`, whose shape the ruling decides, so it was not paid here. The predictor passed this head (no PREDICTOR refusal); fill-red wrote `tests / mutation` for 7 unpinned sites under `## Red checks`.
