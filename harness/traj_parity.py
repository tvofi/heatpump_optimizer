"""traj_parity.py <checkout>: whole 96-step trajectories, scalar walk against the batch, hybrid source on; max difference of tank and room, K."""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/custom_components",R+"/tests/hastub"]
import numpy as np
from heatpump_optimizer import mixing_valve as mv,thermal_model as tm,valve_store as vs
n=96; rng=np.random.default_rng(3); B=24
for two in (False,True):
  for vol in (100.,300.,500.,1000.):
    for cap in (np.inf,4.):
      p=tm.ThermalParameters(); p.mixing_valve_mode,p.mixing_valve_target,p.buffer_tank_volume,p.emitter_design_delta_t,p.two_zone_enabled=mv.MODE_MANUAL,21.,vol,15.,two
      m=tm.ThermalModel(p); s=tm.ThermalState(room_temperature=20.,slab_temperature=22.,upper_floor_temperature=20.,lower_floor_temperature=20.,buffer_tank_temperature=40.,outdoor_temperature=-5.)
      W=tm.WeatherSeries(outdoor_temps=np.full(n,-5.),wind_speeds=np.zeros(n),precipitation=np.zeros(n),solar_radiation=np.zeros(n),second_source=vs.SecondSource(capacity_kw=np.full(n,cap),design_spread_k=5.))
      P=rng.uniform(0,4,(B,n))*(rng.random((B,n))<.5)
      b=m.simulate_trajectory_batch(s,P,W,dt_hours=.25); d=0.; c=0
      A={k:k for k in ()}
      def g(t):
        G=(lambda k:t.get(k)) if isinstance(t,dict) else (lambda k:getattr(t,k,None))
        return {k:np.asarray(G(k),float) for k in ("buffer","room","upper","lower","slab") if G(k) is not None}
      for i in range(B):
        t=m.simulate_trajectory(s,P[i],W,dt_hours=.25)
        e=max(float(np.nanmax(np.abs(x-(y[i] if y.shape[0]==B else y[:,i])))) for x,y in [(g(t)[k],g(b)[k]) for k in g(t) if k in g(b)]); d=max(d,e); c+=e>0
      print(f"two_zone={two} {vol:.0f} L cap {cap}: {c} of {B} trajectories differ, max {d:.1e} K",flush=True)
