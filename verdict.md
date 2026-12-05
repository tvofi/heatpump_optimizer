Fix review: blocked 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 class-open: axis d12 unenumerated (e.g. combi store buffer_exo_kw with the source on)

bus-nonce: 5ab96621e1f8c66b2312abceff585f1c

Round 1 of this review at this head.

## Block

1. `class-open: axis d12 unenumerated`. This PR changes `custom_components/`. Under the owner order of 2026-12-04/05 and `fixer.md` step 17, the PR must carry D12's combination matrix over every axis it reaches, test each row's behaviour, and show the null control. Neither the body nor the approved design note (4f7c96badd, written before the order) has that matrix; neither says "D12" or "matrix". The kernel argument this part adds reaches these axes: mixing valve, layout, zones, buffer, DHW, secondary heat and free heat. `tests/features_model.py` exercises some rows: single and two zone; valve and no valve; `valve_upper_direct_slab`; `two_tank_4way`; a 750 L and a 35 L buffer; and the hot-water walk with zero hot-water power. No matrix encloses those rows, and these reachable rows have no committed check:
   - the combi store, where `buffer_exo_kw` travels with `source` in `simulate_step` (thermal_model.py:4042/4062) and in the batch twin. The design's note n3 routes the hot-water figure to part 2, but this part already reaches the kernel row.
   - free heat (`external_heat_kw`) together with a source. The "free heat parity" arm runs without a source.
   - the hot-water walk with non-zero hot-water power, where the diverter takes the pump while the source lifts.
   - single zone with a wood tank configured. The layout resolves to `single_tank_valve` and the source lifts. I ran it: 10.3668 kWh both with and without the wood probe (ev/hand_mutants.txt). The run asserts nothing, and D7 refuses the mode with the wood group only from part 3.
   - cooling, control surface and the optional-sensor axes are not reached by a kernel-only part with no production caller. The matrix should state that, not leave it out.
   To close: add the matrix to the body (or to an amended design note), give each reachable row a check, and keep the null row. Goldens byte-identical and both claim files untouched are already shown.
2. `mutation-vacuous` (round note R11-RCA-MUTATION-VACUOUS). `vacuous_probe.py --head 6afe7c97e4 --base 7eec6bb935 --body <PR body>` prints `FAIL -- rule A 0, B 0, C 21`, and the body answers none of those 21 line reverts (ev/vacuous_probe.txt). I drove every one of them at the head. None survives (ev/line_reverts.txt): each is killed by `tests/features_model.py` or `tests/features.py`, most by a `NameError` on the renamed helper, `thermal_model.py:3726/3913/3914/4013/4025/4042/4062/4610` by `1 of 49 FEATURE CHECKS (MODEL SEAM) FAILED`, and `optimizer.py:5275/5515/5989` and `dhw_planner.py:824` by `tests/features.py`. Closing this means recording each line's killed-by in the body; no code change is owed.

## Findings

- The body's hand-owed mutation counts are stale. At this head, dropping `* spread_ratio` fails 5 checks, swapping the share numerator `np.minimum(tank_c, lift_c)` for `tank_c` fails 4, and removing the capacity clip fails 4. The body says 3 each, taken at 56ac96979a. The kill holds; only the figure moved. Carry: R11-OUTSIDE-HYBRID-SOURCE
- D12 rows outside this part's scope: the source's interaction with the combi hot-water figure (n3), the cooling axis, and the control-surface axis. These belong in parts 2 and 3's matrices, each re-measured at its own base. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT head: PR head read live `6afe7c97e4f808a7a50b7463b8b1e4163e252ef1`, the same as the measured head (ev/HEAD.txt).
- RESULT ci: `merge_train.py classify 6afe7c97e4 --pr 4106` printed `GREEN 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 pending: none red: none` at the start of the review and again before this verdict (ev/classify.txt). There are no owed reds, so no `## Red checks` answer is due.
- RESULT merge: `git merge-tree --write-tree origin/main 6afe7c97e4` exits 0. `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt).
- RESULT harness: `dev/audit/harnesses/r11_outside_hybrid_source.py` (sha1 11241877d3…, the same as the body) at the head. The share kernel matches the water-side balance to within 7e-16. The spread row −0.705882/−0.023529/+0.488235 and the hold row 1.000000/0.736181/0.481908 move under their perturbations. The single-zone null and two-zone null both read 0.0e+00, with the track None. The cap rows match the body figure for figure (17.693/17.208/15.734/11.748/4.700 kWh; two zone 31.751/31.694/22.500/11.250/4.500 kWh; rooms as quoted) (ev/harness_head.txt). This is the fixer's harness: an outside request has no finder.
- RESULT null at base: not re-run. The body's ImportError at 37086c73d8 is consistent with `valve_store.py` being a new file.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, and `ALL 49 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels_features_model.txt).
- RESULT hand mutants: the three mutants the body names are killed (counts in Findings). My own denominator mutant `span_k + 1.0` is killed, 6 of 49 (ev/hand_mutants.txt).
- RESULT untouched: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` and both claim files show no diff over `git diff 7eec6bb935...6afe7c97e4`.
- RESULT structure: `class_excess_loc` 16995→16975 and `module_excess_loc` 21671→21494 both move down, which the law's move from `thermal_model.py` into the new `valve_store.py` earns. The body quotes `dS +0.0000 NULL` for the architecture score; I did not re-run it, and CI's `arch-score` is green.
- RESULT COP signatures: not re-derived by this seat.
- Not re-run: the gate and the mutation table. I cite CI's runs, which are green at this head.
