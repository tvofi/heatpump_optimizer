R11-ARBITER-PLANT (roster group on `handoff/audit-r11-roster` c67a91412b; no issue, so none is closed), on the approved design `design/R11-ARBITER-PLANT` fec90d347c (`Design review: approve` at `design-verdict/R11-ARBITER-PLANT` db8262aaef). Cut from origin/main 456613c0cf. No file under `custom_components/` changes.

The fixtures another span of `tests/features.py` reads move to a new module, `tests/plants.py`, which `tests/features.py` and the seam scripts import. A seam move then needs no fixture copy, and the freeze refuses one that is made.

- **The move.** The statements are the design's rule R0 to R7 re-derived at this merge base (`spike/plant_closure.py` and `spike/extract.py` at design ref 3a7469572f; the set equals the design's `spike/extraction_b34a7a2386.json`, and the written `tests/plants.py` is byte-identical to `spike/prototype/plants.py`). They move byte-identical with their comment blocks, in base order. `tests/features.py` imports them in its header and re-imports `_t2_coord` at its old site, because an earlier statement of the file binds that name too. `tests/features_plan.py` imports `_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan` and `_ds_pkg` instead of holding copies, and drops the `Path` import only `_ds_pkg` read. `_ds_split` stays: it reads the script's own `_DsArb`, whose text differs from `tests/features.py`'s.
- **The guard** (`dev/audit/harnesses/features_freeze.py`, condition 4, `copy`). A top-level def, class or assignment of a seam script is refused when a top-level binding of the same name in `tests/features.py` or `tests/plants.py` has the same `ast.dump`, and every global it reads that the seam script binds resolves to the same thing: an import of the same module attribute, an import of the name from the plants module, or another copy, to a fixpoint. `refusals` gains the keyword `plants_source` (default empty); `tree_refusals` reads the file when the tree has it. `refusals` parses the frozen text once and hands the parse to `measure`.
- **One departure inside the design's rule, named.** The design's spike resolved an imported global only against the import lines of the reference files. That holds while `tests/features.py` imports every plants name; once a seam move deletes the last features.py reader of one, a seam copy reading it through `from plants import` would be held, not refused. The guard therefore also resolves an import of a name the plants module binds. Control C pins the arm (mutant M5).
- **Classification.** `tests/plants.py` is `NOT_A_TEST` in `tests/closure.py` and on both skip lists of `tests/run.sh`, the shape of `tests/worker_deadlines.py`. It is in the measured closure of the four scripts that read it: `tests/features.py`, `tests/features_plan.py`, `tests/entities.py`, `tests/doc_claims.py` (`derive_closures.sh --single` for the two short ones, `--scripts-from` with `--record-only` and `closure.py merge --partial` for the two long ones).
- `tests/features_frozen_budgets.json`: `lines` re-recorded down by `features_freeze.py --record`; the span list is unchanged.

Alternatives, as the design ruled them (its section 4): every family-named statement (several times the lines, no cross-span reader, values that run code at import); `tests/harness.py` as the home (every test script imports it, so every closure widens); a copy per seam script (the class this removes); a set-and-restore wrapper round the `_pa` stores (each site already restores; it only hides them from the binder); the guard in its own script (a second freeze-shaped check).

What it costs: `tests/features_plan.py`'s closure widens, because the plants module imports the production modules its plants build on (the coordinator among them). The `## Acceptance

On the tree's binder rule (design section 5). Each target span's prelude was built with the design's fast-prelude spike in its faithful mode (design ref 3a7469572f, under spike/: `features_block.py`'s binder rule with the header built once) and the block then run through the tree's own `tools/audit/seat/features_block.py --prelude`, START the span's whole `R.section` line (one occurrence each) and END the next. All five blocks pass: the pump-duty arbiter, R11-SEAM-actuation-release, R11-OWNER-FROST-HOLD, R11-OUTSIDE-HONEST-STARTS-RUNS and the arbiter's P1/P2 span. No prelude holds a statement `tests/plants.py` binds. The arbiter and HONEST-STARTS-RUNS preludes are empty and the release prelude is import lines only. FROST-HOLD's and P1/P2's non-import statements are the store-replay lines the design names: `_pa_ticks`, the `_pa.async_track_time_interval` store, `_pa_orig_delete_issue` and its store back, `_pa_orig_store` and its store back; in P1/P2 also `_SI_STHLM` and the two `dt_util.DEFAULT_TIME_ZONE` stores; in FROST-HOLD also `_sh_coord_mod = importlib.import_module(...)`, which the design's census counts as an import. The three `dt_util` lines are the design review's routed decision (`## Forward-carry`). This rests on a design-ref instrument and the tree's block runner, so it is stated here and not as a figure.

## Figures` command prints the before and after sizes.

`tests/case_closures.json` is not re-derived here: `tests/features.py`'s header hash moves with the header import, so its entry no longer matches and the case runner runs the script whole until the table's own recorder re-derives it. The table at this base is already behind the tree for the same script.

## Head

`6015135e9a1d7bbbb474b36cb63ccc8933dab52f`

Origin/main 7095f4ac45 merged in over the handed-off f48684aa14 (by the orchestrator's conflict seat): the one conflict, `tests/features_frozen_budgets.json`, re-recorded by `features_freeze.py --record` on the merged tree; no reviewed code changed.

Merge base and origin/main tip: 456613c0cfa0b800cc1f82488e13e28901cadc49, read 2026-11-29T17:38Z. `git merge-tree --write-tree origin/main HEAD`: clean.

## Mutation proof

**Failing test first.** At 0a27792cf7 (the guard alone, before the move) `python3 dev/audit/harnesses/features_freeze.py --check` exits 1 with six `copy:` refusals, one per copy in `tests/features_plan.py` (`_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`, `_ds_pkg`); that list is `tests/entities.py`'s `_FFZ_LIVE`, so its check `tests/features.py keeps the freeze: ...` is red there. At the head the same command prints `FEATURES FREEZE: HOLDS`.

**Guard mutants**, one at a time in a scratch copy of `tests/` and `dev/audit/harnesses/`, run against the freeze section's live check and its three copy controls cut from `tests/entities.py` (unmutated: all four pass). Failing check names, shortened to their leading words:
- M1, the condition deleted (`if seam_sources:` to `if False:`): `null control (copy)`.
- M2, the `ast.dump` equality replaced by a name match: `tests/features.py keeps the freeze`, `null control (copy)`, `null control (copy, the resolution rule)`.
- M3, the resolution test dropped (the fixpoint never drops a candidate): the same three; the live check names `_ds_split`.
- M4, a non-import binding always resolves: the same three.
- M5, the plants-import arm removed: `null control (copy, the resolution rule)`.
- M6, the reference-import arm removed: `null control (copy)`, `null control (copy, the resolution rule)`.
- M7, `tree_refusals` passes no plants text: survived the first three checks; `null control (copy, the tree read)` was added for it (ebae4ac348) and fails under it.
- M8, the reference drops the frozen file's tree: `null control (copy)`.

**A moved body.** `_pa_run`'s one statement in `tests/plants.py` replaced by `pass`, the R11-SEAM-actuation-release block run through `tools/audit/seat/features_block.py`: 4 checks fail (the first, `R10-HOTFIX-FLOW-SETPOINT-STUCK: a boost over an idle step writes the entity's 63 maximum ...`), then the block raises `KeyError: 'space_setpoint'`. Restored: the block passes.

The diff adds no `.py` line outside `tests/` and `dev/`, so prepr's diff-mutant draw is empty.

## Null control

- **The guard.** Control A: `_PaCoord`'s text from `tests/plants.py` appended to the live `tests/features_plan.py` is refused by name, one refusal. Control B: the live script with `tests/features.py`'s `_DsArb` in place of its own is refused on `_DsArb` and `_ds_split`, so the differing `_DsArb` is what holds `_ds_split` in the live tree. Control C drives `copies` over eight small texts: a def is a copy when the global it reads is imported from the plants module, imported as the frozen file imports it, copied beside it or unbound; it is the script's own when the global is bound to a different value, imported from elsewhere, or the def's text differs; comments and layout do not matter. The tree-read control: a scratch tree whose seam script copies a binding only the plants file holds is refused with that file present and held without it.
- **The move.** Unmodified tree (456613c0cf) against the head, `python3 tests/features.py` in full: every `ok`/`FAIL` line, section line and the close are identical (hex addresses, scratch paths and the worktree path masked), no `FAIL` at either end. `python3 tests/features_plan.py`: identical, all pass. The comparison moves under the `_pa_run` mutant above.
- **Import.** A probe snapshots both RNG states, `os.environ`, `sys.path`, the stub's default time zone, the attribute identities of the arbiter and coordinator modules, the warning filters and the logging root level round `import plants`: nothing printed, nothing moved, no `R` bound. Its control, a plants module that also prints and draws one random number, reads 2 bytes printed and the state moved.

## Figures

- Refusals of the freeze at the head: `python3 dev/audit/harnesses/features_freeze.py --check`
- The same at the guard-only commit (six `copy:` lines): `git worktree add --detach /tmp/ffz 0a27792cf7 && python3 /tmp/ffz/dev/audit/harnesses/features_freeze.py --check`
- Full run, both ends: `PYTHONPATH=tests/hastub python3 tests/features.py` and `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
- Closure sizes before and after: `git diff --stat 456613c0cf HEAD -- tests/closures.json`
- Lines moved and the manifest's `lines`: `git diff --stat 456613c0cf HEAD -- tests/features.py tests/plants.py tests/features_frozen_budgets.json`
- Structure ratchet (passes, no row moved): `PYTHONPATH=tests/hastub python3 tests/structure.py`
- Predicted CI reds (none at the head; `UNCLASSIFIED` and `UNDER-SCOPED` on `tests/plants.py` before the closures were re-recorded): `python3 tools/pr/ci_predict.py --base origin/main`
- Sibling sites: the guard is the enumeration rule. `features_freeze.py --check` reads every `tests/features_*.py`; at the head it returns none, at the base the six closed here.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 456613c0cf`: `Architecture score: dS +0.0000 NULL`. No production file changes.

## Red checks

none

## Forward-carry

- The design review routed one decision to the orchestrator and it is unanswered at this handoff: P1/P2's prelude replays `_SI_STHLM` and two `dt_util.DEFAULT_TIME_ZONE` stores, outside the routed wording that named the `_pa` lines only (design section 5; verdict db8262aaef, first routed decision). Measured here as the design measured it; pending orchestrator confirmation. Carry: R11-ARBITER-PLANT
- Carry 0 (from #3897, item 7fac3ada: extract the `_pa_`/`_r11ar_` plant to its own test module): built here, by the design's rule that a plant is what another span reads. The pump-duty arbiter statements another span reads are in `tests/plants.py`; a statement read only in its own span travels with that span when it moves. Carry: dismissed: built in this pull request
- Carry 1 (from #3882, item 788ffda3: move R11-OWNER-FROST-HOLD's span to the surface seam script #3845 creates): not done here. #3845 is not on main at this merge base, so the script does not exist; the approved design (section 6) routes the move to the seam's live owner, the orchestrator moving the roster carry with `roster_edit.py mark-carry`. What this pull request leaves it: FROST-HOLD's prelude holds no plant statement (`## Acceptance`). The destination is the roster group R11-SEAM-cycle-reporting, named by an issue it lists. Carry: #3758
- Carry 2 (from #3933, item 76e9daca): the extraction half is built here for the statements of the `_cp_`, `_mr_` and `_fb_` plants another span reads, with the arbiter plant; no `_sw_` statement has a cross-span reader at this base, so none moved. The move half (part B out of `tests/features.py`, with `button`, `entry_config` and `store` assigned a seam and the `_map_inputs` floor test) is routed by the approved design (section 6) to the item's producer as the seam's live owner, the roster group R11-SEAM-learners, named by an issue it lists. Carry: #3760
- Open pull requests that copy fixtures into `tests/features_plan.py` (the design names #3907 and #3897) are refused by condition 4 at their next merge of main once this lands; each copy becomes an import from `tests/plants.py`, the statement moving there if `tests/features.py` still holds it. Carry: dismissed: the guard's refusal text names the repair, and the design note's section 6 records the order
- The binder proposal (attribute stores read as bindings by `features_block.py`) is the design's section 8, for round-end instrument triage. Carry: dismissed: recorded in the design note, not this group's seam

## Friction

- `finding-propagation.md`: unenforced: `tools/audit/carry_audit.py` reads a group destination only when it is upper case throughout (`GROUP_TOK`), so a marker naming R11-SEAM-learners or R11-SEAM-cycle-reporting reads as an unrouted item with no bad destination printed; both carries above name the group by an issue it lists instead. Carry: dismissed: worked round by the issue form, an instrument proposal for round-end triage
