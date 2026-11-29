#!/bin/bash
S=/tmp/claude-0/-home-user-heatpump-optimizer/165aca88-ae4f-5654-b1b1-db030647a477/scratchpad
m(){ python3 $S/mut.py "$@"; }
m M01-tick-lock-skip pump_arbiter.py $'    if held.tail_lock.locked():\n        return  # the cycle' $'    if False:\n        return  # the cycle'
m M02-step-gate-off pump_arbiter.py 'run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None' 'run = wiring.tail'
m M03-no-recut pump_arbiter.py $'    if run is not None and held.step_cut != step:\n        wiring.recut()' $'    if False:\n        wiring.recut()'
m M04-pending-never pump_arbiter.py 'bool(run is not None and await run(**tail))' 'bool(run is not None and await run(**tail)) and False'
m M05-covering-bound pump_arbiter.py 'return None if i is None or i >= len(inp.plan.power_schedule or ()) else i' 'return i'
m M06-transition-same-step pump_arbiter.py $'        if held.wiring is None or held.step_cut == plan_step_start(now) \\\n                or not' $'        if held.wiring is None \\\n                or not'
m M07-tick-no-step-half pump_arbiter.py 'if held.step_cut != step or held.step_pending:' 'if False:'
m M08-tick-no-pending pump_arbiter.py 'if held.step_cut != step or held.step_pending:' 'if held.step_cut != step:'
m M09-freq-ratelimit-false coordinator.py 'return target != self._freq_watchdog.commanded  # True' 'return False  # True'
m M10-finally-follow coordinator.py 'await _best_effort_cycle_step(functools.partial(self._legionella.follower.async_follow_missed' 'pass  # await _best_effort_cycle_step(functools.partial(self._legionella.follower.async_follow_missed'
m M11-boundary-dedup-off coordinator.py 'if boundary and float(displace_int) == self._ecl110_current_displace' 'if False and float(displace_int) == self._ecl110_current_displace'
m M12-publish-letgo coordinator.py 'or self._mode == MODE_OFF or _plan_let_go(self):
            return
        nudge' 'or self._mode == MODE_OFF:
            return
        nudge'
m M13-nudge-zero coordinator.py 'nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0' 'nudge = 0.0'
m M14-valve-delivers coordinator.py 'if not delivers_to(self.hass.states.get(entity_id)) or not await valve.command(' 'if not await valve.command('
m M15-freq-delivers coordinator.py $' \\\n                or not delivers_to(self.hass.states.get(entity_id)):  # a skipped' ':  # a skipped'
m M16-freq-grid coordinator.py 'target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))' 'target = float(np.clip(target, hz_min, hz_max))'
m M17-delivers-unavail inputs.py 'return state is not None and str(getattr(state, "state", "")) != "unavailable"' 'return state is not None'
m M18-delivers-none inputs.py 'return state is not None and str(getattr(state, "state", "")) != "unavailable"' 'return str(getattr(state, "state", "")) != "unavailable"'
m M19-grid-high inputs.py $'    if high is not None:\n        out = min(out, _on_step(high, step, "down"))' $'    if False:\n        out = min(out, _on_step(high, step, "down"))'
m M20-grid-low inputs.py $'    if low is not None:\n        out = max(out, _on_step(low, step, "up"))' $'    if False:\n        out = max(out, _on_step(low, step, "up"))'
m M21-grid-step inputs.py 'out = _on_step(float(value), step, "nearest")' 'out = float(value)'
m M22-follow-missed-check legionella.py $'            if not self.followed:\n                await' $'            if True:\n                await'
m M23-observe-reset legionella.py $'        self.tank_c = tank_c\n        self.followed = False' $'        self.tank_c = tank_c'
m M24-circ-delivers circulation.py ' or not delivers_to(hass.states.get(entity_id)):' ':'
m M25-finally-released coordinator.py 'if not self._entry_released:  # a cycle that raised' 'if True:  # a cycle that raised'
m M26-cycle-on-plain coordinator.py 'return pump_arbiter.cycle_supply(self.arbiter_inputs(), boost.held_for(self), bool((self._current_action or {}).get("heat_pump_on", False)))' 'return bool((self._current_action or {}).get("heat_pump_on", False))'
m M27-stamp-step coordinator.py '        pump_arbiter.stamp_step(pump_arbiter.state_for(self), now)
' ''
