# D7 M1 coverage (baseline 20d2f3a9e5)

Enumerator: `ls custom_components/heatpump_optimizer/*.py` (128 lines; `find ... -name '*.py'` also reads 128,
so there are no subpackages). Universe: 128 module cells x M1. M7 was not in this assignment.

## Examined

- **(1) Readings: all 128 modules** -> `readings.tsv` (128 rows, 20 columns), from structure.py's own functions;
  the closure proof is 11/11 (`harnesses/m1_readings.py`, CLOSE lines). Per-module attribution is exact for every
  per-module counter. duplication_copies (3) is attributed to the sorted-order members past the first.
  coordinator_attrs/multiassigned, seam_cut_total and name_kept_members are coordinator-wide or package-wide, not
  per-module, so they have no per-module column (their whole-tree values are in the baseline readings).
- **(2) Counters tested by plant (both readings run):**
  - functions_cc_over_15/25, max_cc: 10 spelling pairs plus a nested-def census. Held (non-findings).
  - methods_over_150/200, max_method_loc: decorators, docstrings, nested defs. Held.
  - class_excess_loc / max_class_loc / module_excess_loc: plain vs same-module mixin vs new-module mixin, on the
    coordinator and on HeatPumpOptimizer. Finding 1.
  - coordinator_attrs / coordinator_multiassigned_attrs: mixin (finding 1) and seven store spellings (finding 2).
  - seam_cut_total: six read spellings (finding 3); mixin arm +0 in all arms, not differential.
  - const_modules_over_50: four spellings (finding 4).
  - duplication_copies / in_function_copies: annotation respelling plus control function (finding 5).
    Interleaving is documented as C3-only (non-finding).
- **(3) Archscore-only metrics**: params_over_10, private_cross_module, layer_violations, shared_inplace_writes,
  reflective_writes, computed_attr_access, each planted, structure.py read and gate.decide run. All gated
  (non-findings). The new ungated paths found are the ones in findings 1, 2, 3, 4 and 5, each of which escapes
  BOTH structure.py and the arch-score gate.

## Not reached

- name_kept_members (37, nonzero) was not plant-tested: it was not in the assigned counter list.
- in_function_copies under the annotation respelling was not run as its own arm. It shares
  normalized_window/function_windows with duplication_copies, so finding 5's property covers it; the
  control_annotated arm shows only that an in-function repeat *surviving* annotation is still read.
- seam_cut_total beyond the six read spellings: write spellings, alias chains and helper hand-offs were not
  re-run. seam_self_check already carries a large spelling table.
- Respellings that change logic shape (loop vs comprehension, swapped comparison operands, keyword-argument order)
  were not planted for the clone census: they are rewrites rather than null respellings, and the annotation arm
  was taken as the representative.
- M7 cells: outside this assignment.
