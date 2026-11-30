R11-ARBITER-PLANT (roster group on `handoff/audit-r11-roster` c67a91412b; no issue, so none is closed), on the approved design `design/R11-ARBITER-PLANT` fec90d347c (`Design review: approve` at `design-verdict/R11-ARBITER-PLANT` db8262aaef). Cut from origin/main 456613c0cf. No file under `custom_components/` changes.

The fixtures another span of `tests/features.py` reads move to a new module, `tests/plants.py`, which `tests/features.py` and the seam scripts import. A seam move then needs no fixture copy, and the freeze refuses one that is made.

- **The move.** The statements are the design's rule R0 to R7 re-derived at this merge base (`spike/plant_closure.py` and `spike/extract.py` at design ref 3a7469572f; the set equals the design's `spike/extraction_b34a7a2386.json`, and the written `tests/plants.py` is byte-identical to `spike/prototype/plants.py`). They move byte-identical with their comment blocks, in base order. `tests/features.py` imports them in its header and re-imports `_t2_coord` at its old site, because an earlier statement of the file binds that name too. `tests/features_plan.py` imports `_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan` and `_ds_pkg` instead of holding copies, and drops the `Path` import only `_ds_pkg` read. `_ds_split` stays: it reads the script's own `_DsArb`, whose text differs from `tests/features.py`'s.
- **The guard** (`dev/audit/harnesses/features_freeze.py`, condition 4, `copy`). A top-level def, class or assignment of a seam script is refused when a top-level binding of the same name in `tests/features.py` or `tests/plants.py` has the same `ast.dump`, and every global it reads that the seam script binds resolves to the same thing: an import of the same module attribute, an import of the name from the plants module, or another copy, to a fixpoint. `refusals` gains the keyword `plants_source` (default empty); `tree_refusals` reads the file when the tree has it. `refusals` parses the frozen text once and hands the parse to `measure`.
- **One departure inside the design's rule, named.** The design's spike resolved an imported global only against the import lines of the reference files. That holds while `tests/features.py` imports every plants name; once a seam move deletes the last features.py reader of one, a seam copy reading it through `from plants import` would be held, not refused. The guard therefore also resolves an import of a name the plants module binds. Control C pins the arm (mutant M5).
- **Classification.** `tests/plants.py` is `NOT_A_TEST` in `tests/closure.py` and on both skip lists of `tests/run.sh`, the shape of `tests/worker_deadlines.py`. It is in the measured closure of the four scripts that read it: `tests/features.py`, `tests/features_plan.py`, `tests/entities.py`, `tests/doc_claims.py` (`derive_closures.sh --single` for the two short ones, `--scripts-from` with `--record-only` and `closure.py merge --partial` for the two long ones).
- **The merge of main at fd489d1698.** #3947 added `_t2_quarterly` to `tests/features_plan.py` as a copy of the `tests/features.py` binding, which condition 4 refuses on the merged tree (`copy: tests/features_plan.py:663 binds _t2_quarterly`). The def moves byte-identical to `tests/plants.py`, beside `_t2_coord` (its order in `tests/features.py`), and both scripts import it (7e3d0d3798).
- `tests/features_frozen_budgets.json`: `lines` re-recorded down by `features_freeze.py --record` (105462 at the head; main holds 105813); the span list is unchanged.

Alternatives, as the design ruled them (its section 4): every family-named statement (several times the lines, no cross-span reader, values that run code at import); `tests/harness.py` as the home (every test script imports it, so every closure widens); a copy per seam script (the class this removes); a set-and-restore wrapper round the `_pa` stores (each site already restores; it only hides them from the binder); the guard in its own script (a second freeze-shaped check).

What it costs: `tests/features_plan.py`'s closure widens, because the plants module imports the production modules its plants build on (the coordinator among them). The `## Figures` command prints the before and after sizes.

## Acceptance

On the tree's binder rule (design section 5). Each target span's prelude was built with the design's fast-prelude spike in its faithful mode (design ref 3a7469572f, under spike/: `features_block.py`'s binder rule with the header built once) and the block then run through the tree's own `tools/audit/seat/features_block.py --prelude`, START the span's whole `R.section` line (one occurrence each) and END the next. All five blocks pass: the pump-duty arbiter, R11-SEAM-actuation-release, R11-OWNER-FROST-HOLD, R11-OUTSIDE-HONEST-STARTS-RUNS and the arbiter's P1/P2 span. No prelude holds a statement `tests/plants.py` binds. The arbiter and HONEST-STARTS-RUNS preludes are empty and the release prelude is import lines only. FROST-HOLD's and P1/P2's non-import statements are the store-replay lines the design names: `_pa_ticks`, the `_pa.async_track_time_interval` store, `_pa_orig_delete_issue` and its store back, `_pa_orig_store` and its store back; in P1/P2 also `_SI_STHLM` and the two `dt_util.DEFAULT_TIME_ZONE` stores; in FROST-HOLD also `_sh_coord_mod = importlib.import_module(...)`, which the design's census counts as an import. The three `dt_util` lines are the design review's routed decision (`## Forward-carry`). This rests on a design-ref instrument and the tree's block runner, so it is stated here and not as a figure.

`tests/case_closures.json` is not re-derived here: `tests/features.py`'s header hash moves with the header import, so its entry no longer matches and the case runner runs the script whole until the table's own recorder re-derives it. The table at this base is already behind the tree for the same script.

## Head

`a2720c3ba0e6d57f8fd6b8b75f4292c9d28bc97c` adds one commit over `6c618e018eb24836d29f9e213632fdd8c9f738eb` (the code head `db884f190e` merged with origin/main `39c91a61a1`): a one-file manifest fix, `tests/features_frozen_budgets.json` lines 105520 to 105518 (a cap lowering, no raise), because the main merge shrank `tests/features.py` by 2 lines.

`db884f190e88de9c9d205e3da0b1d430feeb4072` merges origin/main `da4b59e381` into `272427ac6c`. One conflict, `tests/features.py`: this branch moved `_PaCoord` to `tests/plants.py`; main added `opt_config=getattr(self, "opt", None)` to its `arbiter_inputs`, so the features.py copy is dropped and that line is applied in `tests/plants.py`. Features freeze HOLDS (105518 of 105520 lines); structure ratchet passes; no budget file changed.

`272427ac6cf7048249aac55ae639bd42d16cbba2` merges the authored code head `3d7e1627cb7e5c75f1295547b6dee126bc840b87` and then merges origin/main `4ef8f59891` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`e8207bdeea857665b848cbe765ccca53170d46ee` merges the authored code head `3d7e1627cb7e5c75f1295547b6dee126bc840b87` and then merges origin/main `4ef8f59891` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`095d7315de0edda81cbd107b8a64b0034768a0e3` merges the authored code head `7e3d0d3798fbda32a9cf7d6691a7c42f3fc734e2` and then merges origin/main `fd489d1698` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`ade429f94eb7b609cf57b90c15b83627b22a821e` merges the authored code head `7e3d0d3798fbda32a9cf7d6691a7c42f3fc734e2`.

`7e3d0d3798fbda32a9cf7d6691a7c42f3fc734e2`

Origin/main fd489d1698 merged in over the reviewed 65ee3a7b1e (0e05e15598, by the orchestrator's merge seat). The one conflict, `tests/features_frozen_budgets.json`, was re-recorded by `features_freeze.py --record` on the merged tree (105471). The merged tree then refused #3947's `_t2_quarterly` copy, repaired in 7e3d0d3798 (`lines` 105462). Reviewer delta: `git diff 65ee3a7b1e 7e3d0d3798 -- tests/features.py tests/features_plan.py tests/plants.py tests/features_frozen_budgets.json` less main's own side, or `git show 7e3d0d3798`.

Merge base and origin/main tip: fd489d1698a7aad62c845798ad80dc31ef24e2f9, read 2026-11-30. `git merge-tree --write-tree origin/main HEAD`: clean.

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

- No local scoped gate run (clean main merge, test-fixture move only); CI is the authority.

- `gate` at the earlier head 65ee3a7b1e was red only because `tests / fast (3.14, 2/4)` was, a red on main that this diff does not reach: the U5 harness dev/audit/harnesses/r10_ci_layout_u5/run_part.py passed HPO_FAST_SHARD to its child run.sh, so in shard 2/4 the tests/entities.py U5 check routed nothing (main push run 46297756318). Hotfix #3974 fixes it, and this head merges main after it. Carry: dismissed: main red, fixed by hotfix #3974
- `tests / closures` at `095d7315de`: `UNDER-SCOPED: tests/features_plan.py really reads 1 file(s) the committed closure does not list: custom_components/heatpump_optimizer/fabric_learning.py`, 1 closure stale (the merged main brought the reader, the recorded closure lagged; not this diff's). Cleared: `263f9a84fa` (`ci: re-record closures`) lists `fabric_learning.py` for `features_plan.py` in `tests/closures.json`, and so does this head. The cheaper detector exists: `tests/closure.py check` and `tests/derive_closures.sh --single tests/features_plan.py`, and the `UNDER-SCOPED` repair job in `ci-autofix.md` made that commit.
- `code-scanning alert 69 (py/redos)` is an open alert on main at `tests/replay.py:989`, opened 2026-11-27 before this branch; this diff does not touch `tests/replay.py`. It is main's, not this pull request's; no cheaper detector is owed here.

## Forward-carry

- The design review routed one decision to the orchestrator and it is unanswered at this handoff: P1/P2's prelude replays `_SI_STHLM` and two `dt_util.DEFAULT_TIME_ZONE` stores, outside the routed wording that named the `_pa` lines only (design section 5; verdict db8262aaef, first routed decision). Measured here as the design measured it; the orchestrator confirmed it on 2026-11-30 under mandate 6893738184: it is setup replay those spans need. Carry: dismissed: orchestrator confirmed 2026-11-30 under mandate 6893738184
- Carry 0 (from #3897, item 7fac3ada: extract the `_pa_`/`_r11ar_` plant to its own test module): built here, by the design's rule that a plant is what another span reads. The pump-duty arbiter statements another span reads are in `tests/plants.py`; a statement read only in its own span travels with that span when it moves. Carry: dismissed: built in this pull request
- Carry 1 (from #3882, item 788ffda3: move R11-OWNER-FROST-HOLD's span to the surface seam script #3845 creates): not done here. #3845 is not on main at this merge base, so the script does not exist; the approved design (section 6) routes the move to the seam's live owner, the orchestrator moving the roster carry with `roster_edit.py mark-carry`. What this pull request leaves it: FROST-HOLD's prelude holds no plant statement (`## Acceptance`). The destination is the roster group R11-CLOSEOUT-CLEANUP: R11-SEAM-cycle-reporting (#3758), named earlier, no longer takes a carry. Carry: R11-CLOSEOUT-CLEANUP
- Carry 2 (from #3933, item 76e9daca): the extraction half is built here for the statements of the `_cp_`, `_mr_` and `_fb_` plants another span reads, with the arbiter plant; no `_sw_` statement has a cross-span reader at this base, so none moved. The move half (part B out of `tests/features.py`, with `button`, `entry_config` and `store` assigned a seam and the `_map_inputs` floor test) is routed by the approved design (section 6) to the item's producer as the seam's live owner, the roster group R11-SEAM-learners, named by an issue it lists. Carry: #3760
- Open pull requests that copy fixtures into `tests/features_plan.py` (the design names #3907 and #3897; #3947's `_t2_quarterly`, already on main, is repaired here) are refused by condition 4 at their next merge of main once this lands; each copy becomes an import from `tests/plants.py`, the statement moving there if `tests/features.py` still holds it. Carry: dismissed: the guard's refusal text names the repair, and the design note's section 6 records the order
- The binder proposal (attribute stores read as bindings by `features_block.py`) is the design's section 8, for round-end instrument triage. Carry: dismissed: recorded in the design note, not this group's seam

## Friction

- `finding-propagation.md`: unenforced: `tools/audit/carry_audit.py` reads a group destination only when it is upper case throughout (`GROUP_TOK`), so a marker naming R11-SEAM-learners or R11-SEAM-cycle-reporting reads as an unrouted item with no bad destination printed; both carries above name the group by an issue it lists instead. Carry: dismissed: worked round by the issue form, an instrument proposal for round-end triage





