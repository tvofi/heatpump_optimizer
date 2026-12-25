# RESULT ciproxy-batch-tools-ad3b008c-entities

VERDICT: INCOMPLETE (stopped)

head=ad3b008cfe651ff0c6e954c042c78ba4b6a35940
target=refs/heads/ciproxy/batch-tools-ad3b008c-entities
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=6b63d496107140278e7d9658be6a285e8a40e32b

Planned commands:
  tests/entities.py (whole, PYTHONPATH=tests/hastub) -- STOPPED mid-run, rc NOT RUN

Stopped by orchestrator STOP (comms CMD 1) while tests/entities.py was running; the run was ended by PID. No rc was recorded; the result is NOT a pass.

Setup notes:
  git fetch --unshallow took over 120 s; the pinned checkout ran after it. boxlint: in place, nothing to do.

FAIL lines: none in the partial log

last 40 lines of the partial log:
    |   ok   P2 owners: entry_key_placement is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: peak_tie_rule is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: cyclic_range_wrap is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: cop_law_fork is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: zone_setpoint_names is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: slot_floor_rule is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: hour_clock is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: power_state_kw is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: channel_active_kw is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: defrost_standoff is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: planned_split is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: loss_residual_gate is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: sensor_trajectory is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: billed_window_pad is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: plan_window_count is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: evidence_attributes is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: ranked_peak_lists is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: window_partition is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: window_starts_walk is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: dhw_window_in_force is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: water_heat_capacity is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: naive_instant_zone is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: evidence_cap is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: stored_instant_decode is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: elapsed_seconds_owner is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: scenario_currency_mismatch is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: scenario_stat_unit_scale is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: supply_switch_reading is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: option_reparse is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: savings_percentage is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: pv_covered_price is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: plan_spend is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: adopted_currency_passed is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: meter_floor_rows is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    |   ok   P2 owners: a truth test on a stored flag or entity slot answers what EntryConfig's parse does (#4710)
    |   ok   P2 owners: every census a shapeless fact rests on is still in its script
    |   ok   and D8-s1-01's rule fails on each spelling of the channel line: the literal (chained or not, any operand), a second module constant, and a default naming either
    |   ok   P2 owners: every registry fact has a null-control plant
    |   ok   and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)
    |   ok   D17-s3-51: every consumer of the flat every-day hot-water windows, followed from each attribute load through locals, returns and same-module parameters, is a resolver or a dispositioned no-instant read; none stale, and the walk found its two sources (its own precondition)
