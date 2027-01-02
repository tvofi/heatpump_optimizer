# G46: Token & Capacity Usage Plan (02 Jan 15:45Z -> 06 Jan 00:00Z)

Plan written to `shared/usage-plan-0102.md` (copy included in this ref). Recommends **Option C** (front-loaded critical path + smooth tapered tail) over Option A (flat 29 h pace) and Option B (heavy burst front-load).

## Headline figures
- Antigravity window: `29.00 h` (`86%` left, `2.97%/h` linear `[E]`); Option C allocates `99.75 Pro + 93.25 cheap = 146.38 weighted seat-h` (`[G]` checkpoints: `20Z 31.1%`, `00Z 44.9%`, `06Z 63.4%`, `12Z 79.9%`, `18Z 94.9%`, `20:45Z 100.0%`).
- Opus throughput at `2.6 pts/h` (lead `0.25-0.40 pts/h`, Opus `0.16 pts/seat-h`): `13.75-14.69 Opus seat-h/h` `[E]` (`18.3-19.6` delta, `9.2-9.8` typical, `5.5-5.9` heavy control verdicts/h `[G]`). Saturday ceiling is GitHub (`1.60-2.40 PR/h`, `20` open, `<=45` files / `<=3,500` lines).
- Post-reset Account A (`Mon 00Z -> Wed 00Z`): `13 pts / 48 h = 0.27 pts/h` `[E]`; continuous lead exhausts budget, so lead must run in batched wake windows (`~12 h` active -> `8.2-10.0 pts` = `51-62` Opus seat-h).
- `R13-NZONE-ACTUATION` builds ahead on `refs/heads/handoff-wip/r13-hold-ledger-joined2` (`2f84075bd919`) + `ROOM-LAW` typed (`d54587cec616`) + G42 + G38 + G32, commit-per-part, holding back only the `R13-THERMOSTAT` coupling seam.

## Verification receipts
- `logs/calc_plan.log`: `rc=0` (window, Claude checkpoints, Opus throughput, Option C totals, GitHub ceiling).
- `logs/open_groups_audit.log`: `rc=0` (`93` open rows; `925` D3 open = `61` survived / `1,452` checks + `864` not run; `6,078` settled).
- `logs/verify_plan.log`: `rc=0` (`30` rows, `29.00 h`, `final_calc=100.00%`, `max_err=0.065%`, Options A/B/C balanced, hygiene pass).
- `logs/hygiene_check.log`: `rc=0` (zero machine paths, attribution lines, or session links; `RESULT.md <= 20` lines).

## Not run / unmeasured
- Live Antigravity `%` used (external screen read requested at `20:00Z` and `00:00Z`).
- Exact product file/line diff stats of the nine join branches against `2f84075bd919` (measure at join time before opening batches).
- Empirical Opus review duration distribution.
