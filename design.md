# R11-ARBITER-PLANT: design note (architect note, extended)

Read at origin/main `b34a7a2386` (no predecessor: `after` is empty), and at the PR heads #3907
`9b009b7453` and #3933 `d45d09c27b`. Spike instruments and their outputs are on this ref at
`3a7469572f`, under `spike/` (the prototype output in `spike/prototype/`); they never merge.
Re-derive every figure at the stage's own merge base.

## 1. Owning seam

One new test module owns the shared fixture plants: **`plants`**, in `tests/` (the file does not exist tests/plants.py
at base; the prototype `spike/extract.py` writes it). The name is constrained by
`dev/audit/harnesses/features_freeze.py`: a `tests/features_*.py` name is a seam script, and a module
whose last import component is `features` is refused when a seam script imports it. Callers:
`tests/features.py` (one header import) and the seam scripts (today `tests/features_plan.py`). No
production module changes; `tests/seam_map.json` maps coordinator methods only and does not apply.
Precedent and classification: `tests/worker_deadlines.py` (#3232) — `NOT_A_TEST` in `tests/closure.py`,
both skip lists in `tests/run.sh`, and a member of the measured closure of every script that reads it
(`tests/features.py`, `tests/doc_claims.py`, `tests/entities.py`, plus `tests/features_plan.py` here).
**Closure, never INERT**; closures are recorded on Linux or by the closures autofix.

## 2. Shape

**The plant is what another span reads.** The local seat's rule moves every family-named statement:
253 statements, 1966 lines, even after R6 below holds back nine values that would run code at
`import plants` (`_hsr_sel_masks` runs `_run_plans`, `_mr_built` builds a golden, `_hsr_live`
constructs a coordinator, `_pa_bound` and `_pa_wa` draw from `_PA_IDS`;
`spike/measure_family_b34a7a2386.txt`). `spike/cross_span.py` shows the names of 224 of the 253 are
read only in their own span (`spike/cross_span_b34a7a2386.txt`). A statement read only in its own
span travels with that span when it moves; it is not plant. Rules
(`spike/plant_closure.py`):

- R0. Seeds: the names another span reads (`cross_span.py --seeds`), plus every name a target span's
  prelude binds by a non-import statement (`spike/fast_prelude.py`), plus a seam script's same-text
  copies (`spike/dup_scan.py`). Candidates are seed defs, classes and values (`--only`).
- R1. Targets: pump-duty arbiter, R11-SEAM-actuation-release, the arbiter's P1/P2 span,
  R11-OWNER-FROST-HOLD, R11-OUTSIDE-HONEST-STARTS-RUNS, START-APPROACH at #3907's head, DRAW-MAP part B
  at #3933's head.
- R2. Imports never move; the `plants` module carries its own; `x = importlib.import_module(...)` is an import.
- R3. A candidate reading a test-bound global that does not move stays, with its readers (fixpoint).
- R4. A name bound more than once is re-imported at its old site (`from plants import X  # noqa: E402`).
- R5. One binding per name: of the two `_t2_coord` defs only the later (reads `_T2_DATA`) moves.
- R6. A value calling more than a plain-value constructor stays (would run at import).
- R7. A seam-script copy is replaced only if every global it reads resolves to a same-text binding:
  `_ds_split` is same text but builds `_DsArb`, which differs in `tests/features_plan.py`, so it stays.

Result (`spike/measure_b34a7a2386.txt`, `spike/symbols.txt`): **60 statements, 61 names, 367 lines
from 12 spans**; R6 and R3 keep none; R4 re-imports `_t2_coord` once. `tests/features.py` loses
statements and gains one `from plants import (...)` before `R = Results("Feature modules")`;
`tests/features_plan.py` swaps six copies (`_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`,
`_ds_pkg`) for one import line. Moved text is byte-identical with its comment block, in base order.
`spike/extract.py` writes exactly this.

**Monkeypatches.** Four sites store to the `pump_arbiter` module (`_pa`): `async_track_time_interval`
(lines 68786-68794), `ir.async_delete_issue` (68816-68829), `_store` (68862-68879), all in the release
span, and `PLAN_STEP_MINUTES` (94490-94495, RESIDUE-PINS). The local draft (fa6c853d85) held that FROST-HOLD's
prelude needs them. It does not: `features_block._binders` reads `_pa.x = v` as a binding of `_pa`, so
`--emit-prelude` replays each store **without its restore**. With a binder that counts only
Name/Tuple/List targets (`fast_prelude.py`; `--faithful` keeps the old rule) no prelude contains a
store, and the `_pa_orig_*`/`_pa_ticks` copies vanish (`spike/census_b34a7a2386.txt`, faithful vs
corrected): RESIDUE-PINS's faithful prelude replays `_coord_mod._await_optimize = _g8_cyc_mid_solve`
and the span then raises `AttributeError`; under the corrected rule it runs to its end
(`spike/preludes/base/pre_residue_seeded.py`). The stores stay where they are, unwrapped (alternative D).
CEILING-PROBE raises at line 93857 under both rules (`_cpd_live._optimization_result` is None when the
span runs alone): a state dependency no name carries, for the move that takes that span (section 7).

## 3. Measured (b34a7a2386; PR heads named)

- Preludes, corrected rule, classed by `spike/prelude_census.py`: release 12 imports + 14 plant;
  P1/P2 13 + 9; FROST-HOLD 14 + 11; HONEST-STARTS-RUNS none; START-APPROACH at `9b009b7453` 3 + 2;
  part B at `d45d09c27b` 18 + 28; **copy 0 everywhere**. After `extract.py`, every main-resident target
  needs imports only (`spike/preludes/after/`). Each prelude was re-run through
  `tools/audit/seat/features_block.py --prelude` with the span's own END: every check passes but one
  of part B's 74, which fails in a full run at that head too (item c4-partb).
- Speed: one round costs the block's own run (seconds) once the header is built once and each round is
  a fork. The 1200 s timeouts fit a START taken at its first occurrence (`R11-OWNER-FROST-HOLD` first
  appears in a comment at line 28025) run to the default END, the script's close: the local partial
  HONEST-STARTS-RUNS prelude held `_r9f12_seed_cfg`, which that span does not read.
- Static closure (`case_select.static_needs`) does not move under R0, nor under the wrapper
  (`spike/unpatch_b34a7a2386.txt`); it is dominated by generic names and is not the acceptance metric.
- Structure ratchet: `tests/structure.py` scans the package only; a tests-only diff moves no key.

## 4. Alternatives (each lost on the code)

- A. Every family-named statement (the local draft's rule): 5.4x the lines for no cross-span reader; nine values
  execute at import, and `_pa_bound`/`_pa_wa` would draw from `_PA_IDS` before any arbiter span does.
- B. Extend `tests/harness.py`: every test script imports it, so every closure widens (#3933's body).
- C. A copy per seam script: the class this group removes; `tests/features_plan.py` already holds six,
  and #3897's head adds `_SA_T0` and `_sh_none`.
- D. Wrap the `_pa` stores in `plants.patched(obj, **attrs)`, a context manager that sets on entry and
  restores in `finally`: it edits reviewed text in a span #3897 edits, the restore paths already cannot
  leak (a raise ends the script), and it moves no closure and no prelude once the binder is right.

## 5. Sibling sites, evidence, acceptance

- Sibling sites: `python3 spike/dup_scan.py tests` (copies of a plant name in features.py or a seam
  script); `python3 spike/attr_stores.py .` (attribute stores on an imported module: the binder defect's
  reach, not a site this group edits).
- Failing test first: the guard — no name the `plants` module binds is bound again by a top-level statement of
  `tests/features.py` or a seam script (R4 lines and the R5 pair `_t2_coord` excepted). Red with
  the module added and the copies kept (`features_plan.py` binds `_ML_OFF`; every moved name in base
  `tests/features.py`), green after; landed as a refusal beside the freeze's.
- Acceptance: `fast_prelude.py` on each target after the extraction writes imports only; the full
  `tests/features.py` check list and outcomes are identical before and after; `tests/features_plan.py`
  is identical; `import plants` runs no check and reads no `R`. Run on the prototype
  (`spike/full_run_b34a7a2386.txt`): 6403 checks, every line identical but the worktree path printed
  by `_bootstrap drops the package directory so datetime is stdlib`, which fails on both under this
  seat's `PYTHONPATH`; `tests/features_plan.py` 28 of 28 on both.
- Null controls (run): at base the same prelude run reports plant statements (above); deleting
  `_pa_run` from the `plants` module fails the release block at the header (`ImportError`); a planted
  `def _PaCoord` in the extracted `tests/features.py` fires `dup_scan.py`, which passes once removed.
  R7's swap of `_ds_split` passes 28 of 28 too, so R7 is conservative, not demonstrated.
- Mutation proof target: the guard's comparison in the refusal, and one moved def's body.
- Stop rule: a check's text or outcome changes; a target prelude needs a non-import statement; the
  plants import moves process state; or the diff is anything but deletions, the import lines and the
  guard.

## 6. Hot files, serial position, carries

Hot: `tests/features.py`, `tests/features_plan.py`, `tests/closures.json`, `tests/closure.py`,
`tests/run.sh`, `tests/features_frozen_budgets.json` (its `lines` cap re-records down). Re-mapped three-dot
(`spike/pr_overlap_b34a7a2386.txt`): only #3933 edits a moving statement (one `_cp_` line); #3897,
#3907, #3872, #3845, #3947 and #3805 edit spans that lose statements, without touching them; #3870,
#3960 and #3930 are clear. **Serial position: after #3933** (or #3933 ports one line); behind the others
it conflicts only by adjacency, and the fixer re-runs `extract.py` at its own merge base.
Carries owed: 7fac3ada (built here); 76e9daca's extraction half (built: part B's prelude is plant-only)
and its move half (section 7); 788ffda3 (section 7).

## 7. Design findings (two owners: reported, not designed around)

- 76e9daca's move of part B needs `button`, `entry_config` and `store` assigned in
  `features_freeze.SEAMS`, another owner's table; it waits on #3933 and that assignment.
- 788ffda3 (FROST-HOLD's span to the surface seam script) waits on #3845, which creates it.
- `features_block._binders` takes an attribute store for a binding, and `block()` takes the first
  occurrence of START. Both live in `tools/audit/seat/features_block.py`, outside this group's files,
  and this group's acceptance runs on that instrument.

## Notes for the fixer

- Fix the binder in `tools/audit/seat/features_block.py` (Name/Tuple/List targets only) with a
  self-test arm whose block reads a module after an earlier `mod.attr = v`; refuse a START that occurs
  twice. Route: section "Decisions routed". Carry: R11-ARBITER-PLANT (item c1-binder)
- Run `extract.py` at your own merge base after #3933; re-derive the seeds there (#3897's
  `_SA_T0`/`_sh_none` copies join if it has merged). Carry: R11-ARBITER-PLANT (item c2-rederive)
- The full-run comparison keys on every `ok`/`FAIL` line, not the close: a moved class's
  `__module__` becomes `plants`, so a check whose text prints a default repr would differ.
  Carry: R11-ARBITER-PLANT (item c3-repr)
- Part B's check "a sweep night on a tank below its start temperature..." fails at `d45d09c27b` in a
  full run too, so it is not a fixture-order dependency. Carry: dismissed: #3933's own head state,
  reported by its CI (item c4-partb)

## Decisions routed

- Orchestrator: the binder fix (and the duplicate START refusal) lands in this group, adding
  `tools/audit/seat/features_block.py` to `files`; otherwise it needs an owner before the acceptance runs.
- Orchestrator: R0 narrows the brief's list. The brief's `_r11ar_`, `_hsr_`, `_sw_` and `_p8_`
  helpers, and the `_cp_`/`_mr_`/`_fb_` ones part B does not read, are read only in their own spans and
  travel with them; `Coord`, `FakeHass`, `FakeEntry`,
  `_PaNS`, `_r9f12_tp`, `_StoreFakeEntry`, `_StoreCfg`/`_StoreOpt` are imports already.
