# P-R11-SESSION-WAKE — a wake that reaches a harness-hosted orchestrator

Measured 2026-12-07: `s9/wake-arm.sh` re-ran `s9/wake.sh` in a detached loop for 71 min. `last_wake.epoch` stayed under
270 s throughout, so every liveness read reported the wake healthy, while no wake reached the session: a detached
process's exit notifies nothing. The same session restarted beatd and tick_loop without `/opt/homebrew/bin` (node) and
without the registered `gql-reads` / `tick-loop-prepr-skip` env, and roster-drain, carry_fold and five darwin
self-tests failed `FileNotFoundError: node` until the beat was relaunched.

Prototype: `r11/proto/loop-watchdog/` (`wake_loop.sh`, `guard.sh`), registered as overlay `loop-watchdog`.
Proposed permanent fix: `tools/audit/seat/wake.sh` prints one sentinel line per exit and the liveness check reads the
session's monitor (not an epoch file) as the wake's liveness; `beatd.py`'s launch record and `tick_loop.sh` carry the
PATH they need, so a relaunch cannot drop node. Uses: 1. Cost: about 40 min.
