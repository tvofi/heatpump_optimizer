# Carries from the hung-cycle repair

Times are the fixture house's: the plan switches the pump off at 06:30 and the plan is stale at 08:02.

## R13-SEAM-WRITE-DOOR

1. **A hand-back can end a pause under the 10-minute minimum.** A plan step that switches off at 08:00, with the plan
   stale at 08:02, gives off 08:00, on 08:02. A restore passes `supply_hold.hold_supply` by design, at most once per
   hang. Decide whether a stale hand-back waits for the minimum pause.
2. **The power switch's own call never returns.** Every restore of `pump_arbiter_supply` waits for the write in flight
   (ADR-R12-008), because a cancelled call may still land after it. The pump stays off until Home Assistant restarts.
   With the minute tick's hand-back waiting on the same key, three answers differ from before. Off answers
   with the pump still off, where it never answered. A switch-off that lands late, at 09:20, is followed by a switch-on
   in the same minute, where the pump stayed off for 30 minutes. A Home Assistant stop no longer waits its 10 seconds
   for the switch and, by reading, no longer logs "Gave up switching". A limit on that wait changes ADR-R12-008.
3. **Comfort mode with heating and hot water both blocked, and a hung cycle.** No plan is stale in a fixed mode, and the
   block's end is seen by the cycle only: off for the 8 hours measured. Off returns the pump. With no
   hang, or the same call failing at once, it is on at 08:01.
4. **A crash with the pump off, then a first cycle that hangs, or solves that all fail with no hang.** Off for the 8
   hours measured. A plan never solved has no age, so it is never stale, and a first cycle that hangs arms no tick. The
   persisted armed set still names the switch.
5. **The switch's hand-back ends the minute tick** (`_supply_restored`). Another output whose restore failed in that
   same minute waits for the cycle's end. By reading, not measured.

## R13-MESSAGE-PATH

1. **Nothing tells the person that a cycle hangs.** The published `plan_stale` is composed at the cycle's end, so it
   stays false; no event, notice, repair or sensor says that a call has not returned or which one. The pump is
   handed back silently. The minute tick runs throughout and can carry the message.
