# tick-speed cloud seat — status (instr-r11-tick-speed-cloud)

HEARTBEAT 2026-12-06 cloud seat started; resumed from handoff-wip/r11-tick-speed-resume (c334ea6a).
The local scratch (bus.sh.new, orchestrator_tick.py v3, timings) did not travel with the resume ref:
patches are being rebuilt from the RESUME.md description against origin/main f119b826.

CHECKPOINT 1: patches rebuilt against origin/main f119b826 (bus-tick-speed.patch, orchestrator_tick-fetch-skip.patch).
Self-tests (Linux, bash 5.2): bus unpatched 261/0, patched 261/0; tick unpatched 424/0, patched 433/0 (9 new checks;
skip reverted -> 3 fail). Patched orphans on the frozen state: 4 s, null control r11-tick-speed-nullctl reported.
Unpatched orphans on the same frozen state: running.

CHECKPOINT 2 (final for this firing): orphans equivalence measured on the frozen state (5 flag sets,
identical modulo age; unpatched 181 s vs patched 4 s); early orphans read added to the tick (436/0,
mutant fails); MEASURE.md and PROPOSAL.md written. Full tick not measurable in the cloud (GraphQL
refused). Re-fire: resume from this ref; the remaining steps are the Mac-owed list in PROPOSAL.md.
