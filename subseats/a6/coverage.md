# Coverage: D7 M7, clone and size family (Python only), finder sub-seat a6

Baseline 20d2f3a9e5, WT `wt-a6` (detached). Nothing was committed or pushed. The WT is reverted
(`git checkout -- .`; `score.py --diff HEAD` reads `dS +0.0000 NULL`, `score_reverted.txt`). The only
untracked path left is `WT/harnesses/` (copies of this seat's harnesses).

## Examined

- **The enumerator.** `harnesses/enumerate_clones.py` lists every instance behind duplication_copies
  (7 groups, 16 members, 9 copies), shape_copies (10 classes, 29), literal_clone_copies (38 classes, 107) and the
  top 40 coord_footprint contributors (2518 = class 1940 + 160 charged functions). It calls the metric modules'
  own functions on the flattened tree, every counter on. `harnesses/dup_windows.py` prints each duplication group's
  shared windows with file:line. The outputs are `enum_baseline.txt` and `dup_windows_baseline.txt`.
- **duplication_copies, all 7 groups.** 5 have a sound move, each prototyped and green (P1 coordinator reader,
  P2 objective grid draw, P3 InputReader recorded begin, P4 tariff kernels with 3 members, P5 thermal twin laws, batch out of
  3). 2 are non-findings: the optimizer solve paths and the trajectory preambles (`nonfindings.md`).
- **shape_copies, all 10 classes.** All are non-findings for M7, because the weight is 0 and no move can read dS > 0. Two
  real duplicate rules (battery soc, the optimizer's nested cap helper) are noted as review notes.
- **literal_clone_copies, all 38 classes.** services validators (P6, -12) and wood_fuel no-advice (P7, -3) were
  prototyped. All others are dispositioned in `nonfindings.md`.
- **coord_footprint.** Top contributors listed. No M7 move: the footprint charges logic, not copies. Every prototype
  is held flat at 2518.
- **Scores.** Each prototype was scored alone in WT with `python3 tools/audit/archscore/score.py --diff HEAD`: P1 +1.3570,
  P2 +1.3570, P3 +1.3570, P4 +2.8741, P5 +1.3570, P6 +0.1699, P7 +0.0406, all IMPROVES and admissible.
  **Combined (all 7): dS +12.0176 IMPROVES**: duplication_copies 9 -> 3 (+11.8019), literal_clone_copies
  107 -> 92 (+0.2157) (`score_combined.txt`). The combined gain exceeds the sum of the parts because of the log ratio.
  Reverted: +0.0000 NULL.
- **Harness.** `harnesses/m7_prototype.py <patch>` applies a patch to a temp copy and prints the before and after
  readings (`harness_results.txt`). The null control (`--null`) reads 9->9 / 107->107 / 29->29 / 2518->2518.
- **Behaviour tests.** These ran from git-archive copies of the baseline (`base-a6`) and of the patched tree (`comb-a6`,
  then `comb2-a6` with the final patches), with GOLDEN_MODE=strict and threads pinned. Counts are `ok` lines, and the summary line where the
  script printed one:

  | script | baseline | combined |
  |---|---|---|
  | block_duty | 282 PASS | 282 PASS |
  | edge | 23 PASS | 23 PASS |
  | features_actuation | 206 PASS | 206 PASS |
  | features_cycle | 3 PASS | 3 PASS |
  | features_dhw | 29 PASS | 29 PASS |
  | features_inputs | 157 PASS | 157 PASS (final patches) |
  | features_model | 256 PASS | 256 PASS (final patches; 254 + 2 FAIL before P5's census update) |
  | features_surface | 828 PASS | 828 PASS (final patches) |
  | manual_plan | 159 PASS | 159 PASS |
  | config_flow_steps | 1039 PASS | 1039 PASS (final patches) |
  | wood_advisor | 28 PASS | 28 PASS (final patches) |
  | guard_pins | 606 PASS | 606 PASS |
  | finite_boundary | 138 PASS | 138 PASS |
  | optimality | 97 PASS | 97 PASS |
  | features_plan | 354 PASS | 354 PASS |
  | features | 1 of 6488 FAILED (see note) | 1 of 6488 FAILED, the same check |
  | golden.py (strict) | fails vs fixtures (env) | byte-identical output to baseline |
  | structure | budgets at baseline | no breach; 5 rows improved (rc=2 "improved, not recorded") |

  The rows not marked "final patches" ran on `comb-a6`, built before three edits that change no behaviour: P1's call
  sites joined onto one line and its docstring shortened; P3's helper moved from an InputReader method to a module function
  with the same body; P5's docstrings tightened and the features_model census taught the new law. Every script those
  edits reach (features_inputs, features_model, features_surface, structure, config_flow_steps) was re-run on the final tree
  (`comb2-a6`, `m7_combined.patch`).

  The one `features.py` FAIL, "the path that proceeds still stamps a resolvable recorded_at (#363)", with
  `recorded_at = 'unknown'`, fails identically on the baseline copy. It needs a 40-character git SHA, and an archive copy
  has no `.git`. It is an artifact of the copy, not of any patch.

## Not reached, and why

- **stress.py** was not run. It needs the gate lease, and its production-call and CPU channels measure the machine, which
  is shared with other seats (load average 9-11 on 4 cores during this sweep). P4 and P5 each add helper calls inside
  hot loops (P4: one per bisection iteration; P5: two per two-zone step and per batch sub-step). A fixer must run
  stress.py under the lease before claiming them.
- **golden.py** fails in strict mode on the **baseline** copy in this environment (BLAS drift, as CLAUDE.md rule 3 says), so it
  cannot certify against the fixtures. As a same-environment stand-in, the baseline's and the combined tree's golden.py
  output were compared: they are **byte-identical** (425 lines each, `diff` empty). Every golden scenario computes the same
  values with and without the patches. env_drift.py itself was not run.
- **Mutation ledger.** P4 moves the `np.clip` and logistic lines that some `tests/mutation_ledger/*/tariff.py/_smooth_topk_sum*`
  anchors name. features_surface and guard_pins, both of which read the ledger, passed on the combined tree, but a
  `mutation_table.py` re-anchor pass was not run.
- **Unprototyped literal candidates.** The config_flow text-selector factory (+0.097), which needs either the lines paid in
  config_flow (2066 lines, module_excess at zero headroom) or the two uncalled `_multiline_text` references re-pointed.
  The per-quantity `_number` selector constants in config_flow, and the clock idioms, were also left unprototyped for time.
- **The other checks** in the 37-script closures of the touched modules (backtest, validate, golden in drift mode,
  card*.mjs, entities, doc_claims, typing_ruler, solar_alignment, cycle_lane, boost_*, assistant, debug_collect,
  deployment_shape, plan_view, harness_headers, env_drift) were not run, for time on a contended host.
- **M1 (structure.py metric coverage)** is not this sub-seat's assignment. It was not examined beyond confirming that
  structure.py's duplication_copies (3) and vector.py's (9) are the same census at gap 0 versus the gapped window.
- No security or privacy matter was met.
