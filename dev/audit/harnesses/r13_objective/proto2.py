"""Second set of arms: surv (one stored-heat price), ref (the start's side walked, not priced), refd (reference under one pump limit)."""
from pathlib import Path
p = Path("custom_components/heatpump_optimizer/optimizer.py")
s = p.read_text()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

sub('''        source_price = end_price(h.second_source, h.source_cost)
        house_end = self._deferred_energy_cost(
''', '''        source_price = end_price(h.second_source, h.source_cost)
        kept = {}
        if "surv" in _ARM:
            kept = {"_kept": self._buffer_survival(h.outdoor_temps, h.solar_gains, caps.get("buffer"), h.room_heat_kw)}
            caps = {**caps, **kept}
            dhw_caps = None if dhw_caps is None else {**dhw_caps, **kept}
        house_end = self._deferred_energy_cost(
''')
sub('''        held_over = self._deferred_energy_cost(
''', '''        if "ref" in _ARM:
            p = self.model.params
            started = h.initial_state if h.initial_state.wood_tank_temperature is None else replace(
                h.initial_state, wood_tank_temperature=_NO_WOOD_TANK_C)
            held_kw, _ = self._compute_baseline_power(weather, h.initial_state, h.dt, reference_targets)
            own_kw, own_end = self._compute_baseline_power(weather, h.initial_state, h.dt, reference_targets, start=started)
            fewer = float(np.sum(held_kw) - np.sum(own_kw)) * h.dt * _refill_price(h.money_prices)
            return end + fewer - self._deferred_energy_cost(
                baseline_end, own_end, h.money_prices, h.outdoor_temps, caps=caps, humidity=h.humidity, source_price=source_price)
        held_over = self._deferred_energy_cost(
''')
sub('''            caps=None, humidity=h.humidity, source_price=source_price)
        return end - self._start_gap_cost(''', '''            caps=kept or None, humidity=h.humidity, source_price=source_price)
        return end - self._start_gap_cost(''')
sub('''for c in (caps, None))
''', '''for c in (caps, {"_kept": caps["_kept"]} if "_kept" in caps else None))
''')
sub('''            stored += p.buffer_tank_thermal_mass * _capped_value(state.buffer_tank_temperature, caps, "buffer")
''', '''            stored += p.buffer_tank_thermal_mass * caps.get("_kept", 1.0) * _capped_value(state.buffer_tank_temperature, caps, "buffer")
''')
sub('''            tanks.append(("buffer", p.buffer_tank_thermal_mass,
''', '''            tanks.append(("buffer", p.buffer_tank_thermal_mass * caps.get("_kept", 1.0),
''')
sub('''        for i in range(n_steps):
            target = targets[i]
            required_thermal = max(0.0, _thermostat_demand(
''', '''        room_kw = p.max_electrical_power
        if "refd" in _ARM and p.dhw_enabled:
            sp = p.dhw_tank_setpoint
            c = max(self.model.marginal_cop(float(np.mean(outdoor_temps)), "dhw", sp, mean_humidity(humidity)), 1e-3)
            lost = p.dhw_store.ua_kw_per_c * max(sp - p.dhw_store.ambient_c, 0.0)
            room_kw = max(0.0, room_kw - dhw_power_kw(p, sp, (p.dhw_draw_power + lost) / c, c))
        for i in range(n_steps):
            target = targets[i]
            required_thermal = max(0.0, _thermostat_demand(
''')
sub('''            power = min(power_for_heat_kw(p, cop, required_thermal), p.max_electrical_power)
            baseline_power[i] = power
''', '''            power = min(power_for_heat_kw(p, cop, required_thermal), room_kw)
            baseline_power[i] = power
''')
p.write_text(s)
