# fix-r13-settings-table: state
Done. Head 8864de170f on refs/heads/handoff-wip/r13-settings-table, twin on the same name with -wip (the uncut history).
## Done
- everything in the brief and its carries; RESULT.md says what ran where, BODY.md answers each carry
- the predecessor moved twice and was merged in both times; after its final head 0b422d248b every script was run again
## Next, for the lead
- merge R13-ASSISTANT-REMOVAL first, lower its script-run budget from 78 to 76
- the owner's yes on `const_modules_over_50` 4 -> 5, then record that row and the four improved ones
- `coordinator.py` is the last commit alone; it goes in when the lead says
## Ruled out
- no value for a dead tank sensor (a pinned test asks for its last number)
- strings for keys, or two tables, to get under the constants budget
- judging the quiet rows at a power of 1.0: they hold the pump's own switch, so they are not without effect
