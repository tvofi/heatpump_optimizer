INCOMPLETE
# R13-SEAM-HOLD-LEDGER, second reader from the home's side
Read at 52a3883b39, proven at b0f0e2cc51 (the head at 01:41Z), v12.0.0 as the control.

## Findings, by weight
1. BLOCKING, proven by a probe, worse than v12.0.0: a renamed entity stays on the plan's value for good.
   Who: a home that renames the heat pump's switch, its mode select, the tank number or the curve offset in Home Assistant while the plan holds it, picks the new name in the options, and turns the optimizer Off, disables it or removes it before the plan changes that entity again.
   What happens: the heat pump stays switched off; the mode stays Heating or DHW only; the tank stays at 40; the curve stays at +2. What should: on, Heating + DHW, 50 and 0, as v12.0.0 gives back.
   Numbers: five cells by three exits, 15 of 15 left at b0f0e2cc51, 0 of 15 at v12.0.0. Controls: the same run without the rename gives back all nine entities (52a3883b39); a rename followed by one change of the entity gives back the switch and the mode.
   Why: a hold follows a rename only in `off_restore._captured`, reached from `async_arm`, which runs only when a write is due. The new entity already stands on the plan's value, so nothing is written and nothing armed. For the switch `async_arm` also returns before it, at `if hold is None and _reads_off(hass, restorer): return True`. The old hold stays in `left` for a name that is gone, and a week later the repair asks the person to set that name. Sent to the builder 01:44Z.
2. Proven, no worse than v12.0.0: after a rename the space set-point (45 stays 38) and the hot-water circulation pump (on stays off) are left too. The pump was right at 52a3883b39 and is left since 3134eacbff. The mixing valve and the frequency are right now, where v12.0.0 left them.
3. Small, proven at 52a3883b39, worse than v12.0.0: the hot-water set-point is changed in the options (50 to 55) and the optimizer turned Off before the next pass. The tank stays 50; v12.0.0 wrote 55. `same_stands` sends nothing because `hold.written` and `hold.before` are both the old 50. 2 of 5 orders, 0 of 5 at v12.0.0.
4. Small, by two lines: the repair `hold_not_returned` is gone after the next restart of Home Assistant. `_owe` calls `issues.set_issue` without `persistent`, whose default is `persistent: bool = False`; a hold in `left` has ended by then, so nothing raises it again while the entity still stands on the optimizer's value.
Not settled, by reading: `_supply_restored`, `_space_restored` and `_restore_recorded` ignore the entity id they are given, so a hold given back on an old entity clears the record of the new one; `landed` saves the off-restore file on every landed write; `hold_migration` tests domains by its own list, not `pump_mode.WRITABLE_DOMAINS`; h8 leaves the water set-point, the frequency and the hot-water circulation pump on the plan's value while the pump cools.

## Followed and found right
- Finder's harnesses, run at 52a3883b39 (the base not run by me): h1 0 of 30 and 0 of 30 left; h2 sibling 0 over 24 cells, retry 0; h4 stranded 0 cycles; h8 stranded off 0 cycles; h7 none of 15 holds never released; h11 0 of 13 entities not returned; f74 0 writes to the wrong entity; f75 a fault hold no longer trips the fallback.
- f71 and f76 stop at the head with an error: they read `pump_arbiter.ROW`, which is gone. s3-71 and s3-76 are closed by reading only: `_not_ours` runs every cycle, `_refusal` checks that the entity answers.
- A house without hot water: `_mode_for` and `_dhw_write` are the same code as in v12.0.0, so mode and tank are given back as before.
- The disinfection switch, outside the table, keeps its own record per entity id, saved before the ON. By reading.

Left: the test that pins each finding, and whether it fails without the fix; f71, f76 and h10 at the head; the sibling places other than the disinfection switch; the unsettled points.
