# ciproxy-combi-layered-gate-194

VERDICT: PARTIAL

## Scope & Environment

- Main SHA: `d8f38327b87267b91f14ac81d5583ce166e986e0`
- Head SHA: `c86794fcd91d83cc76ff5f66b7d6b6427775bede` (`refs/heads/handoff/r12-owner-combi-layered`)
- Design SHA: `dad7d929e6fbe8794882e03f4d0ed72e1da1b932` (`refs/heads/design/r12-owner-combi-layered`)
- Design Verdict SHA: `ce4fcc18810ec15776569a6dcc3eed2df3a87c34`
- Python: `3.14.7` | NumPy: `2.5.5` | CPUs: `4` (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`)
- Policy context: Option 1B (`unasked` migrates/plans as `layered`, share `0`; `tank_in_tank` stays share `0` per Decision 3; Option 2A clean two-tank model).
- Scoring: 25 Dec single number per row (`bill + product-weighted comfort_terms + grid_cost + end_heat`, where `end_heat` prices net `(began - end)` thermal store change via `_deferred_energy_cost` with settlement caps capped at store max and `include_dhw=True`).
- Note on runtime guardrail (~40 min wall clock): On this 1.38-vCPU effective cloud container, closed-loop settled runs (`WARM=1`, `DAYS=1`) cost ~100-350 CPU-s per run at 2 h and ~400-1400 CPU-s per run at 30 min; completed paired slices are reported below with exact remaining slice specs if PARTIAL.

## Sanity Checks on Head

- `migration_check.py`: 194 active combi installs (`48 custom`, `48 external_station`, `48 internal_coil`, `2 None` -> `unasked` share `0.0`; `48 tank_in_tank` -> `tank_in_tank` share `0.0`; idempotent), 320 inactive installs unchanged.
- `path_check.py`: 194/194 active installs route lower-zone charge heat to buffer and 0 K to wood tank across joint, scalar, and batch walks.
- `zones_check.py`: 2- and 3-zone groups agree across joint and batch walks.
- `setpoint_check.py`: all 5 set-point/cap cases hold (`cycle >= everyday tank`).

## Second-Plant Comparison (`mixed` / `lay50`)

| Interval | Plant | Setup | Arm | Number (med / null spread) | Bill | Comfort | EndHeat | Miss (kWh) | RoomLow (K*h) | Starts | CPU/solve (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 120m | lay50 | field | main/today1 | 1033.32 (spread 1071.52) | 41.40 | 1528.92 | -1.24 | 0.262 | 13.82 | 6 | 12.56 |
| 120m | mixed | field | main/today1 | 111.91 (spread 2.17) | 57.85 | 53.28 | -0.30 | 0.404 | 0.00 | 7 | 6.23 |
| 120m | mixed | field | head/unasked | 51.77 (spread 0.02) | 40.19 | 11.59 | 0.00 | 2.096 | 0.00 | 10 | 10.04 |
| 120m | mixed | field | head/uniform@0.7 | 117.62 (spread 0.20) | 56.64 | 58.24 | 2.64 | 0.205 | 0.00 | 9 | 6.29 |

## 194-Install Matrix Summary (`lay50` settled, `WARM=1`, `DAYS=1`)

### Interval 30 min (completed paired installs: 0 / 194)

No paired installs completed at this interval inside the runtime guardrail.

### Interval 120 min (completed paired installs: 0 / 194)

No paired installs completed at this interval inside the runtime guardrail.

## Flagged Cells Outside Accepted Option 2A Residuals

Accepted Option 2A residuals:
- 1. `direct slab, cold week, mixed` (+0.14-0.16 kWh)
- 2. `wood tank, mixed` (+0.02-0.08 kWh)
- 3. `one pipe pair, family taps` (+10.0 cost vs 4.2 null spread while unasked)
- 4. `tank_in_tank, stirred` at 2 h (+0.12 kWh)

- None observed in completed paired `lay50` installs or `mixed` comfort rows.

## Remaining Slice Spec (Resume)

- Interval 30m: completed active indices (0/194): `[]`; remaining (194/194): slices `0..15` (`pos % 16 == s`), counts `[13, 13, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12]`.
- Interval 120m: completed active indices (0/194): `[]`; remaining (194/194): slices `0..15` (`pos % 16 == s`), counts `[13, 13, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12]`.
- Second-plant remaining: `d12-363`, `d12-97`, `d12-119`, `direct` (2h & 30m, `mixed` & `lay50`), `field` (30m `mixed` & `lay50`, plus `2h lay50 head/unasked`).
- Resume shard command pattern: shard remaining `active_194` indices by `pos % 16 == s` (`s in 0..15`) for both `every=8` (2 h) and `every=2` (30 min) across `main` (`d8f38327b8`) and `head` (`c86794fcd9`) with `seeds=(0, 1)`.
