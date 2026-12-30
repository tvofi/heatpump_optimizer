# RESULT: ciproxy-brc-820242c6-features

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1 (1020 s, logs/000.log)

    FAIL #779: first-order identify still admits 1 of the 64 two-state cells  [2/64 completed — the identified UA stays a room-only lumped figure]
    ok   null: 6.0 kW thermal via real step() completes rows=7 at conf 0.445 matching identify() on the STEP+RELAX samples (sysid_bias.py plant)
    ok   perturbation: 0.3 x nameplate (6 kW el, COP 3, no sizer) completes
    ok   perturbation: 0.15 x nameplate-equivalent (2.7 kW thermal) aborts on undershoot
    FAIL D2-s2-01: at the settlement cap the slab-fed zone holds the target under every learned heat-loss scale, one- and two-zone  [drift K/h [-0.0001, -0.0003, -0.0006, -0.0004, -0.0009, -0.0019]]
    ok   D2-s2-01: the hold demand, the detector's space demand and the forecast's solar fraction scale with the learned heat-loss scale
    
    -- Comfort band validation is shared, not per-form
    FAIL …but a combi store with no potable water runs no cycle and gets no card  [issues ['dhw_legionella_above_setpoint']]
    
    -- Weather staleness is surfaced (M2)
    No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    FAIL combi setup: dhw_source is combi while both tanks keep the standard pump edges  [combi [['heat_pump', 'buffer_tank'], ['buffer_tank', 'mixing_valve'], ['mixing_valve', 'upper_zone'], ['buffer_tank', 'dhw_tank']]]
    ok   combi advisor: with a buffer probe the hot water probe's miss prices nothing; null controls: without the buffer probe, and off combi with it, it prices the coast
    ok   combi pre-fill: a changed type writes its preset's two numbers; a kept type keeps the user's 40 l; custom writes nothing
    ok   combi presets: the coil preset's 45 C tap minimum is a 51.2 C store floor (design §T.2)
    FAIL the emitters got what the valve outlet says they got  [recomputed 3.8064 kW into the slab against 3.7955 kW the slab's own dynamics show; a starved draw would show up here as a gap]
    ok   and one two-tank step balances to the last bit
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    ok   and its schedule is one the compared axes can see the divisor in
    FAIL a flat fee moves no energy INTO either half of the day — the null control  [day 48.33 -> 41.17 kWh, night 16.89 -> 18.81 kWh under a uniform fee]
    ok   …and the hot-water schedule it produces is untouched by one
    ok   a höglast fee moves energy out of the hours it prices up and into the ones it does not
    
    the last lines:
    |     ...<6 lines>...
    |         off_steps=off_steps,
    |         ^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 493, in _dhw_legionella_due
    |     ramp = self._dhw_plan_temps(
    |         legionella_charge(n_steps, p_dhw_run, off),
    |         float(initial_state.dhw_temperature), outdoor_temps, draw_rates, dt, humidity)
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 1485, in _dhw_plan_temps
    |     self.model.simulate_dhw_only(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         initial_temp=initial_temp,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<5 lines>...
    |         **walk_beside(self._beside_kw),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 3240, in simulate_dhw_only
    |     return self.extend_dhw_temps(
    |            ~~~~~~~~~~~~~~~~~~~~~^
    |         temps,
    |         ^^^^^^
    |     ...<6 lines>...
    |         **({} if beside_kw is None else {"beside_kw": beside_kw}),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45918, in _g2_extend_via_full_sim
    |     new = self.simulate_dhw_only(
    |         initial_temp=float(temps[0]),
    |     ...<6 lines>...
    |         beside_kw=beside_kw,
    |     )
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    | TypeError: ThermalModel.simulate_dhw_only() got an unexpected keyword argument 'exo_kw'
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1: FAIL #779: first-order identify still admits 1 of the 64 two-state cells  [2/64 completed — the identified UA stays a room-only lumped figure]
VERDICT: INCOMPLETE
