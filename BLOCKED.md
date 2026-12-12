Question: every fix for #3529's start-up heating_dhw narrows the D16 unload hand-back ruling (tvofi 2026-11-15, ADR-004: each written entity is returned to its baseline once, on Off and on every unload). Which of A, B or C below may the fixer build? Recommendation: B.

Seat: fixer-r11-outside-restart-baseline-write, group R11-OUTSIDE-RESTART-BASELINE-WRITE, base 34f1196f9e2e5507311b30154e405ac13c212272. No code written; nothing pushed to handoff/.

## Step 1: which writer puts heating_dhw in the select

The unload hand-back writes it. It is not a start-up write.
- `__init__.py` `async_unload_entry` runs `off_restore.async_restore(..., "unload")`. That runs the ROW release `pump_arbiter._release_row`, which commands `baseline_row` = `desired(..., None, ...)`. `_mode_for` with no duty returns `MODE_HEAT_DHW` (pump_arbiter.py:1369 "return pump_mode.MODE_HEAT_DHW if pump_mode.option_for").
- The setup that follows makes no arbiter pass before its first solve. `async_setup_entry` sets `skip_first_solve=True`, and `_async_first_refresh_light` neither solves nor calls `_apply_action`. The real solve runs as the background task `heatpump_optimizer_first_solve`, and `_apply_action` -> `pump_arbiter.apply` waits for it. So the pump holds Heating + DHW until that solve lands, which is the 11-12 min gap.
- Every other select_option path at start-up was traced and none can write before the first solve: `_lead_mode` is reached only from `write_supply` (the cycle), `supply_hold.return_heating` runs on cooling only, and the arbiter's listeners and tick are armed only inside `apply`.

Probe: `/tmp/claude-0/-home-user-heatpump-optimizer/9ec924f9-0bbf-5c6b-8134-410deccb4f15/scratchpad/probe_reload.py` (scratch, sha1 3812c1da0c79245b2a9c6a7a23920179a809095a). It drives tests/plants.py `_PaCoord` with the Tuya options and the select reading Heating, runs one settled pass, then runs `_pa_unload` (the unload as async_unload_entry runs it). The no-unload rows are the null control:
```
plan=ssss unload=True: before, unload select writes, select after = ('Heating', [('select', 'Heating + DHW')], 'Heating + DHW')
plan=ssss unload=False: before, unload select writes, select after = ('Heating', [], 'Heating')
plan=dddd unload=True: before, unload select writes, select after = ('DHW (Hot Water)', [('select', 'Heating + DHW')], 'Heating + DHW')
plan=dddd unload=False: before, unload select writes, select after = ('DHW (Hot Water)', [], 'DHW (Hot Water)')
```
The unload rows end in 'Heating + DHW'. Their null controls keep the plan's mode.

Restart kinds:
- An integration reload (unload, then setup) shows the defect.
- An HA restart shows it only if Home Assistant unloads entries at stop, as off_restore's docstring claims. The contributor's confirmed HA restart (2026-12-08 12:16Z) came back as heating, and that is the brief's null control. Whether no unload ran or its write failed against the unavailable select cannot be told without the CSV.
- A pump connection loss writes nothing while the select is unavailable. If the plan went stale meanwhile, `_planned_duty` returns None and the arbiter writes the baseline row (pump_arbiter.py:1403 "result = None if inp.plan_stale else inp.plan"). That stale-plan hand-back is ruled (D16-s1-04).

## Why I stopped instead of building

- **No start-up writer exists to remove.** "Write the plan's mode at once" has no plan to use: the OptimizationResult is not restored across a restart, and the reload handover carries the payload only.
- **"Leave the mode untouched" means not handing ROW back on an unload that a setup follows.** That contradicts the ruled hand-back, which tests/features.py pins: "null control: unload with no fault writes the baseline row" (R11-OWNER-FAULT-HOLD block). Home Assistant gives no reload signal at unload time, so a reload cannot be told from a disable or a removal. A bare skip would leave a removed integration's pump in its last mode forever. CLAUDE.md asks that this be stopped and asked, not pushed and explained.

## Options for the owner

- **A.** Skip the ROW hand-back only on reloads this integration starts itself (`async_update_options`, the config-flow reloads), marked in hass.data before `async_reload`. The hand-back still runs on a UI reload, a disable and a removal. Partial: a UI reload keeps the defect.
- **B (recommended).** On unload, defer the ROW release by a grace window. A setup of the same entry within the window, with duty control in a plan mode, cancels it and keeps ROW armed (persisted), and the first plan retakes the pump. Otherwise the release is written: removal, disable, or a reload into Off, observe or duty-off. Covers every reload kind and keeps "returned to its baseline once". It changes the unload's timing, so the ruling's text in pump_arbiter's and off_restore's docstrings is amended.
- **C.** Keep the hand-back, carry the OptimizationResult in the in-process handover, and run one arbiter pass at the reload's setup. That writes the plan's mode within seconds, but the pump still sees Heating + DHW -> plan mode (two writes), and an HA restart is not covered.

#4223's rule (a charge the pump started stays kept) is untouched by A, B and C.

## Harness refusal (Friction)

The contributor's CSV (attachment on comment 7656108603, github.com/user-attachments/files/36264830/...) could not be fetched. The session proxy refused it: "This GitHub API path is not available: sessions are bound to their configured repositories". A seat with that file has to run the per-restart replay; this seat cannot.
