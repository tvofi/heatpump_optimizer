# Round 12 Intake Re-verification: `R12V-D3-1`

- Seat: `R12V-D3-1`
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Report ref: `refs/heads/handoff/audit-r12-reverify-r12v-d3-1`
- Counts: `STILL_OPEN=13` / `FIXED=1` / `HARNESS_BROKEN=0` (14 total)
- Fixed: `#4717` (`D3-k1-7`, `coordinator.py:5435` killed by `tests/guard_pins.py:8170` `R12-SEAM-learners-sysid #4717`, 4 of 614 failed)
- Line shifts remapped for re-run: `#4717` (5430->5435), `#4718` (3094->3091), `#4719` (582->586), `#4724` (1453->1445, 1979->1964)
