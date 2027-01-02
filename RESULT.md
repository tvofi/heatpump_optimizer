INCOMPLETE
# b-message-form: R13-MESSAGE-FORM made ready for its builder

The roster gives the group no finding and no carry; its whole content is its note and what the design of R13-MESSAGE-PATH hands it (Owners table, "Refused", "Cost").
Heads read: handoff-wip/r13-message-path-wip 0a45ec7175, handoff-wip/r13-settings-table-wip 76ab98b615, design/r13-message-path da1a06c1d6, plan/r13 c789cdac7b.

Settled so far
- The choices must act in the integration (the notifier's Outbox), not in the blueprint: a blueprint cannot read an entry's settings. The blueprint then only delivers and keeps its switches per group.
- R13-MESSAGE-PATH ships in v12.1.0, this group in v12.2.0: homes already run a blueprint with quiet hours of its own when the form's arrive. Both together must lose and double nothing; being tried.
- "Quiet hours" already names the heat pump's silent and off windows (quiet_windows.py, the card). The messages' hours need another word.

In work: PREP.md (rows, hold, tests, traps), two prototypes.
