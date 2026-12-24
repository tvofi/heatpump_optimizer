# RESULT: ciproxy-job-cycle-surface-p1-closures-r2

VERDICT: INCOMPLETE -- ended before the last step; NOT RUN lists the commands that did not run
head=e99f8edad0a8fa456d93d75e94181a2c191a00bd
target=e99f8edad0a8fa456d93d75e94181a2c191a00bd
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=42f254fa5bdc586ee8bb42f6e69b1abf9322c857
stage=after tests/class_ratchet.py

## Commands and rc (NOT RUN = never started)
- head:layout: 1
- base:layout: 0
- head:dst_checks: 1
- base:dst_checks: 1
- head:backtest: 1
- base:backtest: 1
- head:harness_headers: 1
- base:harness_headers: 1
- head:class_ratchet: 1
- base:class_ratchet: NOT RUN
- head:entities: NOT RUN
- base:entities: NOT RUN
- head:features: NOT RUN
- base:features: NOT RUN
- head:stress: NOT RUN
- base:stress: NOT RUN
- closures:derive: NOT RUN
- closures:merge: NOT RUN
- closures:diff: NOT RUN

## Failures (rc other than 0)
### head:layout rc=1
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
    |   ok   self-test: negative: the new path cited: counts (0, 0, 0, 0), want (0, 0, 0, 0); enumerated 231 of 231 listed
    |   ok   locate .claude/workflows/agreement.mjs with ['.claude/workflows/agreement.mjs', 'tools/policy/agreement.mjs']: .claude/workflows/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with ['tools/policy/agreement.mjs']: tools/policy/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with neither: .claude/workflows/agreement.mjs
    |   ok   guard self-test: null: the base tree unchanged: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a doc gains a citation of a landed path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line naming the new path too: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line through the move map: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line marked as building the old tree: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names a longer path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .claude/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .cursor/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .agents/skills copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command with an unkeyed marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command beside a locate of another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: prose naming the marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the old path as the move map's own argument: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation under a historical prefix: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: an old citation kept while the file changes: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a second copy of an old citation: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file renamed with its old citation: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a planned path: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a nested file sharing a retired top-level name: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the retired top-level name itself: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a directory the moves emptied: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added in a directory the moves emptied: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file outside every category: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file in its category: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file in two categories: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file citation inside an emptied directory, counted once: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file under a planned move: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added at a landed path: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a move landed, a citation left: {'new-reference': 0, 'unswept': 1, 'placement': 0}
    |   ok   guard self-test: a move landed and swept: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a ref namespace's name is not a citation of its emptied parent: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of the moved tree under a ref namespace is still swept: {'new-reference': 1, 'unswept': 1, 'placement': 0}
    |   ok   gitignore self-test: rule 'config/': 2 finding(s), want 2
    |   ok   gitignore self-test: rule '/config/': 0 finding(s), want 0
    | layout self-test: ok
### head:dst_checks rc=1
    | -- every FAIL line with the 3 lines after it --
    | 8:  FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    | 9-  ok   a boundary instant is its own anchor
    | 10-No weather forecast available — using current conditions. Predictive optimization will be limited.
    | 11-  ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    | --
    | 72:  FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
    | 73-  ok   a mode unreadable for a TRUE 3 h 20 min is expired, not held good
    | 74-  ok   NULL CONTROL: the plain night expires the same-age mode identically
    | 75-  ok   a defrost running the fold's true 2 h books 7200 s of duty
    | --
    | 85:  FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
    | 86:  FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    | 87-  ok   three naive immersion events inside 14 days ask for the readiness margin
    | 88-  ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    | 89-
    | --
    | 106:  FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
    | 107-  ok   no production seam does wall-clock arithmetic across either transition
    | 108:  FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 109-
    | 110--- the manual override lasts its stated length in true time (#1756, D9)
    | 111-  ok   a default override applied the evening before either transition lasts 20 true hours
    | --
    | 182:  FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    | 183-  ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    | 184-  ok   sysid slab series: the interval lengths across the fold are the true quarters
    | 185-  ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | 
    | === DST / quarter-grid (subprocess, HASTUB_TZ) ===
    | 
    | -- the stub honours HASTUB_TZ
    |   ok   dt_util carries the configured zone
    | 
    | -- solve anchor snaps to the quarter grid (coordinator path)
    |   FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    |   ok   a boundary instant is its own anchor
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    |   ok   every published plan timestamp lands on a :00/:15/:30/:45 boundary
    |   ok   step 0's price is the quarter in force at 12:07 — the 12:00 hour's
    |   ok   the wall-clock action lookup lands on step 0, no pre-horizon clamp
    |   ok   filed lead promises mature on quarter boundaries
    |   ok   an override expiring 12:05 still pins the [12:00, 12:15) step at 12:07
    |   ok   and frees every step starting at or past the expiry
    |   ok   the not-yet-expired override is kept, not dropped eagerly
    | -- last 40 lines --
    |   ok   outage recovery: over once the true end has passed, though the wall clock reads before it
    | Update gap of 3584180 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |   ok   outage DHW hold: still queueing a true 35 minutes before its end across the fold
    | Update gap of 3584165 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |   ok   outage DHW hold: released a true 30 minutes after its end
    |   ok   boost: set on the fold night lasts a true two hours
    |   ok   boost: inactive once its true end has passed, though the wall clock reads before it
    |   ok   boost: kept with a true 45 minutes still to run across the fold
    |   ok   boost: an end three true hours out is clamped to two true hours from now
    |   FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    |   ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    |   ok   sysid slab series: the interval lengths across the fold are the true quarters
    |   ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    |   ok   wood fuel: a typed slot across the fold spreads its liters over the true three hours
    |   ok   open_meteo's loader finds every package module it imports among those it loads
    |   ok   and every Home Assistant module those import is one of the loader's stubs (stdlib and numpy aside)
    | 
    | -- early cut-off: the minimum run and stop are true time across a DST change
    | Traceback (most recent call last):
    |   File "tests/dst_checks.py", line 2442, in <module>
    |     _ec_spring = _ec_cut_at(datetime(2026, 3, 29, 0, 50, tzinfo=_EC_UTC),
    |                             datetime(2026, 3, 29, 0, 55, tzinfo=_EC_UTC),
    |                             datetime(2026, 3, 29, 1, 2, tzinfo=_EC_UTC))
    |   File "tests/dst_checks.py", line 2433, in _ec_cut_at
    |     _ec.on_room_event(held, held.wiring, SimpleNamespace(
    |     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         data={"new_state": FakeState("22.5", unit="°C")}))
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "custom_components/heatpump_optimizer/early_cutoff.py", line 344, in on_room_event
    |     limit = threshold(inp, now)
    |   File "custom_components/heatpump_optimizer/early_cutoff.py", line 278, in threshold
    |     return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K
    |                ~~~~~~~~^^^^^^^^^^
    |   File "custom_components/heatpump_optimizer/early_cutoff.py", line 268, in _targets
    |     for own in zone_configs(inp.opt_config) or (inp.opt_config,)]
    |                ~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    |   File "custom_components/heatpump_optimizer/zone_solver.py", line 210, in zone_configs
    |     own = tuple(replace(config, **_zone_fields(config, zone, entry)) for zone, entry in zip(config.zones, _entries(config)))
    |                                                                                             ^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'zones'
### base:dst_checks rc=1
    | -- every FAIL line with the 3 lines after it --
    | 8:  FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    | 9-  ok   a boundary instant is its own anchor
    | 10-No weather forecast available — using current conditions. Predictive optimization will be limited.
    | 11-  ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    | --
    | 72:  FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
    | 73-  ok   a mode unreadable for a TRUE 3 h 20 min is expired, not held good
    | 74-  ok   NULL CONTROL: the plain night expires the same-age mode identically
    | 75-  ok   a defrost running the fold's true 2 h books 7200 s of duty
    | --
    | 85:  FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
    | 86:  FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    | 87-  ok   three naive immersion events inside 14 days ask for the readiness margin
    | 88-  ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    | 89-
    | --
    | 106:  FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
    | 107-  ok   no production seam does wall-clock arithmetic across either transition
    | 108:  FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 109-
    | 110--- the manual override lasts its stated length in true time (#1756, D9)
    | 111-  ok   a default override applied the evening before either transition lasts 20 true hours
    | --
    | 182:  FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    | 183-  ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    | 184-  ok   sysid slab series: the interval lengths across the fold are the true quarters
    | 185-  ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    | --
    | 191:  FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    | 192-  ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    | 193-  ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    | 194-  ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    | --
    | 227:8 of 162 DST / QUARTER-GRID CHECKS FAILED
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | 
    | === DST / quarter-grid (subprocess, HASTUB_TZ) ===
    | 
    | -- the stub honours HASTUB_TZ
    |   ok   dt_util carries the configured zone
    | 
    | -- solve anchor snaps to the quarter grid (coordinator path)
    |   FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    |   ok   a boundary instant is its own anchor
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    |   ok   every published plan timestamp lands on a :00/:15/:30/:45 boundary
    |   ok   step 0's price is the quarter in force at 12:07 — the 12:00 hour's
    |   ok   the wall-clock action lookup lands on step 0, no pre-horizon clamp
    |   ok   filed lead promises mature on quarter boundaries
    |   ok   an override expiring 12:05 still pins the [12:00, 12:15) step at 12:07
    |   ok   and frees every step starting at or past the expiry
    |   ok   the not-yet-expired override is kept, not dropped eagerly
    | -- last 40 lines --
    |   ok   and every Home Assistant module those import is one of the loader's stubs (stdlib and numpy aside)
    | 
    | -- early cut-off: the minimum run and stop are true time across a DST change
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |   ok   R10-CLONE-2238 P2: loss_residual_rejected keeps a residual at the bound (either sign) and refuses one just past it
    |   ok   R10-CLONE-2238 P9: window_factors and plan_window_days both walk the windows through _window_starts
    | 
    | -- a hot-water window binds from the quarter hour it opens in (#4242)
    |   ok   an off-grid window requires what its twin started on the quarter hour at or before it does, every D12 row
    |   ok   a schedule whose windows all start on the quarter hour binds as typed (the null control)
    |   ok   a learned window's label is the one typed, entered from the step it opens in, wrapping or not, and left at its end
    |   ok   the plan counts down to the step a window binds from; unbound readers keep the minutes typed
    |   ok   the in-window flag, the next-window hours and boost read the window from the step it binds from
    | 
    | -- R12-SEAM-kernel-time: drift owns instants, DST arithmetic and overflow bounds
    |   ok   dhw_approach: passed_minutes and source_stamp use true elapsed time across DST
    |   ok   pump_arbiter._leased: 90 min lease measures true elapsed minutes across DST
    |   ok   price_tiles.take: steady tile clock uses true elapsed time across spring DST
    |   ok   draw_range._segment_row: settle gate counts true elapsed minutes across spring DST
    |   ok   plan_slots: final slot end advances in UTC across the autumn fold
    |   ok   wood_fuel.simulate_wood_slots: steps across autumn fold and spring gap match UTC step grid
    |   ok   wood_fuel.wood_slots_to_kw: autumn fold hour [4, 5, 6, 7] activates steps [5, 6] only
    |   ok   wood_fuel.detected_wood_slots: true UTC step width across autumn fold and spring gap
    |   ok   wood_fuel.cheaper_windows: contiguous runs stay merged with true UTC endpoints across DST
    |   ok   wood_fuel._scan_wood_night: autumn fold compares instants, skipping past fold=0 step
    |   ok   plan_step.covering_index: UTC bisect and span across autumn fold and spring gap
    |   ok   plan_step.covering_index: a lookup in 1024 datetimes converts at most a bisection's worth
    |   ok   coordinator._current_humidity: the nearest row is nearest in UTC across the autumn fold
    |   ok   debugger: replay_window, fit_download, and trace gap math use true UTC instants across DST
    |   ok   coordinator._fabricated_forecast: hourly rows walk in UTC across spring DST
    |   ok   drift.stored_instant and comparable_ts bound overflow edge instants and preserve naive_zone
    |   ok   external instant and number parsers reject unrepresentable edge values without OverflowError
    |   ok   remaining P7 elapsed/shift sites measure true time across spring DST
    |   ok   null control: plain non-DST dhw_approach and in-range stored_instant agree
    |   ok   a state's age is 60 real minutes over both 2026 clock changes (D1-s2-79); null: over a January hour, and a naive stamp has no age
    | 
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
### head:backtest rc=1
    | -- every FAIL line with the 3 lines after it --
    | 38:  FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    | 39-  ok   and an extreme spread is worth more than a typical one
    | 40-  ok   knowing about an evening burn is worth real money
    | 41-  ok   and the informed plan still holds comfort
    | --
    | 43:1 of 25 BACKTEST CHECKS FAILED
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | shoulder season        greedy cheapest      5.03   12.58   20.88   0.00       1
    |   ok   shoulder season: the optimizer beats an always-on thermostat
    |   ok   shoulder season: the optimizer beats a hand-written night schedule
    |   ok   shoulder season: the optimizer respects the comfort floor
    |   ok   shoulder season: the optimizer beats price-only greed outright
    |   ok   shoulder season: reported savings match the replay
    |   ok   shoulder season: the plan does not chatter
    |   ok   storage winter_typical: both arms hold comfort
    |   ok   storage winter_extreme: both arms hold comfort
    |   ok   storage flat: both arms hold comfort
    |   FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    |   ok   and an extreme spread is worth more than a typical one
    |   ok   knowing about an evening burn is worth real money
    |   ok   and the informed plan still holds comfort
    | 
    | 1 of 25 BACKTEST CHECKS FAILED
    | -- last 40 lines --
    | scenario               strategy             cost     kWh  min °C   viol  starts
    | winter, single zone    optimizer           23.28   36.00   17.06   0.00       2
    | winter, single zone    always-on          110.04   74.69   19.74   0.00       1
    | winter, single zone    night tariff        57.23   74.69   19.81   0.00       2
    | winter, single zone    greedy cheapest     65.37   74.69   20.52   0.00       4
    |   ok   winter, single zone: the optimizer beats an always-on thermostat
    |   ok   winter, single zone: the optimizer beats a hand-written night schedule
    |   ok   winter, single zone: the optimizer respects the comfort floor
    |   ok   winter, single zone: the optimizer beats price-only greed outright
    |   ok   winter, single zone: reported savings match the replay
    |   ok   winter, single zone: the plan does not chatter
    | winter, two zone       optimizer           59.35   68.83   16.71   0.00       4
    | winter, two zone       always-on          132.68   89.41   19.24   0.00       1
    | winter, two zone       night tariff        68.51   89.41   16.66   0.22       2
    | winter, two zone       greedy cheapest     83.11   89.41   18.25   0.00       3
    |   ok   winter, two zone: the optimizer beats an always-on thermostat
    |   ok   winter, two zone: the optimizer beats a hand-written night schedule
    |   ok   winter, two zone: the optimizer respects the comfort floor
    |   ok   winter, two zone: the optimizer beats price-only greed outright
    |   ok   winter, two zone: reported savings match the replay
    |   ok   winter, two zone: the plan does not chatter
    | shoulder season        optimizer            4.76    8.37   20.64   0.00       2
    | shoulder season        always-on           13.57   12.58   20.68   0.00       3
    | shoulder season        night tariff         7.55   12.58   20.94   0.00       2
    | shoulder season        greedy cheapest      5.03   12.58   20.88   0.00       1
    |   ok   shoulder season: the optimizer beats an always-on thermostat
    |   ok   shoulder season: the optimizer beats a hand-written night schedule
    |   ok   shoulder season: the optimizer respects the comfort floor
    |   ok   shoulder season: the optimizer beats price-only greed outright
    |   ok   shoulder season: reported savings match the replay
    |   ok   shoulder season: the plan does not chatter
    |   ok   storage winter_typical: both arms hold comfort
    |   ok   storage winter_extreme: both arms hold comfort
    |   ok   storage flat: both arms hold comfort
    |   FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    |   ok   and an extreme spread is worth more than a typical one
    |   ok   knowing about an evening burn is worth real money
    |   ok   and the informed plan still holds comfort
    | 
    | 1 of 25 BACKTEST CHECKS FAILED
### base:backtest rc=1
    | -- every FAIL line with the 3 lines after it --
    | 38:  FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    | 39-  ok   and an extreme spread is worth more than a typical one
    | 40-  ok   knowing about an evening burn is worth real money
    | 41-  ok   and the informed plan still holds comfort
    | --
    | 43:1 of 25 BACKTEST CHECKS FAILED
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | shoulder season        greedy cheapest      5.03   12.58   20.88   0.00       1
    |   ok   shoulder season: the optimizer beats an always-on thermostat
    |   ok   shoulder season: the optimizer beats a hand-written night schedule
    |   ok   shoulder season: the optimizer respects the comfort floor
    |   ok   shoulder season: the optimizer beats price-only greed outright
    |   ok   shoulder season: reported savings match the replay
    |   ok   shoulder season: the plan does not chatter
    |   ok   storage winter_typical: both arms hold comfort
    |   ok   storage winter_extreme: both arms hold comfort
    |   ok   storage flat: both arms hold comfort
    |   FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    |   ok   and an extreme spread is worth more than a typical one
    |   ok   knowing about an evening burn is worth real money
    |   ok   and the informed plan still holds comfort
    | 
    | 1 of 25 BACKTEST CHECKS FAILED
    | -- last 40 lines --
    | scenario               strategy             cost     kWh  min °C   viol  starts
    | winter, single zone    optimizer           23.28   36.00   17.06   0.00       2
    | winter, single zone    always-on          110.04   74.69   19.74   0.00       1
    | winter, single zone    night tariff        57.23   74.69   19.81   0.00       2
    | winter, single zone    greedy cheapest     65.37   74.69   20.52   0.00       4
    |   ok   winter, single zone: the optimizer beats an always-on thermostat
    |   ok   winter, single zone: the optimizer beats a hand-written night schedule
    |   ok   winter, single zone: the optimizer respects the comfort floor
    |   ok   winter, single zone: the optimizer beats price-only greed outright
    |   ok   winter, single zone: reported savings match the replay
    |   ok   winter, single zone: the plan does not chatter
    | winter, two zone       optimizer           59.35   68.83   16.71   0.00       4
    | winter, two zone       always-on          132.68   89.41   19.24   0.00       1
    | winter, two zone       night tariff        68.51   89.41   16.66   0.22       2
    | winter, two zone       greedy cheapest     83.11   89.41   18.25   0.00       3
    |   ok   winter, two zone: the optimizer beats an always-on thermostat
    |   ok   winter, two zone: the optimizer beats a hand-written night schedule
    |   ok   winter, two zone: the optimizer respects the comfort floor
    |   ok   winter, two zone: the optimizer beats price-only greed outright
    |   ok   winter, two zone: reported savings match the replay
    |   ok   winter, two zone: the plan does not chatter
    | shoulder season        optimizer            4.76    8.37   20.64   0.00       2
    | shoulder season        always-on           13.57   12.58   20.68   0.00       3
    | shoulder season        night tariff         7.55   12.58   20.94   0.00       2
    | shoulder season        greedy cheapest      5.03   12.58   20.88   0.00       1
    |   ok   shoulder season: the optimizer beats an always-on thermostat
    |   ok   shoulder season: the optimizer beats a hand-written night schedule
    |   ok   shoulder season: the optimizer respects the comfort floor
    |   ok   shoulder season: the optimizer beats price-only greed outright
    |   ok   shoulder season: reported savings match the replay
    |   ok   shoulder season: the plan does not chatter
    |   ok   storage winter_typical: both arms hold comfort
    |   ok   storage winter_extreme: both arms hold comfort
    |   ok   storage flat: both arms hold comfort
    |   FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
    |   ok   and an extreme spread is worth more than a typical one
    |   ok   knowing about an evening burn is worth real money
    |   ok   and the informed plan still holds comfort
    | 
    | 1 of 25 BACKTEST CHECKS FAILED
### head:harness_headers rc=1
    | -- every FAIL line with the 3 lines after it --
    | 6:  FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | 7-]
    | 8-  ok   every harness declaring live-header anywhere in its file is executed
    | 9-  ok   every per-harness CPU bound names an executed harness, under the wall cap
    | --
    | 54:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    | 55:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    | 56-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_stale matches header
    | 57-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_unverifiable matches header
    | 58-  ok   dev/audit/rounds/round4/D6/claims.py RESULT config_defaults_compared matches header
    | --
    | 121:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 122-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    | 123-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    | 124-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    | --
    | 133:4 of 119 HARNESS HEADER CHECKS FAILED
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | 
    | === harness header EXPECTED vs RESULT (#817) ===
    |   ok   repo_root finds the checkout that holds the manifest
    |   ok   repo_root finds the checkout from one segment deeper
    |   ok   repo_root refuses a directory with no manifest
    |   FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | ]
    |   ok   every harness declaring live-header anywhere in its file is executed
    |   ok   every per-harness CPU bound names an executed harness, under the wall cap
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py exists
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round3/D2/dst_window_factors.py: cpu=1.1s of the 60s bound
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py exits 0
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py RESULT default_horizon_hours matches header
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py RESULT cells matches header
    | -- last 40 lines --
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=12.8s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 4 of 119 HARNESS HEADER CHECKS FAILED
### base:harness_headers rc=1
    | -- every FAIL line with the 3 lines after it --
    | 6:  FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | 7-]
    | 8-  ok   every harness declaring live-header anywhere in its file is executed
    | 9-  ok   every per-harness CPU bound names an executed harness, under the wall cap
    | --
    | 54:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    | 55:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    | 56-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_stale matches header
    | 57-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_unverifiable matches header
    | 58-  ok   dev/audit/rounds/round4/D6/claims.py RESULT config_defaults_compared matches header
    | --
    | 121:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 122-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    | 123-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    | 124-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    | --
    | 133:4 of 119 HARNESS HEADER CHECKS FAILED
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | 
    | === harness header EXPECTED vs RESULT (#817) ===
    |   ok   repo_root finds the checkout that holds the manifest
    |   ok   repo_root finds the checkout from one segment deeper
    |   ok   repo_root refuses a directory with no manifest
    |   FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | ]
    |   ok   every harness declaring live-header anywhere in its file is executed
    |   ok   every per-harness CPU bound names an executed harness, under the wall cap
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py exists
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round3/D2/dst_window_factors.py: cpu=1.4s of the 60s bound
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py exits 0
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py RESULT default_horizon_hours matches header
    |   ok   dev/audit/rounds/round3/D2/dst_window_factors.py RESULT cells matches header
    | -- last 40 lines --
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=11.7s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 4 of 119 HARNESS HEADER CHECKS FAILED
### head:class_ratchet rc=1
    | -- every FAIL line with the 3 lines after it --
    | 314:FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
    | 315-SEAM P2 F01_unbounded_reap custom_components/heatpump_optimizer/coordinator.py:1907 _shutdown_process_pool -- wait() with no timeout
    | 316-SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/coordinator.py:710 _valve_write_problem -- value written as handed in; no entity range in the writer
    | 317-SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/heat_curve.py:483 _send -- value written as handed in; no entity range in the writer
    | --
    | 593:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | 594-CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | 595-CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | 596-CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | SEAM P11 heat_curve.py::_send_recorded write@678 record@681
    | SEAM P11 legionella.py::LegionellaGuard.async_track_cycle write@379 record@386
    | SEAM P11 legionella.py::LegionellaGuard._drive_switch write@528 record@554
    | SEAM P11 mixing_valve.py::ValveTarget.command write@251 record@253
    | SEAM P11 off_restore.py::async_arm write@399 record@401
    | SEAM P11 off_restore.py::_arm_restorer write@420 record@427
    | SEAM P11 off_restore.py::async_restore write@523 record@526
    | SEAM P11 off_restore.py::async_unload write@571 record@575
    | SEAM P11 pump_arbiter.py::_listen write@2325 record@2333
    | SEAM P11 services.py::handle_run_optimization write@656 record@658
    | FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
    | SEAM P2 F01_unbounded_reap custom_components/heatpump_optimizer/coordinator.py:1907 _shutdown_process_pool -- wait() with no timeout
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/coordinator.py:710 _valve_write_problem -- value written as handed in; no entity range in the writer
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/heat_curve.py:483 _send -- value written as handed in; no entity range in the writer
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/pump_arbiter.py:1596 _write -- value written as handed in; no entity range in the writer
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/repairs.py:65 DhwSetpointRepairFlow.async_step_confirm -- value written as handed in; no entity range in the writer
    | SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/boost.py:838 _restored_length -- refusal drops the whole row/record
    | SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/coordinator.py:2983 _stored_fuse_advisor -- refusal drops the whole row/record
    | SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/debugger.py:222 _repair -- refusal drops the whole row/record
    | SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/debugger.py:409 _blocks -- refusal drops the whole row/record
    | SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/fault_log.py:183 loaded -- refusal drops the whole row/record
    | -- last 40 lines --
    | CONTROL P11 perturb --perturb outside-callee: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-after-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-before-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-elsewhere: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-inverted: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-namesake: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb second-write: flagged=1 rc=0 (want 1)
    | CONTROL P7 null --null: seams=0 rc=0 (want 0)
    | CONTROL P7 perturb --perturb lt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb lte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb helper-return: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript-span: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb attribute: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-elements: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sorted-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb max-args: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb untyped: untyped=1 rc=0 (want 1)
    | CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
    | CONTROL N-step-grid refuse --broken exit --no-card: rc=1 (want non-zero, 'exit status 3')
    | CONTROL N-untracked-task refuse --pkg custom_components/no_such_package: rc=1 (want non-zero, 'missing package directory')
    | CONTROL N-untracked-task refuse --pkg custom_components/heatpump_optimizer/translations: rc=1 (want non-zero, 'empty package directory')
    | CONTROL N-vocabulary-drift refuse --broken STAGE_KIND: rc=1 (want non-zero, 'STAGE_KIND not found')
    | CONTROL N-vocabulary-drift refuse --broken KNOWN_STAGES: rc=1 (want non-zero, 'KNOWN_STAGES not found')
    | CONTROL N-vocabulary-drift refuse --broken MECHANICAL_CLASSES: rc=1 (want non-zero, 'MECHANICAL_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken VERDICT_CLASSES: rc=1 (want non-zero, 'VERDICT_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken checkPrBody: rc=1 (want non-zero, 'checkPrBody not found')
    | CONTROL N-vocabulary-drift refuse --broken empty: rc=1 (want non-zero, 'MECHANICAL_CLASSES holds no word')
    | CONTROL P7 refuse --misread: rc=1 (want non-zero, 'misreads')
    | RESULT classes=27 controls_run=24 void=1 failed=1
### base:class_ratchet rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:entities rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:entities rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:features rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:features rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:stress rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:stress rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:derive rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:merge rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:diff rc=NOT RUN
    | (no log)

DONE
