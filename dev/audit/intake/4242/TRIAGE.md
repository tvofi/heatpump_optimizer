# Intake triage: #4242, a hot-water "by" deadline

Measured at `86376ab448247b5e178948834d01d488c32c617a` (origin/main, 2026-12-11). The issue text is quoted as data.

## Verdict

**(c) mostly expressible today, with one defect reproduced against the documented effect.** The request is folded into round 11 as the defect fix and its documentation. The new option is not built without a further decision (Route).

- **Expressible today.** A 15-minute window starting on the planning step at or before the shower is a deadline in the sense the issue asks for. Inside a window the tank must be at the hot-water minimum and "ready" when the window opens (`dhw_planner.py` `_dhw_window_floors`: ready = minimum + the window's expected draw + standby + margin, capped at the charge limit). Outside the window only the idle minimum applies. The charge is placed cheapest-first before the window opens. Reproduced: arm `aligned` below.
- **Reproduced defect.** A window opening between two 15-minute boundaries binds at the *next* boundary, so hot water is ready up to 14 minutes after the time typed. `docs/configuration.md` (rows "When you need hot water") says "The tank is heated in the cheapest hours before each period". Arm `deadline` below: window `13:40-13:55`, tank 43.2 °C at 13:30 and 46.2 °C at 13:45, with the charge in the 13:30–13:45 step, which straddles the 13:40 shower. The reporter's 10:40 shower is the same off-grid shape.
- **Not reproduced: the lukewarm Friday as a planning gap.** In the rig the morning-window-only plan coasts the tank to 45.0 °C at 10:30 on its own. The reporter's tank read 32–36 °C at 10:40 after a `07:00-09:00` window whose minimum was 45 °C, so the morning window's own requirement was missed by about 9 K as well. That points at delivery, the stall the same reporter describes in #4243 (the tank stalls near 43.5 °C above the pump's DN 22 priority switch), not at the plan's placement. Not measured on their install: no diagnostics bundle.
- **Not reproduced: "45 °C always" raising *cannot hold the hot water minimum*.** The reporter's configuration already holds a 45 °C minimum. Not driven here.

## Evidence

`dev/audit/intake/4242/repro_deadline_window.py`. One full `HeatPumpOptimizer.optimize` per arm from 06:00 on a Friday: charge limit 55 °C, minimum 45 °C, idle minimum 40 °C, 250 l/day, the default tank at 32 °C, a price curve whose cheapest block opens 5 minutes after the shower. The shower's reading is the lower of the two boundaries around it.

```
$ PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/intake/4242/repro_deadline_window.py
RESULT shower=10:40 arm=morning windows=07:00-09:00 tank_h30=45.1 tank_h45=45.0 last_charge_before=08:45 first_charge_after=15:15 charge_steps=11 dhw_kwh=6.8 dhw_cost=9.132
RESULT shower=10:40 arm=deadline windows=07:00-09:00,10:40-10:55 tank_h30=43.9 tank_h45=46.3 last_charge_before=08:45 first_charge_after=10:30 charge_steps=12 dhw_kwh=6.84 dhw_cost=9.109
RESULT shower=10:40 arm=aligned windows=07:00-09:00,10:30-10:45 tank_h30=46.3 tank_h45=45.6 last_charge_before=10:15 first_charge_after=15:15 charge_steps=12 dhw_kwh=6.78 dhw_cost=9.055
RESULT shower=10:40 arm=wide windows=06:00-11:00 tank_h30=46.9 tank_h45=47.0 last_charge_before=10:15 first_charge_after=10:30 charge_steps=20 dhw_kwh=6.92 dhw_cost=9.003
RESULT shower=13:40 arm=morning windows=07:00-09:00 tank_h30=44.2 tank_h45=44.2 last_charge_before=08:45 first_charge_after=15:15 charge_steps=11 dhw_kwh=6.8 dhw_cost=9.132
RESULT shower=13:40 arm=deadline windows=07:00-09:00,13:40-13:55 tank_h30=43.2 tank_h45=46.2 last_charge_before=08:45 first_charge_after=13:30 charge_steps=11 dhw_kwh=6.75 dhw_cost=8.998
RESULT shower=13:40 arm=aligned windows=07:00-09:00,13:30-13:45 tank_h30=46.2 tank_h45=45.6 last_charge_before=13:15 first_charge_after=none charge_steps=11 dhw_kwh=6.7 dhw_cost=8.962
RESULT shower=13:40 arm=wide windows=06:00-14:00 tank_h30=52.1 tank_h45=52.4 last_charge_before=13:15 first_charge_after=13:30 charge_steps=31 dhw_kwh=7.5 dhw_cost=9.098
VERDICT deadline_expressible=yes offgrid_window_binds_late=yes shower=13:40 morning=44.2 deadline_1340=43.2 aligned_1330=45.6
exit=0
```

- **Deterministic**: two runs print byte-identical output.
- **Null control**: arm `morning`. The same solve with no added window does not hold 45 °C at 13:40 (44.2 °C), so the aligned arm's 45.6 °C comes from the window, not from coasting.
- **Perturbation (the harness moves)**: `--no-window` drops the added window from the `deadline` and `aligned` arms. Both then read the morning arm's 44.2 °C, `VERDICT deadline_expressible=no offgrid_window_binds_late=no`, exit 1.
- **Cost of the shapes** (the 13:40 arms): the aligned window holds 45 °C at the shower for 8.962 against the widened window's 9.098 and 31 charge steps against 11. That is the reporter's "holds 45 °C for five hours instead of one charge", measured in the rig.
- **Where the late binding comes from** (code read, for the fixer to confirm): `_dhw_window_floors` builds `in_window` from `hour_in_windows(hours_mod[i], day(i + 1))` and `window_starts` from its rising edges. A window opening inside a step is first true at the step that ends after the opening, so its ready temperature lands on the following boundary.

### Duplicate search

- `gh api -X GET search/issues` over `repo:tvofi/heatpump_optimizer`, `is:issue` and `is:pull-request` each, for: deadline dhw, high idle, hot water by, shower. No hit other than #4242 asks for a deadline or a second idle tier. Nearest: #700 (closed; weekend and holiday hot-water profiles, the day tiers a window already has), open PRs #4223 and #4224 (a charge after a restart; the hot-water leg minimum), neither about when a window binds.
- Roster `dev/programme/rosters/wave-r11-groups.json` at `handoff/audit-r11-roster` `cea8c87616814089eb3ab34ae4564d929a6e9707`. A case-insensitive filter over every group's JSON for deadline, high idle, shower, `dhw_windows` and `dhw window` returns no live group.

## Route

New group **R11-OUTSIDE-DHW-DEADLINE**, defect fix plus documentation, size M, no design stage: the window's documented effect already defines the answer. Its brief (on the roster) carries:

1. a window binds at the boundary at or before its opening, so the tank is ready by the time typed: the late-binding fix, behind a failing test first;
2. `docs/configuration.md`: a deadline is written as a short window (`Fr 10:30-10:45` for a 10:40 shower), and the window's minimum and ready rule apply to it;
3. the null control: every window on the 15-minute grid plans byte-identically, goldens unchanged.

**The new option (`dhw_deadlines` or a high-idle tier) is not on the roster.** What a short window cannot express is a deadline temperature other than the hot-water minimum (the high-idle shape's own `dhw_high_idle_temperature`). The reporter's minimum is already 45 °C, the temperature they ask for. Building the option is a design-first L group, and the question for the reporter is whether an aligned short window meets the need once the late binding is fixed. If it does not, that answer is the instance a design group is folded on.

### D12 combination matrix (for the group's fixer)

| # | window | tank sensor | other | today | expected after the fix |
|---|---|---|---|---|---|
| 1 | opens on a boundary (`13:30-13:45`) | present | — | ready at 13:30 (reproduced) | unchanged: **null control** |
| 2 | opens inside a step (`13:40-13:55`) | present | — | ready at 13:45 (reproduced) | ready at 13:30 |
| 3 | as 2 | absent | — | ready at 13:45 by plan | ready at 13:30 by plan |
| 4 | as 2, weekday selector (`Fr 13:40-13:55`) | present | — | by the code path, as 2 | as 2 |
| 5 | as 2, per-weekday override key | present | — | as 2 | as 2 |
| 6 | as 2, wrapping midnight (`23:50-00:10`) | present | — | not driven | ready at 23:45 |
| 7 | as 2 | present | legionella due the same day | not driven | the cycle is not moved |
| 8 | as 2 | present | away or holiday overlay | not driven | suppressed as windows are |
| 9 | as 2, on a DST change day | present | — | not driven | the rule holds in local time |
| 10 | under 15 minutes (`13:40-13:50`) | present | — | documented as possibly never taking effect | binds at 13:30, or refused at entry: the fixer picks one and documents it |

## Reply draft

Thank you for the detailed write-up and the Friday example. What we found:

1. **A "by" time can be written today as a short hot-water window.** Inside a window the tank must be at the hot-water minimum (45 °C in your setup) and ready for the window's expected use when it opens, and the charge goes into the cheapest steps before it. Outside windows only the idle minimum applies. So `Fr 10:30-10:45` alongside your morning and evening windows asks for 45 °C by 10:30 and nothing after it. In a test plan with your settings this charged once before the shower instead of holding 45 °C all morning.
2. **We found a defect on the way: a window that starts between quarter hours (such as 10:40) is applied from the next quarter hour (10:45).** So the plan can still be charging during the shower. That contradicts our documentation, and the fix is planned as group R11-OUTSIDE-DHW-DEADLINE. Until it ships, start the window on the quarter hour at or before the shower.
3. **Your Friday looks like a delivery problem more than a planning one.** At 10:40 the tank read 32–36 °C, but your 07:00–09:00 window already required 45 °C, so the plan's own requirement was missed by about 9 K before 10:40 mattered. That matches the stall you describe in #4243, so it is followed up there.

If a short window, with that fix, does not cover what you need — for example a "by" temperature different from your hot-water minimum — please say so here, and a separate design for the deadline option will be planned. Progress shows on https://tvofi.github.io/heatpump_optimizer/plan/.
