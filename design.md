# R11-ARBITER-PLANT: design note (architect note, extended), re-cut

Re-cut of design base `569de9a7ef` after `Design review: revise 569de9a7ef architecture-unsound`
(design-verdict/R11-ARBITER-PLANT). Code read at origin/main `456613c0cf`: `b34a7a2386` plus 13 commits, none
touching tests/features.py, tests/features_plan.py, tools/audit/seat/features_block.py,
dev/audit/harnesses/features_freeze.py, tests/closure.py or tests/run.sh (`git diff --stat b34a7a2386
456613c0cf -- <those>` is empty). Roster read at handoff/audit-r11-roster `c67a91412b`. Spike instruments are on
this ref at `3a7469572f` (`spike/`) and the re-cut's at `c755f24daa` (`spike/r2/`); they never merge.
Re-derive every figure at the stage's own merge base.

| revise point | answered in |
|---|---|
| 1, acceptance on the tree's binder | section 5, Acceptance; the binder change is the proposal in section 8 |
| 2, a guard red at base | section 5, Failing test first |
| 3, hot files and overlap | section 6 |

## 1. Owning seam

One new test module owns the shared fixture plants: **`plants`**, in `tests/` (the file does not exist at base;
`spike/extract.py` at `3a7469572f` writes it). The name avoids the freeze's refusal of a seam script importing a
module whose last component is `features` (`dev/audit/harnesses/features_freeze.py`, `_names_frozen`). Callers:
`tests/features.py` (one header import, one R4 line) and the seam scripts (today `tests/features_plan.py`). No
production module changes; `tests/seam_map.json` maps coordinator methods only. Classification follows
`tests/worker_deadlines.py`: `NOT_A_TEST` in `tests/closure.py`, both skip lists in `tests/run.sh` (lines 490,
844), and a member of the measured closure of each script that reads it. **Closure, never INERT.**

## 2. Shape

The plant is what another span reads; a statement read only in its own span travels with that span when it moves
(R0, accepted by the orchestrator). Rules R0-R7 and their tallies are unchanged from `569de9a7ef` section 2
(`spike/plant_closure.py`, `spike/measure_b34a7a2386.txt` at `3a7469572f`): **60 statements, 61 names, 367 lines
from 12 spans**; R4 re-imports `_t2_coord` once; `tests/features_plan.py` swaps six copies (`_DS_T0`,
`_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`, `_ds_pkg`) for one import line; `_ds_split` stays (R7: it builds
`_DsArb`, whose text differs in `tests/features_plan.py`). Moved text is byte-identical with its comment block,
in base order. `extract.py` re-run at `456613c0cf` writes the prototype's `plants.py` and `features_plan.py`
diff byte-identically.

**Monkeypatches stay where they are, unwrapped** (alternative D lost). Each `_pa` store in the release span has
its restore, but `_binders` reads only top-level statements and takes `_pa.x = v` for a binding of `_pa`, so the
stores reach two preludes as replayed lines, which the acceptance names (section 5).

## 3. Interfaces that change

- `features_freeze.refusals` gains a fourth condition, `copy`, and a keyword parameter carrying the plants
  module's text (default empty, so the existing calls in tests/entities.py stand); `tree_refusals` reads
  that file when it exists. The module docstring's condition list gains item 4.
- No production signature, payload key or entity attribute changes. The header import changes features.py's
  `case_select.split` header hash: the fixer reads its own PR's `CASES:` line and records it.

## 4. Alternatives (each lost on the code)

- A. Every family-named statement: 5.4x the lines for no cross-span reader; nine values run code at import.
- B. Extend `tests/harness.py`: every test script imports it, so every closure widens.
- C. A copy per seam script: the class this group removes.
- D. Wrap the `_pa` stores in a set-and-restore context manager: every site already restores
  (`tests/features.py:68794` `_pa_orig_track_interval` in a `finally`, and the 68829/68879 restores), so the
  full run gains nothing; D rewrites four reviewed sites only to hide them from `_binders`, and leaves P1/P2's
  `dt_util` lines replayed. The defect is the instrument's, and its fix belongs there (section 8).
- E. The guard in its own new script: a new file to classify and a second freeze-shaped check; the freeze
  already reads features.py and every seam script, and tests/entities.py already runs it.

## 5. Sibling sites, evidence, acceptance

- **Sibling sites:** `python3 spike/r2/copy_guard.py tests` (at `c755f24daa`) enumerates every seam-script copy
  of a top-level binding of features.py or the plants module; at base it prints exactly the six, so the class is
  closed by this group. `spike/attr_stores.py` (attribute stores on an imported module) is the binder's reach,
  not a site this group edits.
- **Failing test first, the guard (home: dev/audit/harnesses/features_freeze.py, the `copy` refusal).** A
  top-level def, class or assignment of a seam script is refused when its `ast.dump` equals a top-level binding of
  the same name in tests/features.py or the plants module, under R7's resolution rule to a fixpoint: it stays a
  copy only if every global it reads that the seam script binds resolves to the same thing (an import binding the
  same module attribute, or another surviving copy). Keyed on features.py, it is **red at base**: tests/entities.py's
  live freeze check (`_FFZ_LIVE == []`) fails naming the six copies; **green after** the extraction
  (`spike/r2/copy_guard_456613c0cf.txt`, rows base and after). **`_ds_split` is held by R7 before and after**:
  it reads `_DsArb`, which `tests/features_plan.py` binds to different text than tests/features.py (where
  `_DsArb.signal` is also stored afterwards), so it is the seam script's own helper and is not refused. Null
  controls, both in tests/entities.py's freeze section and both run on the spike: (A) `_PaCoord`'s text appended
  to the extracted `tests/features_plan.py` is refused by name; (B) at base, with that script's `_DsArb` set to
  features.py's text, `_DsArb` and `_ds_split` join the refusals (8), so R7 is what holds `_ds_split`. The guard
  reads seam scripts only: a new copy inside features.py needs line growth, which the freeze's `lines` cap refuses.
- **Acceptance, on the tree's own binder** (tools/audit/seat/features_block.py at the fixer's merge base,
  unchanged since `b34a7a2386`): after the extraction, `--emit-prelude` on each target writes import lines plus,
  as the only permitted non-import statements, the store-replay lines its `_binders` takes as bindings. Measured
  with `fast_prelude.py --faithful` (the same rule, header built once) and census at `456613c0cf`
  (`spike/r2/census_faithful_after_456613c0cf.txt`): arbiter, release span and HONEST-STARTS-RUNS none;
  FROST-HOLD and the arbiter's P1/P2 span the `_pa` lines `tests/features.py:68787` `_pa_ticks`,
  `tests/features.py:68788` `async_track_time_interval`, `tests/features.py:68816` `_pa_orig_delete_issue`,
  `tests/features.py:68829` `_pa_orig_delete_issue`, `tests/features.py:68862` `_pa_orig_store`,
  `tests/features.py:68879` `_pa_orig_store`; and in P1/P2 also `tests/features.py:69712` `_SI_STHLM`,
  `tests/features.py:69714` and `tests/features.py:69776` (`dt_util.DEFAULT_TIME_ZONE`). **The three `dt_util`
  lines are outside the routed wording (`_pa` only)**: a store replay by the same rule, measured, named here
  rather than hidden; the orchestrator confirms or the acceptance stops on them. No plant statement remains in any
  prelude (base: FROST-HOLD 11, P1/P2 9, release 14, the null control). Each prelude run through the tree's
  `features_block.py --prelude` with the span's own `R.section` line as START (one occurrence each) and the next as
  END passes every check: 62, 169, 9, 67. Also: the full features.py check list and outcomes identical before
  and after (`spike/full_run_b34a7a2386.txt`: 6403 checks); `tests/features_plan.py` identical (28 of 28);
  `import plants` runs no check and reads no `R`.
- **Mutation proof targets:** the guard's `ast.dump` equality; its R7 resolution test (dropping it turns
  `_ds_split` red, control B's shape); one moved def's body (`_pa_run`: the release block fails at its header).
- **Stop rule:** a check's text or outcome changes; a target prelude holds a non-import statement outside the
  named store-replay lines; `import plants` moves process state; the diff is anything beyond the deletions, the
  import lines, the classification lines, the guard and its controls.

## 6. Hot files, serial position, carries

**Files edited:** tests/features.py, tests/features_plan.py, the new plants module under tests/,
dev/audit/harnesses/features_freeze.py (the guard), tests/entities.py (the freeze section's controls),
tests/closures.json, tests/closure.py, tests/run.sh, tests/features_frozen_budgets.json (`lines` re-recorded
down). tests/closure.py and tests/run.sh are code-owned (`.github/CODEOWNERS`): the owner reviews. The roster's
`files` lists tests/features.py only; the orchestrator widens it to this list.

**Overlap, three-dot against each open PR at `456613c0cf`** (`spike/r2/pr_overlap_456613c0cf.txt`, and the file
list per PR): no open PR edits features_freeze.py, features_block.py, tests/closure.py or the plants module;
none edits the freeze section of tests/entities.py. Two edit a moving statement: **#3845** (`884e9da762`, one line
in `_PaCoord`) and **#3933** (`d45d09c27b`, one `_cp_` line). Two add new copies the guard refuses:
**#3907** (`8cd47bdde5`: `_CT_PRICES`, `_T2_DATA`) and **#3897** (`1abad6450b`: `_SA_T0`, `_sh_inputs`,
`_sh_none`) (`spike/r2/copy_guard_456613c0cf.txt`); #3872 adds none. The rest (#3970, #3969, #3960, #3947,
#3930, #3870, #3805) touch features.py, closures.json, entities.py or run.sh by adjacency only.
**CASE-SELECT designs:** design/R11-CI-CASE-SELECT (`25fa1f763e`) builds span runs on features_block.py, which
this group no longer edits; -P2 (`b8546515c2`, done) is unaffected; -P3 (`708c6fc73c`, not started) edits
tests/closure.py's `GATE_FILES`/`INERT` and adds an entities check, neither the `NOT_A_TEST` line nor the freeze
section: a textual neighbour, either order.

**Serial position: after #3845 and #3933** (or each ports its one line into the plants module). Ahead of
#3907 and #3897 the guard turns each red at its next rebase until its copies become `from plants import`; behind
them their copies join the seeds when the fixer re-runs `extract.py`. Either order is sound; the orchestrator
picks by merge order.

**Carries.** Owed and built here: 7fac3ada; 76e9daca's extraction half. Routed by finding-propagation.md to the
seam's live owner, each `carry_receivable` at roster `c67a91412b` (the orchestrator moves them with
`roster_edit.py mark-carry`):
- 788ffda3 (FROST-HOLD's span to the surface seam script) to **R11-SEAM-cycle-reporting**: #3845, in progress,
  creates tests/features_surface.py at `884e9da762`.
- 76e9daca's move half (part B out of tests/features.py; `button`, `entry_config`, `store` assigned in
  `features_freeze.SEAMS`) to **R11-SEAM-learners**: part B is its #3933 span; the table's last owner,
  R11-OWNER-FEATURES-SPLIT, is done, so the assignment rides the move.

## Notes for the fixer

- Run `extract.py` and `copy_guard.py` at your own merge base after #3845 and #3933; every copy the guard names
  there (#3907's and #3897's if merged) joins the seeds. Carry: R11-ARBITER-PLANT (item c2-rederive)
- The full-run comparison keys on every `ok`/`FAIL` line, not the close: a moved class's `__module__` becomes
  `plants`, so a check printing a default repr would differ. Carry: R11-ARBITER-PLANT (item c3-repr)
- Start a `features_block.py` run with the span's whole `R.section(...)` line: `block()` takes START's first
  occurrence, and `R11-OWNER-FROST-HOLD` first appears in a comment near line 28025. Carry: R11-ARBITER-PLANT
  (item c5-start)
- Part B's check "a sweep night on a tank below its start temperature..." fails at `d45d09c27b` in a full run
  too. Carry: dismissed: #3933's own head state, reported by its CI (item c4-partb)

## 7. Design findings

None that stops this group: the binder fix is out of scope (section 8), and both waiting carries have a live
receiver (section 6).

## 8. Proposal (round-end instrument triage, tools/audit/seat/features_block.py)

`_binders` takes an attribute store (`_pa.x = v`) for a binding, so `--emit-prelude` replays a store without its
restore: at `b34a7a2386` RESIDUE-PINS's prelude replays `_coord_mod._await_optimize = _g8_cyc_mid_solve` and the
span raises `AttributeError` standalone; counting only Name/Tuple/List targets runs it to its end
(`spike/census_b34a7a2386.txt`, `spike/preludes/base/pre_residue_seeded.py` at `3a7469572f`). `block()` takes
START's first occurrence. Proposed: bind on Name/Tuple/List targets only, with a self-test arm whose block reads a
module after an earlier `mod.attr = v`, red on today's binder; refuse a START that occurs twice. Not part of this
group and not a new group now (orchestrator); once built, this group's permitted store-replay lines drop to none.
