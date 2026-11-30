# R11-SEAM-cycle-reporting-p2: land part F's trace and bundle readers on the cycle seam (architect note)

Designer seat, round 1. Code read at origin/main da9dee363d and at the predecessors' handoff heads: R11-SEAM-cycle-reporting 8b7a4d2e18 (PR #3845), R11-SEAM-actuation-writes b094e2873f, R11-SEAM-learners a1d4ca8ccd, and handoff/r11-seam-learners-p2 2cbaa6cc09 (see "Decisions routed"). Extends, never contradicts, the approved note design/R11-CARRY-DRAWMAP a1688d8d6a (`Design review: approve` at design-verdict/R11-CARRY-DRAWMAP 2e7c39a4d9), whose part F and carries C0, C7/C11, C9, C10 and C14 stay the specification; this note says what moved since, and decides carries 2, 3 and 6, which that note left to part F. No finder harness: owner report (#3106 item 4), as in both earlier notes. The 26 D3 pins are shaped by ADR-011 at e8aefbb452 (dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md), not here.

## The build to port, measured

Part F's own diff is 7167747213..880b015c8b (archive/handoff/r10-draw-map-evidence-f; its base merges #3532, which is on main, so `git diff --stat 3533ba12b8 880b015c8b`'s `duty_legs.py`, `duty_switch.py`, `optimizer.py` and `coordinator.py` hunks are #3532's, not F's). Its own files: `debugger.py`, `store.py`, `strings.json` and translations, `tests/debug_collect.py`, `tests/features.py`, `tools/replay/dbg_bundle_gen.py`, `tools/replay/debug_ingest.py`, `tools/replay/debug_replay.py`, `docs/configuration.md`, `docs/architecture.md`, `docs/dashboard-card.md`, `dev/governance/dimensions/D15.md`, `dev/governance/config/policy_budgets.json`, two harnesses (`d15_trace_budget.py` new, `d15_restart_gaps.py`). No production file outside `debugger.py`, `store.py` and the strings; coordinator.py is not edited. `git merge-tree --write-tree origin/main 880b015c8b` conflicts in `policy_budgets.json` and `tests/debug_collect.py` only. Part 1 (8b7a4d2e18) edits `debugger.py`, `diagnostics.py` and `store.py`; the port starts from part 1's merge and re-resolves there.

## Owning seam

`debugger.py` (the week, the trace, the bundle shape) and `diagnostics.py` (the download, its redaction and its cap) own every change: the cycle seam, the roster's live owner of both. `draw_range.diagnostics_view` (draw_range.py:943) is a read-only view of `DrawRange`; carry 6 changes what it publishes and touches no learner state, so the learner seam's ownership of the rows (`DrawRange.as_dict`, draw_range.py:539; `MapRows.as_columns`, draw_range.py:249) is unchanged: one owner per concern. `pump_arbiter.py` is only called (`state_for`, `ArbiterState.last_pass`); `tools/replay/` and `dev/audit/harnesses/` are the D15 readers.

## Shape

1. **Pass-record hook (carry 3).** F's `debugger.pass_record` does `getattr(pump_arbiter, "pass_record", None)`, a function no release has. It becomes `pump_arbiter.state_for(coordinator).last_pass` (pump_arbiter.py:519, :395). At b094e2873f `state_for` moves to `arbiter_record.py` and `pump_arbiter` re-exports it (`state_for as state_for`), so the hook survives that predecessor unchanged; the fixer re-reads it after both merge. `last_pass` is `None` off a flow set-point install or before a Control pass, so the manifest's absent arm stays, its text changed from "this release's arbiter publishes no pass record" to the reason that is now true. `arbiter_cells` already reads a dataclass: `PassRecord.defrost` lands as 1/0, `mode`, `duty` and `origin` as text cells through the trace's text rule (S2), `at` as a gap.
2. **Window and map rows in the view (carry 6).** `diagnostics_view` adds, absent when empty as `as_dict` does, the map rows as `as_columns()` strings and the running-draw window rows (`samples` with their aligned commands) in the same comma-joined column encoding, one string per column (drawn, asked, command low, command high). The row builder in `as_dict` is extracted once and read by both, so the store record and the download cannot disagree. Column strings, not nested lists: `download_bytes` measures at indent 2 (debugger.py:369), where a list puts every cell on its own line.
3. **The cap measures the rest of the file (carry 2).** The view rows sit outside the debug bundle, in the part of the file `DOWNLOAD_HEADROOM_BYTES` (debugger.py:84) only estimates; P7's margin was 226 bytes at 35402f7817. `diagnostics.py` builds the non-debug sections first, measures them at indent 2 by the same encoder, and passes `capped` (debugger.py:375) `cap = INLINE_CAP_BYTES` less that measurement; `DOWNLOAD_HEADROOM_BYTES` then stands only for Home Assistant's own wrapper. The drop order is F's (snapshots, history hours, oldest trace days, history); the view rows are never dropped, because they are the band fit's only download source and are bounded (`MAP_ROWS`, `WINDOW`). Redaction runs over the assembled file as now.
4. **Store wear (carry 4).** Kept as disclosed (approved note, C10): a per-day trace document loses on a second store document and its migration, against the owner's one mechanism. F's `docs/configuration.md` paragraph stands with the day-7 volume re-measured at the head.
5. **Sweep readers (carry 5).** `debug_ingest.py` and `draw_map_linearity.py` read `diagnostics_view`'s `last_sweep` (2cbaa6cc09, `sweep_yield`) and weigh each level by its `steady_minutes`: a level under `SEGMENT_STEADY_MIN` steady minutes is reported as collapsed, never fitted, and a kept level's weight is its minutes, never its presence.
6. **Carries 0 and 1 (S2, S4).** F's `hpo-debug/2` manifest is the shape marker; the body's table ties each field to its D15.md step with its 168 h size and retention. S4's D15.md line and its `files_tokens` raise are policy: they merge only on the owner's approving review (`budget-raise-gate`, 0013).

```
cycle ─► debugger.DebugCollector.sample(now, arbiter_cells(state_for(coord).last_pass))   [trace minute]
download ─► diagnostics: sections (… draw_range.diagnostics_view: summary, effective, learned,
            last_sweep, map_rows, window_rows) ─► rest = bytes(sections)
         ─► debugger.capped(bundle, key, cap=INLINE_CAP_BYTES - rest) ─► redaction ─► file
```

Invariants: no store schema change from carry 6 (`ACCURACY_STORE_VERSION` unchanged); a download from a store without rows has neither key; the file fits `INLINE_CAP_BYTES` whatever the rows weigh; no second recorder.

## Alternatives

- **diagnostics.py publishes `c.accuracy.draw.as_dict()`**: lost; it couples the download to the store schema from a second module and republishes the idle, ceiling and overdraw records the view already summarises.
- **Refuse carry 6** (the band fit stays debug-week only): lost; the carry asks the fit from a plain download and the rows cost a bounded column string.
- **Keep the headroom constant and raise it**: lost; it is a guess either way, and a guess low breaks the cap silently, which is what the 226-byte margin measured.
- **Rebuild F from the note**: lost, as in the approved note: F's harnesses and gate checks are the measured shape.

## Sibling sites

`git grep -n -E "diagnostics_view\(|\.as_dict\(\)|as_columns\(|capped\(|DOWNLOAD_HEADROOM_BYTES|last_pass|pass_record" -- custom_components/heatpump_optimizer tools/replay dev/audit/harnesses`: every `capped` call is diagnostics.py's one; `DOWNLOAD_HEADROOM_BYTES` readers are `capped`, the inline-fit check (debugger.py:476) and `d15_trace_budget.py`, all moved to the measured cap; `last_pass` readers are `pump_arbiter`, `draw_range.note_pass` and the hook. The other modules' `diagnostics_view` rows are not rows-bearing and are out of scope.

## Evidence, by file

- `tests/debug_collect.py`: F's checks, re-run failing at the merge base and passing at the head; new: the hook reads a real `ArbiterState.last_pass` (control: at the merge base the manifest says `arbiter: absent` and `debug_ingest` reports `trace-arbiter` unfinished); a bundle whose non-debug sections are near the cap drops trace days instead of overflowing (fails under the constant headroom).
- `tests/features.py` (draw range block): `diagnostics_view` from a store with map rows carries `map_rows` equal to `as_dict()`'s (control, carry 6: absent at the merge base), and neither key from an empty store.
- `dev/audit/harnesses/d15_trace_budget.py`: `--bundle` extended to price the view rows at indent 2 with A's stored rows (`draw_map_rows.py --synthetic`) and learners-p2's sweep record; `--writes` for the day-7 volume; `--replay-null` as F's null.
- Carry 5: a synthetic `last_sweep` with one zero-minute level; the reader's fit with the level weighted by presence differs from the minutes-weighted fit (the null), and the reader reports it collapsed.
- Mutation over the port's diff (`tests/mutation_table.py --scope changed`), target lines: the hook, the view's two keys, the cap subtraction, the reader's weight. D3 pins: ADR-011 parts 2 to 7; no edited function is a pin's, so each derives at the merge base after part 1 merges.

## Hot files and serial position

After R11-SEAM-cycle-reporting (`debugger.py`, `diagnostics.py`, `store.py`), R11-SEAM-actuation-writes (`state_for`'s move) and whichever group lands `last_sweep` (`draw_range.diagnostics_view`, `store.py`). `tests/guard_pins.py` and `tests/features.py` are shared with the D3 pin groups. No p1/p2 split: the change set adds no input a restoring job's pinned grader registers that F's build did not, which the fixer confirms with `tools/policy/field_coverage.mjs`.

## Notes for the fixer

- The ratchet is at budget on main; F's re-records were against older budgets. Re-measure `python3 tests/structure.py` at the merge base and pay before handoff. Carry: R11-SEAM-cycle-reporting-p2
- Every figure above from 35402f7817 or the F tag (58,058 bytes, 226 bytes, the day-7 MB range) is a snapshot: re-measure at the merge base. Carry: R11-SEAM-cycle-reporting-p2

## Decisions routed

- decision: orchestrator. `last_sweep` and `sweep_yield` exist at handoff/r11-seam-learners-p2 2cbaa6cc09, not at R11-SEAM-learners a1d4ca8ccd, and the roster at 576124696c has no learners-p2 group; this group's `after` names R11-SEAM-learners. Carry 5 and the learners-p2 edit of `draw_range.diagnostics_view` need the edge to name the group that lands `last_sweep`.
