Design review: approve 8504f3b664bd9eb2d2243f5e4b4624dd7705ebad

Group: R11-OWNER-CARD-STARTUP-LOADING. Note: `DESIGN.md` at 8504f3b664 (design/R11-OWNER-CARD-STARTUP-LOADING), round 2 of at most 3. This round reviews the delta from ccd50d0539 and whether the round-1 verdict's changes (a7126229b6) are resolved. Base read: origin/main 99d5cea938, in a detached worktree; `custom_components/` there is byte-identical to 266f81f4cf. HA sources: 2025.6.0 wheel (the floor), plus the 2026.12 citations carried from round 1. Seat token count: not reported by the harness.

Owner ruling, quoted (tvofi, 2026-12-17), on the round-1 `decision: owner` (D, the setup_retry reason text): "go with what you recommend". The recommendation was to cut D, so D is OUT, and the note's §1 removes it. The ruling's sequence is "design review then fixer", so a fixer may be dispatched on this approve.

## Round-1 required changes: resolution

1. **Resolved: every loading phase has a bound owned by HA or by the backend.**
   - Phase 1 is gated on an allow-list, `hass.config.state` in {`NOT_RUNNING`, `STARTING`}. That list matches HA's `CoreState` (2025.6 `core.py:397-405`). The unload writer at 2025.6 `helpers/entity.py:1425` does write restored-unavailable states, and `STOPPING`, `FINAL_WRITE`, `STOPPED` and undefined all fall to `null`.
   - The bootstrap timeouts the note cites match the 2025.6 floor (`bootstrap.py:141-145`).
   - Phase 3 is bounded by `first_solve_pending_bound_s` = the coordinator's own `update_interval` (`coordinator.py:3634`, set only there). It is published by the backend, so it is not a card-side N.
2. **Resolved, because its premise is gone.** Change 2 applied only "if D is kept". Without D, a failed entry reads "starting" only until HA's own RUNNING. Fixtures (a), (b) and (g) pin today's output after that point.
3. **Resolved.**
   - (a) The marker is derived from the payload. Only the light branch (`coordinator.py:6098-6110`) adds it. The handover branch (`_republish_handover_ages`, `:855-864`) mutates the handed-over dict and keeps any original `since`. Every full cycle builds a fresh dict. There is no attribute and no `finally`.
   - (b) **The payment was reproduced.** I built the §5 shape in a scratch tree: `_async_read_inputs` shared by both branches, the projection constant in `sensor.py`, the marker in `solve_gate.py`, both keys in `AssemblerSlice`, and the sensor pass-through. I then ran `tests/structure.py`. Base: `class_excess_loc` 16547, `max_class_loc` 7468, `module_excess_loc` 21600, `coordinator_attrs` 132, all at budget. Spike: 16541, 7462 and 21592 (three gains, recorded with `--record`), 132 unchanged, and no metric rose. `tools/audit/archscore/score.py --diff origin/main` gave `dS +0.0006 IMPROVES` (`coord_footprint` 2493 to 2492), the note's own figure.
   - (c) Resolved: a handover dropped on an away-override mismatch falls into the light branch and is marked.
4. **Resolved.** The shape is now A plus E. D is cut under the ruling quoted above, so there is no websocket call, no cache and no `ha_contract` pin.
5. **Resolved.** I ran `python3 tools/audit/enumerate.py d12-cells` at 99d5cea938: 88 level axes and 6 surfaces.
   - Every non-entity axis and every surface is named in a §4 row.
   - 34 `*_ENTITY`/`*_ENTITIES` axes fall under the row "every other optional sensor".
   - The unconfigured-keys null control is stated.
6. **Resolved.**
   - Hot files are listed.
   - `_setupPageHtml` is dropped from the overrides, and the reason holds: `setup.not_published` shows only in P1, where the dialog cannot open (N2).
   - `design/r11-owner-setup-process-view` (f60a68b943) puts its switch only in `_setupPageHtml` (`design.md:213`). That leaves `STRINGS` as the only shared site. PR #4331 (P1) shares no production file with this group.

## Decisions routed

- `decision: orchestrator`: the edge `R11-OWNER-SETUP-PROCESS-VIEW P2 after: R11-OWNER-CARD-STARTUP-LOADING` (§6). Ordering is not mine to settle. It does not block this fixer.

## Notes for the fixer (carried observations)

- Carry: R11-OWNER-CARD-STARTUP-LOADING (item N7). Open PRs touch this group's hot files at review time: #4333 and #4301 (`coordinator.py`, `payload.py`, CARD), #4330 (`coordinator.py`), and #4324 (CARD). At every rebase, re-run `tests/structure.py`, re-run `score.py --diff`, and redo the `--record`. Any metric that rises is a block, not a re-record.
- Carry: R11-OWNER-CARD-STARTUP-LOADING (item N8). Adding `_async_read_inputs` without its `tests/seam_map.json` entry fails `tests/structure.py` with `SEAM MAP REFUSED`, as the reviewer's spike showed. Add the entry in the same commit.
- Carry: R11-OWNER-CARD-STARTUP-LOADING (item N9). The §4 catch-all row covers 34 entity axes only by pattern. The fixture loop must iterate the `enumerate.py d12-cells` output and must not use a hand-written list, so that a new axis gets a fixture or fails the loop.
- Carry: R11-OWNER-CARD-STARTUP-LOADING (item N10). `first_solve_pending_since` reaches the card as HA's serialised ISO string, not as a datetime. Card fixtures must feed the serialised form, and the backend fixture should pin that the sensor attribute survives JSON encoding (P6).
- Carry: R11-OWNER-CARD-STARTUP-LOADING (item N11). Round-1 carries N1-N6 stand as restated in the note's §7.
