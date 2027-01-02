# R13-PAUSE, design: where it stands
Base: hold ledger 09b6786556 (handoff-wip/r13-hold-ledger-wip) joined with the timed wish 4cc3505325 (design/r13-timed-wish, note) and bccde33e90 (design/r13-timed-wish-wip, prototype). Conflict only in tests/structure_budgets.json.
Shape: the chosen mode is never overwritten. The pause is one wish in the one book (`wishes.py`); `coordinator.mode` answers Off while it stands; taking the wish out is the whole way back.
Next: prototype, then measurements (hand-back, device away, the end, restart, cold room, price outage, null control), then the note.
