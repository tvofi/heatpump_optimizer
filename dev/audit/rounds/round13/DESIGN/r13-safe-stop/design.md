# R13-SAFE-STOP: an off that ends by itself once nobody sends it again

Base `fc364c14c2fa` of `handoff-wip/r13-hold-ledger-wip`, with the write door in it; main `4989674191b5`. ADR-R13-001. Design only: `spike/spike.patch` applies to that base and is not for merging.

DRAFT. Nothing below is measured yet; every figure still missing is marked `open`.

## What is wrong today

An orderly stop of Home Assistant switches the pump on again. A crash, a power cut or a lost network does not: an off stands until a person comes. `open`: minutes of a day in which a stop leaves the house cold.

## Owners

| fact | owner |
|---|---|
| the time N after which the switch comes on by itself | the house's owner: a new option beside the switch, `heat_pump_switch_return_minutes`, 30 to 240, empty = none |
| the writes of the switch: when the off that stands was last sent, whether it is sent again | new `power_switch.py`; the one writer `switch_supply` moves there from `pump_arbiter.py` |
| that the switch has come on by itself at N | `power_switch.py`, kept in the ledger's store with the switch's entity, N and the date |
| which values are put back before such an off | the exit table `off_restore.HOLDS`: new exit `timed_off` on the pump's mode and the heating set-point |
| what a stop leaves behind, per device | the same table: one column more |
| whether the pump runs | unchanged: the cycle and the step tick |
| the row | `setup_check.py`, one rule more |

## Shape

Before: plan, off, sent again every cycle; the switch has no time, or nobody knows it.
After, where N is entered: mode and set-point are lent back, then the off, both under the arbiter's lock; the minute tick asks `off_again` and sends the same off through the same gates each third of N; a stop of Home Assistant ends the sending, and the switch comes on.

Commits that change no order are marked. Without N, or with a helper as the switch, `limit()` is None and every path is today's.
