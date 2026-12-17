Question: none open; the seat stopped on orchestrator command `CMD 1 STOP` (comms inbox, 2026-12-17), which relays the owner's report that the install recovered by itself minutes after the reboot. No fix pushed, no pull request.

Seat fixer-r11-hotfix-10416-plan-unavailable-1217, base 266f81f4cfac90d32bb953263ba4eaea495c81c7 (v10.4.16), control v10.4.15.

What was measured before the stop (host run, no Docker daemon in this container, real Home Assistant 2026.12.2 from PyPI in a venv, tests/nightly_ha.py's own `_stage` + `--inside` driver with IN_CONFIG/IN_DRIVER_DIR re-pointed at a scratch dir, api.tibber.com -> 127.0.0.1, TZ=Europe/Stockholm):

1. nightly_ha `--inside` at v10.4.16: entry:loaded PASS, all plan:* checks PASS, a12:migrates PASS (after=7 expected=7). One FAIL: `a9:no_growth` (ceiling tasks=1, max t/l/s=3/93/57).
   Control, same driver at v10.4.15: rc=0, every check PASS, a9:no_growth included.
   The a9 task-growth difference is v10.4.16-only on this host and was not chased further (#4329 moved refreshes onto entry background tasks). Carry: dismissed: seat stopped by orchestrator before triage; recorded here for the orchestrator to route.
2. Upgrade path (v10.4.15 boot on a seeded config, stop, swap the package to v10.4.16, boot the SAME config dir in a new process): entry LOADED, last_update_success True throughout; sensor.heat_pump_optimizer_plan_space_heating read `no plan` at t=0 s and `8 slots planned` from t=10 s on, sampled every 10 s for 240 s. It never read `unavailable`. (Seed has no DHW, so the DHW plan sensor was not registered: that D12 row is unmeasured.)
3. Not reproduced: plan sensors `unavailable` on v10.4.16, on either the fresh or the upgraded path, with the nightly seed's configuration. The owner's install configuration was not available to this seat.
4. Bisect (d42a3b30 / 1a50e099 / 0fb5ed84) not run: nothing reproduced to bisect.

Probe scripts were scratch only (not landed): a staged-driver runner and an upgrade probe booting real HA twice on one config dir.
