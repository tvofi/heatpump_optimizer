# Intake triage: #4243, Toshiba Estia R32 via ESPHome

Measured at `86376ab448247b5e178948834d01d488c32c617a` (origin/main, 2026-12-11). The issue text is quoted as data.

## Verdict

The issue makes four asks and one observation. Answered item by item:

| # | ask | verdict |
|---|---|---|
| 1 | document the switch + mode select + DHW climate mapping as a supported hot-water path | **(b) a documentation gap, confirmed**: no page names an ESPHome or template mode select, or says what a select with no readback costs. The reporter's select labels match the vocabulary exactly (`pump_mode.py` `MODES[*].options`: `Heating + DHW`, `Heating`, `DHW (Hot Water)`, `Cooling`, `Cooling + DHW`), so the arbiter drives it with no change |
| 2 | take the DHW climate, not the template select, as the evidence that hot water is made | **(a) a real defect, reproduced** on the ledger, and confirmed by code read on the hold. With the tank read at only one end of a step, the select's state alone decides the step's verdict, and an optimistic select's state is the optimizer's own write. Below |
| 3 | say "on/off only for space heating on this pump" | **refuted as stated**: the zone 1 climate can be mapped as the *Space-heating set-point entity* with *What that set-point entity expects* = *Indoor temperature* (`docs/configuration.md`, Heat pump telemetry rows). The arbiter then writes the plan's room temperature to it, and the pump's own weather curve turns that into flow. It is not on/off only. There is no flow-temperature handle, which is the reporter's point and is right |
| 4 | leave Cooling usable | **already the behaviour**: *No cooling circuit* is off by default, and off, "a cooling mode is left alone" (`docs/configuration.md` row `no_cooling_circuit`; `README.md` notice *The heat pump's mode reads cooling while the plan asks for heat*). No change |
| — | the stall above DN 22 with DN 6D3 = 1 | **not ours**: a pump-side setting the integration neither reads nor writes. Recorded for the reply. The same stall is the likeliest cause of the lukewarm tank in #4242 (`dev/audit/intake/4242/TRIAGE.md`) |

## Evidence for item 2

### Where the evidence comes from

| fact | anchor at 86376ab4 |
|---|---|
| The ledger's hot-water reading is the mode select's state | `pump_arbiter.py` `_observe`: `dhw_mode=mode == pump_mode.MODE_DHW`, `mode` read from `_slot_state(inp, "mode")` |
| A measured run is hot water on a tank rise **or** that reading | `duty_ledger.py` `_actual`: `"dhw" if rose or row["dhw_mode"] else "space"` |
| Two tank readings overrule the mode; one does not | `duty_ledger.py` `_against_plan`, `flat`: only when the tank was read at both ends |
| "Hold what it wrote" compares the slot's reading with the record | `pump_arbiter.py` `_observed` (`slot == "mode"`: the select's state) and `hold`. An optimistic select reads back every write after `ECHO_GRACE_S`, so the "pump does not take the mode" repair cannot fire on it. Code read; a harness would only restate the echo |
| No slot reads whether the pump is making hot water | the DHW set-point slot is read for its number only (`read_setpoint`); no `hvac_action` or `hvac_mode` of a DHW climate is read anywhere (`grep -n hvac_action custom_components/heatpump_optimizer/*.py`: `climate.py`, `entity.py`, `inputs.py` room readings, `replay_doc.py`) |

### Reproduction

`dev/audit/intake/4243/repro_echoed_mode.py`. It runs `duty_ledger.observe` and `close` themselves over one planned hot-water step, one pass a minute, with the meter reading a run and the select reading `DHW (Hot Water)` throughout. Only the tank evidence varies.

```
$ PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/intake/4243/repro_echoed_mode.py
RESULT arm=rose select=DHW_(Hot_Water) planned=dhw actual=dhw verdict=delivered tank_open=40.0 tank_close=42.0
RESULT arm=flat select=DHW_(Hot_Water) planned=dhw actual=dhw verdict=no-rise tank_open=40.0 tank_close=40.1
RESULT arm=one_end select=DHW_(Hot_Water) planned=dhw actual=dhw verdict=delivered tank_open=40.0 tank_close=None
VERDICT mode_alone_decides=yes control_flat=no-rise
exit=0
```

- **Null control**: arm `flat`. With the tank read at both ends, the same echoed select closes `no-rise`, so the tank sensor, when it reads, already overrules the mode. The defect is confined to steps where the tank is not read at both ends, and to the hold's repair.
- **Perturbation (the harness moves)**: `--mode-heating`. The one-end and flat arms then close `space-instead`, `VERDICT mode_alone_decides=no`, exit 1.
- **What the reporter saw** ("delivered" while `climate.…_dhw` was off; later rows `incomplete` and `dhw-instead`) is consistent with the one-end arm, but not established: no diagnostics bundle or ledger rows from the install were read. `incomplete` means the arbiter's passes missed a step's edge by more than `CLOSE_GRACE`, which this harness does not drive.

### Duplicate search

- `gh api -X GET search/issues` over `repo:tvofi/heatpump_optimizer`, `is:issue` and `is:pull-request` each, for: template select, optimistic, toshiba, estia, esphome mode, readback mode. No hit other than #4243 (and #4242, same reporter). Nearest: PR #1619 (closed; the hold-what-it-wrote rule itself), PR #4223 (open; a charge after a restart).
- Roster at `handoff/audit-r11-roster` `cea8c87616814089eb3ab34ae4564d929a6e9707`. A case-insensitive filter over every live group's JSON for optimistic, readback, read back, echo, `dhw_mode`, `duty_ledger`, toshiba returns no group about the mode's evidence. The hits (template, read back) are unrelated text.

## Route

New group **R11-OUTSIDE-DHW-EVIDENCE**, size L, **design first**: which signal counts as "the pump is making hot water" is a generalization choice (D12). The reporter's climate reports the pump's DHW heat/off as its HVAC mode. Another integration's climate may report `hvac_action` instead, or a binary sensor, or nothing. The design answers:

1. which optional signal, in which slot (the DHW set-point climate read for `hvac_action` and `hvac_mode`, a new hot-water-running entity, or both), and what overrules what when it disagrees with the select;
2. how a select with no readback is recognised (the state's `assumed_state` attribute where Home Assistant publishes one for an optimistic template: verify on a real instance), and what the hold does with it (no repair it can never clear; or a check against the new signal);
3. the ledger: a hot-water step closes on that signal when the tank is not read at both ends; with neither signal nor two tank readings it is `unknown`, never `delivered` on the write;
4. the null control: an install with a readback select and no new signal closes every row as today, goldens byte-identical.

The documentation of items 1, 3 and 4 is part of the same group's first pull request, a section of `docs/configuration.md` under *Pump duty control*. It states today's behaviour: the select vocabulary, the zone 1 climate as an indoor space set-point, cooling left alone, and the echo caveat with the tank sensor as the remedy until the design ships. It is written in user prose, so it is not a device page linked from nowhere (the R11 orphan-doc class, #3792).

### D12 combination matrix (for the designer)

| # | mode slot | hot-water evidence | tank sensor | today | expected |
|---|---|---|---|---|---|
| 1 | select with readback (Tuya fork) | none | both ends | tank decides, then mode | unchanged: **null control** |
| 2 | select with readback | none | one end | mode decides (a real reading) | unchanged |
| 3 | optimistic template select | none | both ends | tank decides (reproduced `flat`) | unchanged |
| 4 | optimistic template select | none | one end | the write decides (reproduced `one_end`) | `unknown` |
| 5 | optimistic template select | DHW climate reports heat/off | any | the write decides at one end | the climate decides |
| 6 | optimistic template select | DHW climate reports `hvac_action` | any | as 5 | per design question 1 |
| 7 | no mode slot, set-point gating only (GCHV) | none | any | `dhw_mode` false: run reads `space` unless the tank rose | per design question 1 |
| 8 | any | evidence entity unavailable or stale | one end | — | `unknown`, never the write |
| 9 | optimistic select | — | — | hold never repairs (code read) | per design question 2 |
| 10 | Heating + DHW (concurrent) | climate heat | any | reads hot water | unchanged |

## Reply draft

Thank you for the very complete mapping and the service-manual references. On your four points:

1. **Supported path.** Your select's options are exactly the words the optimizer already reads (`Heating + DHW`, `Heating`, `DHW (Hot Water)`, `Cooling`, `Cooling + DHW`), so the duty control drives it as it is. We will document this kind of setup, including what a select with no readback means, as part of group R11-OUTSIDE-DHW-EVIDENCE.
2. **Evidence of hot water.** We confirmed what you describe. The duty ledger takes "hot water is being made" from the operating-mode select's state. When the tank is read at both ends of a step, a flat tank overrules it (verdict `no-rise`). When the tank is missing at one end, the select's state alone decides, and on a template select that is our own write. The same applies to the check that re-sends a mode the pump did not take: an optimistic select always reads back the write, so that check cannot catch a missed mode. The fix will let a separate signal, such as your DHW climate's heat/off state, count as the evidence, and will close a step as `unknown` rather than `delivered` when there is none. It needs a short design first, because other integrations report this differently.
3. **Space heating.** It is not on/off only: map `climate.…_zone_1` as the *Space-heating set-point entity* with *What that set-point entity expects* set to *Indoor temperature*. The optimizer then writes the plan's room temperature, and the pump's weather curve sets the water temperature from it. There is no flow-temperature handle, as you say.
4. **Cooling.** That is already how it works: with *No cooling circuit* off (the default), a cooling mode is left alone.

On the stall: DN 22 and DN 6D3 are pump settings the integration does not read or write, so we cannot confirm your reading of them. It would explain the lukewarm tank in #4242, where the morning window's own 45 °C was also missed. If you can, a diagnostics download (the integration's *Download diagnostics*) from a day with a stall would let us check the ledger rows against the climate's state. Progress shows on https://tvofi.github.io/heatpump_optimizer/plan/.
