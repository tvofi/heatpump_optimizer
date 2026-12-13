Design review: revise 2649cad5ed654fa593d3fd773860a18a037f777a architecture-unsound

Round 2 of at most 3. I read design.md at 2649cad5 from a detached worktree and the code at the named base 5c7dbfa9. `git diff --stat d6c5338c..5c7dbfa9` over the ten modules, objective.json and seam_map.json prints nothing, so the round-1 symbol checks still hold. Steps 1-6 run. I reran nothing, because there is no code. The vacuous probe was not run either: the design ref has no code head.

## Revise point (1)

1. design.md:19-33 (payment P1) and :195 ("No `after` edge"). This is step 5: two designs claim one seam. Design R11-AI-SETUP-ASSISTANT was approved at c2f7dd7b (design-verdict 4ff78a55), and its part 1 is open as PR #4271 (head b783d212, "the page save table"). That PR rewrites the same lines P1 spends. It removes `check` from `_registry_step` and from `_page`. It moves every page's check into a `_SAVES` table in config_flow.py. It turns `async_step_heat_curve` into `_registry_step("heat_curve")`, with `"heat_curve": partial(_registry_save, check=lambda flow, submit, stored: _heat_curve_errors(flow.hass, submit, stored))` as a table row (`git diff $(git merge-base origin/main b783d212) b783d212 -- custom_components/heatpump_optimizer/config_flow.py`). So P1's hass keyword on `_registry_step` and its heat_curve conversion conflict with #4271's mechanism. P1's measured saving of 3 lines is also the same duplication #4271 already deletes and books as its own payment (design R11-AI-SETUP-ASSISTANT, "Cost in CF"). Whichever lands second cannot claim it. That leaves the config_flow.py +3 with no planned payment, the exact gap the round-1 point was raised for. Fix wanted:
   - name R11-AI-SETUP-ASSISTANT as an `after` edge;
   - bind the solar_pv save check as one `_SAVES` row whose check reaches `flow.hass`, the way #4271's heat_curve row does, with the check function staying in the PV-forecast module;
   - drop P1;
   - recount config_flow.py's additions against #4271's shape (field row, `_SAVES` row, imports);
   - name a payment that improves the code, re-measured at a merge base that contains #4271, with its `Architecture score: dS`. If none exists, state the budget-raise case under the owner ruling of 2026-12-13, listing each payment tried and its dS, and mark it `decision: owner`.

## Decisions open

- decision: orchestrator. The ordering between this group and R11-AI-SETUP-ASSISTANT: whether this group waits behind #4271 as point 1 assumes, or the reverse with #4271 rebased over P1. Routed in this first round on the new seam; it is not a revise point. Point 1's fix assumes the approved design keeps the seam.

## Checked and holding

- Owner ruling 2026-12-13, for the code that stays out of config_flow.py and const.py:
  - The save check was never in config_flow.py. It is placed in its owner, the PV-forecast module, which owns the attribute contract.
  - The key and its age entry stay in const.py beside `INPUT_MAX_AGE_MINUTES` (const.py:327).
  - The refusal to move the `DEFAULT_PV_*` defaults into pv.py is sound: config_flow.py and entry_config.py would then import a model module only for defaults.
  - No move is made only to fit.
- coordinator.py: moving the step-0 overwrite, the baseline default and the summary of `_pv_forecast` (coordinator.py:9525-9549) into a pure function in pv.py puts them with the PV model that owns them. The net loss larger than 2 is planned, not measured. The note's fallback (stop and ask the owner before pushing if `module_excess_loc` rises) is CLAUDE.md rule 2's.
- Round-1 carries g1-g6 are answered in the note: grid passed down from `_forecast_arrays` with keyword-optional parameters that keep guard_pins.py:5757 and :6079 valid; replay_doc.py's two pieces stated once; snow-damping row; meter `peak_kw > 0`; sample coverage; mW.
- D12 matrix: a row for every d12 cell the round-1 review enumerated, plus the snow, `peak_kw` 0 and meter rows. The population registration is owed, and the note says so. No battery and no third-party provider is a cell.
- Sibling sites: `_pv_surplus_series`/`_pv_forecast` are called from coordinator.py:7201 and :7275 and from guard_pins.py only. They are all covered.

## Notes for the fixer (carried, not revise points)

- design.md:42-45: measure coordinator.py's net with `python3 tests/structure.py` before handoff. The new reader construction, the module call, the merge call and the two grid parameters may absorb the 10 or so lines moved out. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (item r2a)
- design.md:117: a 1440 min age for a forecast entity refreshed a few times a day is a design choice. Pin it with a test at the boundary, as for the other `INPUT_MAX_AGE_MINUTES` entries. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (item r2b)
