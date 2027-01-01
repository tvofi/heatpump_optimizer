# fix-r13-gate-test-box, state
Done: tools/ci/record.py (format, writer, reader) with record_selftest.py, its governance.yml step and read set; on handoff-wip/r13-gate-test-box-wip, built on #5797 at dce92da2 (4a46bc9b plus the bot's closure re-record).
Next: the repository checks' reds, the scoped gate, BODY.md, TITLE.txt, RESULT.md.
Ruled out: gate.py reading records (R13-GATE-one-door, after the shadow); owed.py, the service and a key (the timed full set and the owner's answers on host and key are missing); tree by plain `git merge-tree` (depends on a clone's merge drivers); ssh-keygen (absent in boxes).
