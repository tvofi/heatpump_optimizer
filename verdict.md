Design review: approve 073fa554da7cd274bf6ca72878743149dd9b956b

Round 2 of three. Reviewed from a detached worktree at 073fa554da (one file, `design.md`), with the diff from f3d7bce504. Code read at the base 44bcd608243a2333aecde2f6be61460c67f2bc58. Nothing was rerun because there is no code, and the vacuous probe has no code head to read.

## Round-1 points

1. class-open (DHW absent, role mapped): answered. The gate on `ctx._thermal_params.dhw_enabled` (coordinator.py:1520 reads that field at the base) hands `None` to both consumers. Row m9 states the behaviour as identical to m0 and is tested under section 6. The install's own question goes to #3529 (section 7).
2. harness (m1 against DHW only): answered. m1 is split into m1a (no DHW-only option: Heating + DHW kept, no leg, Heating written at the first pass at or after 11:54:45Z) and m1b (DHW only: an observed-origin leg backdated to 11:51:45Z, released at 11:54:45Z, not 12:01:45Z). Section 3's observed-leg bound gives the reason (no running duty is left to protect) and limits the bound to observed-origin legs, so m5's planned legs keep today's rule.

## Steps passed

- Seam (step 1): the vocabulary sits in `pump_mode.py` beside `_fold`, the reading in `pump_signals.read`, and the keep rule in `duty_switch._kept_leg`. `pump_arbiter` and `coordinator` only carry values, the way `defrosting` is carried (pump_arbiter.py:358, coordinator.py:4143). `rec.leg` is read and written only in duty_switch.py (:519-520, :616, :700). No other module writes into it.
- Shape (step 2): every changed behaviour is the cut named in #3529, or the note says why it has to move with that cut: the charge flag, the backdating and the learner skip.
- Siblings (step 3): the round-1 results still hold, and the new `note_mode_write\|rec.leg` enumerator covers the 3-tuple unpack at duty_switch.py:616.
- Evidence (step 4): m1a and m1b each fail at the base (Heating at 11:54:13Z). The m0 and m9 null control would move if the gate were mutated. The harness reads recordings only, which section 6 states.
- Consistency (step 5): I grepped every `design/*` ref for `_kept_leg|note_mode_write|with_dhw_under_way|served_leg|PumpSignals`. The only overlap still in flight is design/r11-outside-dhw-approach-learner (7953395ee2), and section 7 carries the rebase plus a pinned no-episode test. R11-OUTSIDE-DHW-SHORT-CHARGE merged as #4087 (72ffe93da1, which is in the base) and leaves `_kept_leg` unchanged.
- Cost (step 6): about 15 files, mostly role wiring. That fits L.

## Notes for the fixer

- Section 3's parenthetical test for an observed-origin write ("kept duty equals observed duty and the written mode gave none") also matches a planned DHW step that `_kept_leg` passed unchanged, for example wanted `dhw` while the pump was already observed in `hot_water` under Heating + DHW. That would backdate and observation-bound the integration's own planned leg, which breaks the m5 invariant. Mark the origin only where `_kept_leg` returned something other than `wanted`, which the arbiter has to carry to `_report_write` (pump_arbiter.py:1680-1708). Give m5 a sub-row for this case. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (item s1)
- An observed leg has no `previous`. `PumpSignals` gains only the duty and its start, so m3's "entered from hot water" cannot be computed from the inputs the design names. `_kept_leg` unpacks `previous` at duty_switch.py:616. Define it (None, so heating keeps 0, or the prior observed duty held in memory only), align m3's expected outcome, and test it. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (item s2)
- Consumer 1 sets `dhw_charge_under_way = (duty == "dhw")`, so a `defrost` mid-charge reads no charge. That also applies to the integration's own planned DHW legs (pump_signals.py:380-381 reads True there at the base). It contradicts the bound's own reason that a defrost interrupts a charge. Treat `defrost` as no reading (today's inference) in consumer 1, and give m2 a flag column. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (item s3)
- The observed-leg bound must be stated as an extra condition on the age rule (dhw_min from the observed start), not as a replacement for it. Otherwise a DHW-only write that keeps the pump charging holds itself for as long as the role reads `hot_water`. Pin it with a row: `hot_water` past dhw_min releases the leg. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (item s4)

No decision is open. The harness reports no token count for this seat.
