# Design: R11-MUTPIN-sysid — classify every unpinned mutant of sysid.py

Base `8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a` (= `origin/main` at read; no predecessor, `after: []`).
Drained kit: `seats/sysid` at `ea7829e1cc939057c1f167580b6503b335f1ed82`, run head `004f30d3f5`.

## 1. Scope, re-measured at the base

Enumerator: `mutation_table.unpinned_sites(load_budgets(), inventory([custom_components/heatpump_optimizer/sysid.py]))`
run **from the repo root**. From `tests/`, `inventory` keys every site `../custom_components/…`, no
disposition matches, and the count reads 376/376. At the base it gives **41 sites** (CMP_BOUND 27,
GUARD_OFF 7, CLAMP_DROP 5, RETURN_DEL 1, BOOLOP 1) on **33 anchors**.
- 5 are the drained GUARD_OFF kills (`pins.json`: 036bc6d8, d2773033, e0931a59, ebe7af8b,
  72abb7dd). All are `killed_by: tests/guard_pins.py`, and `apply_drained` lands them.
- 36 are the box's survivors. The only sysid.py commit between `004f30d3f5` and the base is
  eccfb611d4, which removes one import line (49). Every survivor sits one line lower, keeps its
  text and keeps its anchor. None moved out of scope, and no other PR pinned one.
- Register `tests/mutation_survivors.json` holds **6** sysid rows at the base, not 5. f55b7c97
  (line 161, head 3f27f27d) arrived after the brief was rendered. It is in scope (row 2 below).

## 2. Owning seam

Production owner: `custom_components/heatpump_optimizer/sysid.py`. **No production line changes.**
Test owner: `tests/guard_pins.py`. It is the only closure driver holding sysid pin sections
(R11-D3-PINS-sysid A1–D, R11-RECUT-sysid), it is the driver the drained kills name, and its
closure in `tests/closures.json` contains sysid.py. Ledger rows go under
`tests/mutation_ledger/killed_by` and `tests/mutation_ledger/survivor_triage`. Add one
section, `# --- R11-MUTPIN-sysid`, immediately above `def main()`, with checks registered
through `_money_safe` like the A1 section. No second owner is needed.

## 3. Per-site plan (36 sites → 23 killed, 13 equivalent, 0 gap)

I measured each "kill" and "equivalent" in a designer spike. The spike copied the tree,
applied the exact `old→new` from `inventory`, and diffed the probe output against the original.
Lines are at the base.

| line | anchor | mutant | state | the check (behaviour pinned), spike evidence |
|---|---|---|---|---|
| 151 ×2 | 7e3f92fd | `<=`→`<` ua / capacity | kill | `_predict_step_excursion` with ua=1e-9, then capacity=1e-9, returns (inf, inf). Mutants: (0.32, 0.32) and (17.0, 17.0) |
| 161 | f55b7c97 | drop max | kill | step 0 kW, so the room only cools. Pins peak ≥ final. Orig 1.307/1.307, mutant 0.667/1.307 |
| 881 | 32465940 | `<`→`<=` | kill | `_lm_solve` takes no step that does not lower the cost. Residual `[round(x0, 1)]` from x0=0.95−5e-7 returns x0 unchanged. Mutant 0.9499906 |
| 883 | eb89783b | drop 1e-12 floor | kill | the floor bounds a barely-seen parameter. Residual `[x0**3, 1e-7*x1**3]` from (1, 1), max_iter 60: x1=6.8e-4. Mutant 3.2e-7. Assert x1 > 1e-4 |
| 887 | 5bc864cc | `<`→`<=` | kill | a step of exactly 1e-10 does not stop the solve. Find c by `np.nextafter` search so the first step of `[x0−c]` from 0 is exactly 1e-10 (found 1.0100000000000101e-10). Orig cost 8.9e-30, mutant 1.0e-24. Assert cost < 1e-26 |
| 925 ×2 | f262c256 | `<=`→`<` | kill | `_slab_refusal` at ua=1e-6 and at room_cap=1e-6 gives reason "fit gave implausible signs". Mutants: "…outside plausible bounds" / None |
| 927 ×2 | ebe7af8b (CMP) | `<=`→`<` | kill | `_slab_refusal(0.2, 2.0, g, 8.0)` returns None at g=−0.5 and at g=2.0. Mutants refuse on gains |
| 1111 | 7e1c5191 | `<`→`<=` | kill | `_one_state_ua_halfwidth` with s_noise 0.0 gives 0.0. Mutant inf |
| 1256 | 950dc213 | `>`→`>=` | kill | the hold is 0 where the plant's rollout does not respond to heat. Patch `sysid_mod._valve_drive` (precedent: A2 patches `_held_state`) for its first two calls so r0=0.0 and r1=1e-12 (an exact difference), and assert the halfwidth equals the r1=r0 case. **Not spiked.** If the patch cannot isolate those two calls, record equivalent on every float input with a measured search, as in the dhw_charges precedent |
| 1925 | 1d68a67f | drop cop floor | kill | sizing at cop 0.05 equals sizing at cop 0.1. Pick max power so q_max does not fit: the spike's 6 kW fits at both cops (6.0/6.0), so raise it until the two runs differ |
| 1945 ×2 | 3896349a | `<=`→`<` | kill | an excursion exactly at the bound fits. Patch `_predict_step_excursion_plant` to return (full, full) with full=`cfg.max_excursion_c`. Orig 6.0, both mutants None |
| 1956 | 508ee035 | `>`→`>=` | kill | the bisection stops at 0.01 kW thermal. Use a fake predictor that fits only q ≤ 0.005, so lo stays 0 and hi halves exactly (q_max a power-of-two multiple of 0.01). Orig None, mutant 0.005. My threshold of 0.3 moved lo off zero and showed no difference |
| 1978 | d11be060 | GUARD_OFF | kill | guards only the sizer's DEBUG line comparing the one-state prediction, the last consumer of `_predict_step_excursion`. Capture the `sysid_mod.__name__` logger at DEBUG and assert "one-state exponential predicted" is emitted when a step is sized |
| 1992 | 99ddf8d0 | `>`→`>=` | kill | `_over_excursion` is False at an exactly-equal move. Needs dyadic values: base 20.0, room 20.5, max_excursion_c 0.5. At 0.8, abs(20.8−20.0) is not 0.8 and nothing separates |
| 2050 | d7b0d9bd | `>`→`>=` | kill | `_unadoptable` with one SETTLING row returns None. Mutant raises IndexError |
| 2197 | 9ba168ba | GUARD_OFF | kill | a completed fit logs INFO "System identification complete". Capture the logger. `logging.disable(CRITICAL)` at guard_pins.py:1770 "logging.disable" must be scoped off for this check |
| 2362 | 8ea824b2 | `<=`→`<` | kill | reachable tie: a gap of 3600 µs is exactly 1e-6 h (`utc_elapsed_seconds`, scanned 3595–3605 µs). On `_sidA1_first_order`'s series (seed 1000), duplicate the 4th usable sample 3600 µs later. UA moves 1.6e-7 rel on the original, 2.1e-4 rel on the mutant. Assert relative change < 1e-6 against the undoubled run |
| 2552 a | 9174794d | `>=4`→`>4` | kill | the drift-span tempering applies. Seed-1000 confidence: orig 0.60272, mutant 0.76668 (1e-3 rel tolerance, as A1) |
| 2590 a | 0eeb79b8 | `>`→`>=` on ua_ss | kill | a heat-sink house (gains −0.1 kW, noise-free, otherwise A1's plant) clips gains to 0, so ua_ss=0. Orig completes, mutant refuses "sensor drift collapsed into heat-loss" |
| 350 | ccc76a52 | `>`→`>=` | equiv | splits only on a 1e-12 h remainder. Measured: step_hours=1e-12 with q 5 / 1e3 / 1e6 kW gives (0.0, 0.0) on both, because the room moves below one ulp in that step (heat lands in the slab) |
| 2136 | 440ee7e3#3 | RETURN_DEL | equiv | `abort` sets PHASE_ABORTED, so execution falls past the STEP and RELAX branches to `step()`'s own final "return None" |
| 2323 | 6d84603f | drop dof floor | equiv | `identify` refuses fewer than 5 rows and builds 4 columns, so dof ≥ 1 |
| 2381 | 79ab3a2f | drop max | equiv | n_rows ≥ 5, so n_rows−1 ≥ 4 > 1 |
| 2382 ×2 | f030484a | `>`→`>=` both | equiv | a: sigma2 = 0 makes the second conjunct 0 > x/9 false for any variance x ≥ 0. b: the tie sigma2 == x1_spread2/9 is between a second-difference sum and a variance of solved data. Record a measured search, per the dhw_charges precedent |
| 2412 | e3918152 | `>`→`>=` | equiv | at sigma2 = 0 the mutant subtracts exactly 0.0 from gram and rhs |
| 2470 ×2 | 036bc6d8 (CMP) | `<=`→`<` | equiv | the tie needs a normal-equation coefficient exactly 1e-6. Measured search, as 2382 b |
| 2485 | b175344d | `>=3`→`>3` | equiv | solution has 4 rows (main path) or 2 (fallback), never 3 |
| 2531 | e0931a59 (BOOLOP) | `and`→`or` | equiv | drift is not None ⇔ 4 columns: the fallback sets both drift None and `a[:, :2]` |

**Anchors whose two mutants have different fates (9174794d, 0eeb79b8).** The b mutants
(`excursion >= 1e-9`; `/ua >= 0.10`) are float ties of solved quantities, equivalent by
measured search. The ledger holds one disposition per anchor, and `pin_reverification`
re-drives per site. So a `killed_by` row prints PIN NOT REPRODUCED whenever the nightly
draws a b site. Record `killed_by` (a live kill exists) with a reason naming the b mutant's
equivalence and its search. A `survivor_triage` row would misstate a. Both other options
were tried and lost:
- constructing the b tie is unreachable through samples;
- patching numpy inside `sysid_mod` would pin a fake, not the code.

`Carry: R11-MUTATION-SURVIVOR-ROUTING` (not-started; owns `tests/mutation_table.py`): the
ledger cannot record per-mutant verdicts on a shared anchor.

## 4. Alternatives rejected

- **Gap verdicts for the float ties.** Rejected: the repo already rules exact-float ties
  `equivalent` with a measured search (`dhw_charges.py` CMP_BOUND d335b51b, f5054d73), and
  2362/887 showed that "tie" is not "unreachable". A tie is equivalent only once its search
  fails.
- **Recorded golden constants for the solver kills (881/883/887).** Rejected: they are
  BLAS-fragile (CLAUDE.md rule 3). Each assertion above is a relation or a threshold with 10×
  or more margin.
- **One test per anchor through the full arm/step protocol.** Rejected: 40 rollouts against
  one. Direct calls pin the same lines at a fraction of guard_pins' recorded seconds.

## 5. Evidence plan for the fixer

1. Extract `seats/sysid` from ea7829e1cc and run
   `apply_drained(<dir>, HEAD, drain_changed(<head>, HEAD))` from `tests/`. Expect 5 rows,
   none dropped (the drift is the one import line).
2. Per kill: `tools/audit/seat/mutant_run.py --spec` shows the check killed after and alive
   before, with its NULL mutant surviving. Then `mutation_table.py --anchor <key>` on every
   two-mutant anchor, to confirm both sites.
3. Null control: every new check passes on the unmutated base. Goldens are byte-identical,
   and no claim file is touched.
4. Before handoff: the round's `vacuous_probe.py`. Answer each rule A/B/C line.
5. Body: kill rate = (5 + 23) / 41 killed, 13 equivalent, 0 gap. Before/after: unpinned at
   base 41 → 0, from the step-1 enumerator.
6. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <BODY>` only. Rewrite
   `## Red checks` to `tests / mutation`.

## 6. D12 matrix

The diff is tests and ledger only, so no D12 axis changes behaviour. Buffer, secondary heat,
mixing valve, DHW, control surface, every optional sensor, emitters, zones and cooling each
row **unchanged**. The null control covers the whole matrix: sysid.py is byte-identical,
goldens are byte-identical, and unconfigured keys behave as before. The new checks exercise
the single-zone, non-throttling cell. The sizer sites (1925–1978) read `_two_zone_plant`
and `_valve_drive`'s mixing-valve branch, but none of the 36 mutants sits on those branches
(TWO_ZONE_SIZING_HEADROOM_C's CONST is already triaged gap 4f28d695).
`Carry: dismissed: no D12 gap reached by a test-only diff.`

## 7. Hot files, serial position

Hot files: `tests/guard_pins.py` (shared with the fabric/inputs pin sections: append-only
merges) and the two ledger row files. No `after` edge, size L, one PR (~40 checks, ~400
lines). Split by anchor batch only if review asks.
