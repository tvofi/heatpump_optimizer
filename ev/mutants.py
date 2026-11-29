# (id, file, old, new) -- exact single-occurrence replacements
C="custom_components/heatpump_optimizer/coordinator.py"
P="custom_components/heatpump_optimizer/pump_arbiter.py"
I="custom_components/heatpump_optimizer/inputs.py"
L="custom_components/heatpump_optimizer/legionella.py"
M=[
("M01-freq-ratelimit-return",C,"return target != self._freq_watchdog.commanded  #","return False  #"),
("M02-freq-delivers_to",C,"or not delivers_to(self.hass.states.get(entity_id)):  # a skipped write","or False:  # a skipped write"),
("M03-valve-delivers_to",C,"if not delivers_to(self.hass.states.get(entity_id)) or not await valve.command(","if not await valve.command("),
("M04-freq-on_entity_grid",C,"target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))","target = float(np.clip(target, hz_min, hz_max))"),
("M05-ecl-boundary-dedupe",C,"if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):","if False:"),
("M06-finally-follow-missed",C,"if not self._entry_released:  # a cycle that raised","if False:  # a cycle that raised"),
("M07-tick-step_pending",P,"if held.step_cut != step or held.step_pending:","if held.step_cut != step:"),
("M08-recut-deleted",P,"    if run is not None and held.step_cut != step:\n        wiring.recut()","    if run is not None and held.step_cut != step:\n        pass"),
("M09-covering-bound",P,"return None if i is None or i >= len(inp.plan.power_schedule or ()) else i","return i"),
("M10-transition-always-publish",P,"if held.wiring is None or held.step_cut == plan_step_start(now) \\","if True or held.wiring is None or held.step_cut == plan_step_start(now) \\"),
("M11-nudge-zero",C,"nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0","nudge = 0.0"),
("M12-tail-follower-deleted",C,"        await _best_effort_cycle_step(self._legionella.follower.async_follow, \"Disinfection follower skipped: %s\")\n","        pass\n"),
("M13-grid-high-clamp",I,"        out = min(out, _on_step(high, step, \"down\"))","        pass"),
("M14-delivers_to-unavail",I,"return state is not None and str(getattr(state, \"state\", \"\")) != \"unavailable\"","return state is not None"),
("M15-tick-lock-check",P,"    if held.tail_lock.locked():\n        return  #","    if False:\n        return  #"),
("M16-kept-window",P,"return rec is not None and (rec.running or rec.stopped is not None and (","return rec is not None and (rec.running or False and ("),
("M17-dhw-gate-min",P,"return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)","return DHW_GATE_C"),
("M18-boost-live",P,"boosted=_boost_live(coord, inp, now)","boosted=False"),
("M19-lead-mode-drop",P,"        if observed is not None and recorded is not None and _differs(\"mode\", observed, recorded[0]):\n            del held.written[\"mode\"]","        if False:\n            del held.written[\"mode\"]"),
("M20-tail-under-lock",C,"        async with pump_arbiter.state_for(self).tail_lock:\n            await self._async_step_tail()","        if True:\n            await self._async_step_tail()"),
("M21-step_writes-released",P,"run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None","run = wiring.tail if step_gate(inp, now) else None"),
("M22-follow_missed-check",L,"            if not self.followed:\n","            if True:\n"),
]
