Question: the approved design (3047aee67e, section 9) builds Part A's coordinator.py wiring only after R11-D12-wood-hp-tank-probe merges and Part B only after R11-OWNER-WOOD-COST-SAVING (4067) merges; all three predecessors are open at origin/main 8a9c9a5e54. Wait for 4112 to merge and re-dispatch Part A then, or build a Part A slice now that leaves coordinator.py untouched (a departure from the design, so it needs the orchestrator's or owner's word first)?

Seat: fixer-r11-d12-wood-plant, group R11-D12-wood-plant, base origin/main 8a9c9a5e54 (2026-12-06).

Refusing rule: fixer.md step 17, "a group's architect note followed; a departure is raised, not made", against design.md at 3047aee67e section 9: "Part A, then Part B. `coordinator.py` after R11-D12-wood-hp-tank-probe merges; `wood_fuel.py` and `ledger.py` after 4067 merges". The brief's `After:` names R11-OUTSIDE-HYBRID-SOURCE and R11-D12-wood-hp-tank-probe.

Predecessor state (`gh api repos/tvofi/heatpump_optimizer/pulls/<n> --jq '.state, .merged'`, 2026-12-06):
- 4112 fix/r11-d12-wood-hp-tank-probe, head d5176676fe: open, merged=false
- 4067 fix/r11-owner-wood-cost-saving, head 900316db89: open, merged=false
- 4106 fix/r11-outside-hybrid-source, head a2272f6e08: open, merged=false

Why Part A cannot be built against this base as designed:
- 4112's only production hunk is the `ExternalHeatObservation(` constructor in `_update_external_heat_detection` (its `hp_tank_temp=` argument, via `tank_levels`). Part A's two refusal flags (W6b-d) are new arguments of the same constructor.
- Matrix rows 2 and 5 ("hp from the model (predecessor)"; "folded, no buffer probe: F = 0, E None") assert behaviour that only 4112's hunk produces. At 8a9c9a5e54 `hp_tank_temp` is still `ctx._current_state.buffer_tank_temperature`, so those rows cannot be tested here.
- Part B's W3d is written against 4067's `wood_settlement` and ledger split (design section 1, at 58280d6ead); `wood_settlement` does not exist at 8a9c9a5e54 (`git grep -n "def wood_settlement" 8a9c9a5e54 -- custom_components` prints nothing).

No code was written, so nothing was pushed to handoff/r11-d12-wood-plant and no body was pushed.
