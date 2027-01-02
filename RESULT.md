Fix review: request-changes 3bcb846946e032bc865ab5e4a869f553d39e9653
Seat: 6296b4a2b023
Two points block. My scripts and rows are in `runs/` (reviewer-built, real coordinator stepped by the minute with a fixed room and tank; no house model).
1. BLOCKS, code: the pump is held for its own draw. `ceilings.fuse_room` takes the whole house meter less the pump's meter. That pump meter is optional; without it the running pump counts as other load. On/off 3 kW, other loads 7.5 of 11.04 kW: Comfort runs 30 min, stops 30 min (`idle_fuse`), for all 5 h I ran; a boost does the same. Main runs Comfort all through, and with a pump meter so does the head. The plan does this on main already; Comfort and boosts are new. Taking off the commanded draw, at least the lowest level, where no pump meter reads kept Comfort on. Needs a test at both meters. (`sim.py comfort`, `flap`) Carry: R13-CAPS-AND-FLOORS
2. BLOCKS, text: docs-false docs/configuration.md. A disinfection under way keeps the pump on under a limit of 0 (switch on at 30 and 60 min; cycle started by hand in my script) while the notice says the limit stops the pump, 0 h over it. The docs row, the help text in six languages and README name boosts, Comfort and the floors as what passes a limit, not this or the frost hold. Name both, or hold the cycle. (`sim.py hygiene`) Carry: R13-CAPS-AND-FLOORS
Held
- Limit: unavailable, text, nan, empty, inf, unit lost or entity removed frees the plan in the same minute; -1 counts as 0; silent for 6 h ends at the next plan. Solves failing after the lift: switch given back once the plan is stale, 60 min after the lift in my run. Frost hold stands over a full fuse; missing prices do not freeze the fuse's reading.
- Fields unset: 19 houses, four cycles: service calls equal in all; plans and actions equal but for the fuse over Boost mode and the shower control, both intended. I did not rerun the 96 houses.
- Mold floor: read in the code, and the section's checks pass: dead humidity or thermometer gives no floor, steady air the old one, cap at the configured target also when away. No closed loop of my own for damp houses, nights or zone groups.
- The section alone: 55 of 55. Three mutants (source guard, `now_kw`, `step_supply`) each redden it. Structure passes. `n_staleness`: six hours is the documented contract for the limit and equals the humidity's row; accepted. Loop calls 12897 of 12932 confirmed.
- Not run: whole features_plan (cut at 220 s), entities, env_drift, the card in a browser.
Join with 2f84075bd919 (trial merge)
- `cycle_lane` FAILS: winter/1z/space 12943 of 12932 loop calls; the other four rows have 3 to 14 left. One read per cycle must go. Carry: R13-SEAM-HOLD-LEDGER
- Text conflict only in docs/architecture.md (module list). Structure and typing pass on the join; closures, budgets and D6 claims are merged by driver and owe a re-record. Limit endings and disinfection behave as at the head. Carry: R13-SEAM-HOLD-LEDGER
Notes
- An experiment running while the plan stands idle answers a new limit only at the next cycle (25 min at 3 kW over 0.5 kW). Carry: R13-SEAM-POWER-LOOP
- A limit raised but still under the pump's maximum (0 to 4 of 5 kW) holds the old plan to its next turn, up to one interval; the docs say so. Carry: dismissed: approved in the design
- An own hot-water block that gives way is seen by the limit one plan later (30 min, tank 30 °C). Carry: dismissed: one interval, then heated
- `dhw_schedule.windows_in_force` still names the removed `dhw_planner._dhw_windows_at`. Carry: R13-CAPS-AND-FLOORS
Docs: limit, fuse over boosts, slow mean, notices | power limit, fuse, disinfection, frost hold | the sentences of point 2
