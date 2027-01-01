def case(seed):
    """The seed's house, options and day, as the verifier's fuzz drew them."""
    r = random.Random(seed); q = np.random.default_rng(seed)
    kw = r.choice([2.,3.,4.,5.,6.,8.]); T = r.choice([4,7,9,11,13,15])
    over = {"buffer_tank_volume": r.choice([0.,35.,200.])}
    over["dhw_daily_consumption"] = r.choice([120.,200.,350.])
    if r.random()<.5: over["dhw_windows"] = r.choice(["","00:00-23:59","06:00-08:00"])
    cfg = house(heat_pump_max_power=kw, heat_pump_min_power=kw, heat_pump_cop_partload_derate=0.5, **over)
    sur = np.clip(r.choice([1,2,4,7])*np.sin((h-7)/10*np.pi),0,None)*((h>7)&(h<17)) if r.random()<.6 else None
    conf = dict(target_temp=21.0, pv_export_price=r.choice([0.1,0.4]), clamp_planned_levels=r.random()<.3)
    s0 = ThermalState(room_temperature=r.choice([20.,21.,21.5]), slab_temperature=23., outdoor_temperature=float(T), dhw_temperature=r.choice([42.,46.,50.,54.]), dhw_hours_since_legionella=r.choice([20.,160.]), buffer_tank_temperature=30.)
    flat = r.random()<.4
    pr = np.full(96,1.0) if flat else np.asarray(prices("winter_typical",st),float)[:96]*q.uniform(.7,1.3,96)
    return cfg, conf, dict(initial_state=s0, prices=pr, outdoor_temps=np.full(96,float(T))+3*np.sin((h-9)/24*2*np.pi), start_time=st, pv_surplus=sur)
