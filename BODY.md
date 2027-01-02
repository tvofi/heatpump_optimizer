## Summary

A pump the plan had switched off stayed off for as long as one call in an update cycle did not return. Home Assistant
sets no time limit on a service call and starts no refresh before the last one ended, and the hand-back of a stale plan
ran from the cycle only. The step tick now runs that same hand-back each minute, only while a cycle is in flight. It
also lands an Off that waits behind a hung call on another output.

Not closed: a call to the power switch itself that never returns (a restore waits for it, ADR-R12-008), and a full
block in a fixed mode while a cycle hangs.

## Test plan

- `tests/features_cycle.py`: a cycle whose reads never return, on a stale plan, is handed back by the next tick (supply
  on, frequency and valve to their readings before the optimizer); an Off behind a hung displace command lands. Both
  fail without the change.
- Null control: with a fresh plan, or with no cycle in flight, the same tick writes neither supply nor frequency.
- `tests/structure.py` passes with no raise.

## Release note

If a weather service, a device or a script behind the integration stops answering, the heat pump is switched back on
when the plan has become too old. Before, it could stay off until Off was pressed or Home Assistant was restarted.
