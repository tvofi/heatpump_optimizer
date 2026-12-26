Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model opus. Read CLAUDE.md, dev/governance/roles/fixer.md and dev/governance/rules/ first. Call the owner tvofi. CRITICAL PATH. Post your comms INIT line first; publish DONE with each head40 and end the session, no more signs of life. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first.

You write checks for open mutation sites of batch D in tvofi/heatpump_optimizer. Test files only, no production line, no ledger row (another seat pins).

BASE: b18bb039e9b0d5be6a057049f3fc3f31f552df30 on `handoff-wip/r12-batch-d-checks`. It must contain the sections "Batch C: ..." and "Batch D: ..." at the top of tests/features_cycle.py; if it does not, stop and say so.
SITES: the list at the end, 80 lines, all in coordinator.py, early_cutoff.py and pump_arbiter.py. The line numbers are from 86a1a305; go by the text. Kinds: GUARD_OFF (the `if` never holds), RETURN_DEL (the return gives None), CLAMP_DROP (a min, max or clip is left out), CMP_BOUND (< for <=, > for >=, and back), BOOLOP (`and` for `or`, and back), CONST (the number doubled).

THE PATTERN: read the sections "Batch C: ..." and "Batch D: ..." at the top of tests/features_cycle.py, and copy their shape.
1. One check per behaviour, not per site. A limit is a table: `_br_table(name, ask, (arguments, wanted), ...)` with the value AT the limit, one on each side, and a null control. One table usually covers the guard, the bound, the clamp and the return of one function.
2. The wanted value is written by hand from what the rule says (its docstring), never computed with the product's own formula. If what you work out and what the code answers differ, first find your own mistake. If it is the product, do not pin the wrong answer: leave the row out and report file, line and case.
3. Every call goes through `_br_say` (`_br_table` does so), so that a changed line gives a named FAIL and never a crash.
4. Names of checks are one plain sentence about the behaviour. New helper names start with `_bb_`. Stub only what the function reads (SimpleNamespace, `_BrSwap`, `_br_coord`, `_br_at_noon` are there).
5. The whole part stays under 1.5 s of CPU: no solve, no file, no clock but the frozen one.
6. PLACE: put your sections directly after the last "Batch D:" section, before the script's older body, each starting with `R.section("Batch D: ...")`.
7. The script's recorded closure in tests/closures.json must not grow: compare the repository modules the script loads with its list there. A module that is missing from it means the check belongs in another script whose closure has it.

PROVE each check: for each site apply the changed line (`tests/mutation_table.py` has `candidates` and `anchor_sites`, which give the exact old and new text), run the script, and see a named `FAIL` of one of YOUR checks; restore the file. Report per site: killed (check name), survived, or why no check can see it (say the reason in one line; do not force it).

RUN before you hand over: tests/features_cycle.py whole, tests/typing_ruler.py, and `python3 tests/mutation_table.py` is not needed. Python 3.14 as in CI, `PYTHONPATH=tests/hastub`.
DELIVER: one commit on top of the base, on branch `handoff-wip/r12-d-checks-b` (never on batch D's branch, never a pull request), author as the repository's pinned identity, no attribution line, no home path, no tool name in the text. Push after the first ten checks and again at the end; the report goes in the commit message body: sites killed, sites left with their reason, findings.
Another seat writes the checks for zone_learning, zone_groups, tariff, valve_store, slot_drivers, room_source and rooms; a third covers optimizer, zone_solver, dhw_charges, lockstep, thermal_model and sysid. Do not touch those.

SITES:
coordinator:889 CMP_BOUND if gap_minutes <= limit_min:
coordinator:979 BOOLOP if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.s
coordinator:979 GUARD_OFF if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.s
coordinator:1146 GUARD_OFF if params.nzone_active:
coordinator:1148 BOOLOP end = since and await _replay_fabric(coord, since, _interval_measured_he
coordinator:1150 BOOLOP return cast("FabricInterval | None", interval and interval._replace(repl
coordinator:1150 RETURN_DEL return cast("FabricInterval | None", interval and interval._replace(repl
coordinator:1151 GUARD_OFF if opening is not None and params.two_zone_enabled and not ctx._config.l
coordinator:1153 BOOLOP end = interval and await _replay_interval(coord, interval, "Lower zone c
coordinator:1155 RETURN_DEL return cast("FabricInterval | None", interval)
coordinator:1169 BOOLOP kw = split.space * split.served if kw is None and planned else kw
coordinator:1170 CMP_BOUND*2 if kw is None or opening is None or opened_at is None or not 0.0 < dt_h
coordinator:1170 GUARD_OFF if kw is None or opening is None or opened_at is None or not 0.0 < dt_h
coordinator:1172 RETURN_DEL return FabricInterval(opening, opened_at, now, dt_h, kw)
coordinator:1183 GUARD_OFF if (carried := zone_learning.house_slab_c(_ctx_of(coord)._thermal_params
coordinator:1185 BOOLOP since = _space_interval(coord, prior_at and slab_prior(prior, interval),
coordinator:1189 RETURN_DEL return _open_loop_plan_value(coord._optimization_result, "slab_temp_traj
coordinator:1261 RETURN_DEL return interval.replayed or await _replay_interval(coord, interval, labe
coordinator:1287 GUARD_OFF if (predicted := await _replay_fabric(coord, interval, heat_kw, "Lower f
coordinator:1295 GUARD_OFF if save:
coordinator:1322 GUARD_OFF if new is None:  # below the gate, or a store with no anchor, which the
coordinator:2516 CMP_BOUND heated = [plan.zone_temps.get(group.group_id) for group in params.zone_g
coordinator:2761 BOOLOP if schedule.mode == MODE_ENTITY and entity_value is None:
coordinator:2761 GUARD_OFF if schedule.mode == MODE_ENTITY and entity_value is None:
coordinator:2764 RETURN_DEL return point if until is None else schedule.settled_fee(when, until, poi
coordinator:4737 CLAMP_DROP return max(0.0, float(params.house_heat_loss_base * params.house_heat_lo
coordinator:4737 RETURN_DEL return max(0.0, float(params.house_heat_loss_base * params.house_heat_lo
coordinator:5029 RETURN_DEL return bool(learners or groups)
coordinator:5034 BOOLOP self._void_heat_loss_learners(learners, [z for z in self._splits if z !=
coordinator:5186 GUARD_OFF if read := zone_learning.watch_of(self, params).over(previous_time, now)
coordinator:5190 CMP_BOUND if not delta_t >= HOUSE_LOSS_MIN_DELTA:  # not a number: no zone group r
coordinator:5190 GUARD_OFF if not delta_t >= HOUSE_LOSS_MIN_DELTA:  # not a number: no zone group r
coordinator:5281 RETURN_DEL return zone_learning.carry(_ctx_of(self)._thermal_params, self._last_hou
coordinator:6408 RETURN_DEL return (prices + grid_fee if grid_fee.size else prices), price_known, pr
coordinator:6705 RETURN_DEL return schedule.fee_vector(step_starts, entity_value) if schedule.active
coordinator:6800 CLAMP_DROP displace_int = round(float(np.clip(displace_value, self._ecl110_displace
coordinator:6853 BOOLOP return await armed and self._in_step()
coordinator:6853 RETURN_DEL return await armed and self._in_step()
coordinator:6872 BOOLOP kind == mixing_valve.WRITE_TARGET_FLOW and not params.several_zones,
coordinator:6891 CLAMP_DROP return max(0.0, _utc_age_seconds(dt_util.now(), self._last_optimization)
coordinator:6891 RETURN_DEL return max(0.0, _utc_age_seconds(dt_util.now(), self._last_optimization)
coordinator:7354 GUARD_OFF if not result:
coordinator:7884 CMP_BOUND return any(t < floor for t, floor in self._floor_rails(dt_util.now()))
coordinator:7884 RETURN_DEL return any(t < floor for t, floor in self._floor_rails(dt_util.now()))
coordinator:8932 CMP_BOUND*2 if 0.25 * _interval_in_force(self) <= window.seconds / 60.0 <= 3.0 * _ct
coordinator:9254 CMP_BOUND if energy > 0:
coordinator:9254 GUARD_OFF if energy > 0:
coordinator:9285 GUARD_OFF if metered:
early_cutoff:192 GUARD_OFF if room != held.room:
early_cutoff:211 RETURN_DEL return (groups[0].sensor_entity if groups else None) or cfg.indoor_temp_
early_cutoff:269 BOOLOP if defrost.ok and defrost.flag:
early_cutoff:269 GUARD_OFF if defrost.ok and defrost.flag:
early_cutoff:288 CLAMP_DROP return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp
early_cutoff:288 RETURN_DEL return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp
early_cutoff:299 BOOLOP trajectory = plan.sensor_trajectory(False) if groups and plan is not Non
early_cutoff:323 GUARD_OFF if inp.opt_config.zones:  # the first group's place stays, so that one w
early_cutoff:325 CMP_BOUND return any(air < target for air, target in pump_schedule.floor_rails(inp
early_cutoff:325 RETURN_DEL return any(air < target for air, target in pump_schedule.floor_rails(inp
early_cutoff:326 GUARD_OFF if not getattr(inp.params, "two_zone_enabled", False):
early_cutoff:328 CMP_BOUND return float(inp.state.lower_floor_temperature) < limit - MARGIN_K
early_cutoff:328 RETURN_DEL return float(inp.state.lower_floor_temperature) < limit - MARGIN_K
early_cutoff:341 GUARD_OFF if (room := _reading(event, inp.hass, held.room or "")) is None:
early_cutoff:356 BOOLOP if reason is None and _other_zone_cold(inp, limit, now):
early_cutoff:356 GUARD_OFF if reason is None and _other_zone_cold(inp, limit, now):
pump_arbiter:625 RETURN_DEL return own_min if p_min is None else p_min, own_max if p_max is None els
pump_arbiter:669 RETURN_DEL return next((reading.value for reading in readings if reading.ok), None)
pump_arbiter:709 RETURN_DEL return _flow_command(coord.arbiter_inputs(), state_for(coord))
pump_arbiter:1504 CMP_BOUND if held.miss(slot) > 1:
pump_arbiter:1504 GUARD_OFF if held.miss(slot) > 1:
pump_arbiter:1702 GUARD_OFF if armed:
pump_arbiter:1704 RETURN_DEL return not armed
pump_arbiter:1747 GUARD_OFF if not await _write(coord, inp, slot, before, now, release=True):
pump_arbiter:1750 RETURN_DEL return True
pump_arbiter:1761 BOOLOP if held.night_before and not quiet_windows.silent_rows(spec):
pump_arbiter:1761 GUARD_OFF if held.night_before and not quiet_windows.silent_rows(spec):
pump_arbiter:2059 GUARD_OFF if inputs().entry_released:
pump_arbiter:2064 GUARD_OFF if not late:
pump_arbiter:2066 RETURN_DEL return owed or late
pump_arbiter:2265 RETURN_DEL return replace(desired(coord, replace(inp, disinfecting=False, action=ac
pump_arbiter:2286 GUARD_OFF if not await _return_own(coord, inp, now):

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-batch-d-checks-b`