Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. CRITICAL PATH. Group R12-NZONE-SCHEMA (size M).
Coordinator's deviation: you build on a reviewed, unmerged predecessor. Start from 517410fc8fe15f92ed50c49b35715d6ae8eb7867 (PR #4897's head, review merge; R12-SEAM-store), not from main. After #4897 merges, only main is merged in (never rebase). Your PR is opened only after v11.0.6 is tagged; you open none.
Read as binding input the approved design design/r12-nzone-physics-r2 (b41ce496): the schema must fit what NZONE-PHYSICS needs.

Roster brief:
Owner ruling (2026-12-21), Stage A (Zone groups, ADR-R12-032 approved shape; Stage-B-ready for Round 13 One zone per room). Add a new pure zone-group schema module under custom_components/heatpump_optimizer/ (under 600 LOC, free of Home Assistant runtime state) defining the indexed zone-group specification: stable group id, tuple of room entity ids from CONF_ROOM_TEMPERATURE_ENTITIES (bounded by ROOMS_MAX, where a one-room tuple requires zero schema migration in Round 13 Stage B), thermal mass, UA share, emitter share, emitter kind (direct or slab), slab mass and transfer, solar and floor-area shares, group temperature sensor entity, per-group comfort bounds, and an optional inactive Stage B actuation and thermostat binding slot. Provide lossless single-zone (K=1) and legacy two-zone (K=2) adapters, wire the EntryConfig parser in entry_config.py and the persisted domain schema in store.DOMAINS (store.py), and retire inline two-zone checks in entry_config.py (dup_pairs non-worsening; zero tests/structure_budgets.json raises). Do not touch coordinator.py.

Carries:
- Unrouted mutation survivors in this group's files, unpinned at main ed93672c (1 sites, each named as function, mutation, site hash): const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4 (run 50704142578). Kill each with a test and pin it, or triage it as equivalent.

Push to refs/heads/handoff/r12-fix-nzone-schema and the body with tools/audit/seat/body_push.sh. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. No budget is raised without stopping and saying so. Instrument freeze: no new tooling. Post DONE with the head40 and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-nzone-schema`