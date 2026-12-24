VERDICT: INCOMPLETE

head=0339d2253b5a914cba7cd4d3d9b01b2c43db0a04
target=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=dc1c212439
tree=d552e66eff973c59955219ce7e8e82c2fa540eb0

## Planned commands
- dst_checks NOT RUN
- layout NOT RUN
- entities NOT RUN
- derive_closures NOT RUN

## Steps
### dst_checks
    |   FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    |   ok   a boundary instant is its own anchor
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    |
    |   FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
    |   ok   a mode unreadable for a TRUE 3 h 20 min is expired, not held good
    |   ok   NULL CONTROL: the plain night expires the same-age mode identically
    |   ok   a defrost running the fold's true 2 h books 7200 s of duty
    |
    |   FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    |
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    | 
    |
    |   FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
    |   ok   no production seam does wall-clock arithmetic across either transition
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    |
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    | -- the manual override lasts its stated length in true time (#1756, D9)
    |   ok   a default override applied the evening before either transition lasts 20 true hours
    |
    |   FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    |   ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    |   ok   sysid slab series: the interval lengths across the fold are the true quarters
    |   ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    |
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
    |
  last 40 lines:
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
