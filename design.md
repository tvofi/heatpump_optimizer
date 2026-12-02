# R11-ARBITER-PLANT: design note, phase 2 (revalidation at 5b5d86ff and the widened brief)

Base **5b5d86ff383a44e8cb40b7a95c56aad619d40c66** (origin/main; no predecessor handoff head, `after` is empty).
On top of the approved note `fec90d347c` (`Design review: approve fec90d347c`, design-verdict/R11-ARBITER-PLANT
`db8262aaef`). That note's extraction merged as #3973 (`ce099b49a4`) and carry 788ffda3 as #4007 (`379a761d54`);
the roster resume stage is `carries-open`. This note designs only what the brief still names and the tree still
lacks at 5b5d86ff. Figures are this seat's measurements at 5b5d86ff; the fixer re-derives them at its merge base.

## 0. The verdict's points

The verdict has no revise points. Its routed decisions and carried observation, at 5b5d86ff:

| verdict item | state now |
|---|---|
| orchestrator: the three `dt_util` store-replay lines | moot for phase 2: no prelude acceptance here (section 4) |
| orchestrator: serial position after #3845/#3933, around #3907/#3897 | #3845, #3933, #3897 merged; #3907 open at `7144d7884c`, its merge base `95e30c6d40`: section 5 |
| orchestrator: roster `files` widening; carries 788ffda3, 76e9daca | 788ffda3 built (#4007); 76e9daca's move half built by R11-SEAM-learners (#4009, `95e30c6d40`): `_SwCoord`/`_SwEntry` are bound in tests/features_surface.py |
| owner: code-owned tests/closure.py, tests/run.sh | phase 2 edits neither: tests/plants.py is already classified |
| carried dr2-nonseam (non-seam copies) | unchanged: outside the guard's seam-script scope |

## 1. Owning seam

Unchanged: tests/plants.py owns the shared plants; the guard lives in dev/audit/harnesses/features_freeze.py
(`copies`, condition 4). Callers: tests/features.py, tests/features_plan.py, tests/features_surface.py. No
production module changes. One owner, no split.

## 2. What the widened brief still names, measured

- **Already importable, nothing to extract.** `Coord`, `FakeHass`, `FakeEntry`, `_StoreCfg`, `_StoreOpt`, and the
  `_HsrT*` names are import aliases (tests/harness.py's fakes, production classes), not definitions: the guard's
  import-origin rule already resolves them. `_T2_DATA`, `_t2_coord`, `_CT_*`, `_ct_params`, the `_r9f13_` makers,
  `_cp_`/`_mr_`/`_fb_` plants are in tests/plants.py since #3973.
- **The guard misses alias-renamed copies (the finding of this phase).** `copies` compares `ast.dump` text, so a
  seam statement equal to a reference binding except that an import-bound name is spelled through a different
  alias is not refused. At 5b5d86ff tests/features_plan.py holds two: `_hsr_opt` (reads ThermalParameters where
  tests/features.py reads its alias `_HsrTP`) and `_dhw_ctx` (reads `_hdr_with` where the header reads
  `_dhw_store_with`, one origin). #3907's head `7144d7884c` adds a third, a `_t2_coord` in tests/features_plan.py
  equal to tests/plants.py's but through `_SaCoord` and `_DsFakeEntry`. Null control: the merged guard
  (`features_freeze.tree_refusals`) prints `[]` at 5b5d86ff and at `7144d7884c`, so the text rule is what lets
  all three through; renaming each Load of an import-bound name to its origin turns exactly these three up and
  nothing else. Process state (c): the guard ran and passed on copies it was written to refuse.
- **The arbiter plant regrew inside tests/features.py.** A cross-span scan (each span from `case_select.split`;
  a family-named non-import top-level binding counted when a Name Load of it occurs in another span or a
  `tests/features_*.py` script that does not bind it) prints 42 names at `456613c0cf`, 35 at #4007's merge and
  35 at 5b5d86ff. Of the 35, sixteen are new readers of the release span's fixture: R11-OWNER-FAULT-HOLD
  (#3872, `e384d25687`) and R11-OUTSIDE-SELF-SETTING-PUMP read `_R11AR_BASE`, `_R11AR_FOUR`, `_R11AR_IDS`,
  `_R11AR_TUYA`, `_pa_enter_off`, `_pa_unload` and ten `_r11ar_` defs (`_r11ar_config`, `_coord`, `_drive`,
  `_hass`, `_key`, `_n`, `_ok`, `_settle`, `_states`, `_try`): arbiter-test growth reading the plant from
  features.py, which a later move of either span would have to copy. Fifteen are defs or plain values;
  `_R11AR_IDS` builds an itertools counter and draws nothing at import, so R6 does not hold it.
- **Out of scope, stated:** the other nineteen cross-span names (`_P8_CFG`, `_T2_HOUSE_STATE`, `_t2_*` defs of the
  W5-G7 span, `_ct_*` of R10-COMBI-TANK-STORE, `_mr_*` of #1230, `_fb_gaps`, `_sw_sched`) are read only between
  spans no roster group moves; `_r9f13_` and `_hsr_` defs other than `_hsr_opt` have no cross-span reader. R0
  (the plant is what a moving or seam span reads) leaves them.

## 3. Shape

1. **Guard, condition 4 canonical.** Before comparing, each statement (seam and reference) is dumped after every
   Load of a name its own file binds by an import is renamed to that import's origin (module, attribute); an
   import from the plants module canonicalises to the bare attribute, so a seam's `from plants import _T2_DATA`
   matches tests/plants.py's own `_T2_DATA`. R7's fixpoint is unchanged and applies after canonicalising. The
   signature of `refusals`/`copies` is unchanged; the docstring's item 4 says "equal after import aliases resolve".
2. **Move** `_hsr_opt` and `_dhw_ctx` into tests/plants.py (each with its own imports, base order, comment block);
   tests/features.py and tests/features_plan.py import them. `_dhw_ctx` is a header def of tests/features.py:
   the header gains one name on its `from plants import` and loses the def.
3. **Move the release-span plant** the sixteen names above plus their fixpoint closure, by the approved note's
   R1-R6 (`plant_closure.py --only <seeds>` at `3a7469572f`), into tests/plants.py; the release span, FAULT-HOLD
   and SELF-SETTING-PUMP read them from the header import. A closure member that runs a solve or builds a
   coordinator at import stays with its span and holds its readers back (R3), named in the PR body.

Invariants: every check line's text and outcome identical before and after; `import plants` runs no check;
tests/features.py's `lines` cap moves down only.

## 4. Alternatives

- Keep text equality and refuse aliases by a lint: two rules for one class; the alias is legal and only the
  copy is wrong.
- Resolve aliases by import-time identity (import both modules, compare objects): runs the test scripts inside
  the freeze check, which today reads ASTs only.
- Leave the regrown reads until a span moves: the copy then lands in the mover's PR, the class this group exists
  to remove, and the guard refuses it there, one CI round late.

## 5. Evidence, files, serial position, carries

- **Failing test first:** with the canonical rule, tests/entities.py's live freeze check (`_FFZ_LIVE == []`) is red
  at base naming `_dhw_ctx` and `_hsr_opt`, green after step 2. Controls in the freeze section: (A) #3907's
  `_t2_coord` shape planted in a seam text against tests/plants.py is refused; (B) a def differing from its
  reference in a name its file binds by assignment, not import, is not refused.
- **Mutation targets:** the renaming of import-bound Loads (dropped: A unrefused, live check green with copies);
  the plants-module bare-name case (dropped: A unrefused); one moved `_r11ar_` def body (FAULT-HOLD fails).
- **Full run:** every `ok`/`FAIL` line of tests/features.py and tests/features_plan.py identical before and after
  (the approved note's c3-repr trap applies: moved classes change `__module__`).
- **Files:** tests/plants.py, tests/features.py, tests/features_plan.py, dev/audit/harnesses/features_freeze.py,
  tests/entities.py (freeze controls), tests/closures.json, tests/features_frozen_budgets.json (down).
- **Serial:** none blocking. #3907 either order: ahead of it the canonical guard turns its `_t2_coord` red at its
  next rebase, repaired by importing tests/plants.py's; behind it, its copy joins step 2's moves.

## Notes for the fixer

- Re-run the alias rule and the cross-span scan at your merge base; every alias copy and every new release-span
  reader found there joins the moves. Carry: R11-ARBITER-PLANT (item p2-rederive)
- #3907's `_t2_coord` in tests/features_plan.py is an alias copy of tests/plants.py's: import it instead.
  Carry: R11-OUTSIDE-START-APPROACH (item p2-t2coord)
- The nineteen out-of-scope cross-span names stay until a group moves a span that reads them. Carry: dismissed:
  no roster group moves their readers (item p2-oos)
