"""The steady two-zone house at a tank level, radiators above and floor heating below: the settle function of the tree in the
current folder, with (evidence 1) and without (evidence 0) the emitters' bend."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
from guard_pins import *
from heatpump_optimizer import valve_store as vs
for ev in (0.0,1.0):
    p=ThermalParameters(two_zone_enabled=True,mixing_valve_mode="manual",buffer_tank_volume=200.0,upper_floor_emitter="radiators",lower_floor_emitter="floor",emitter_evidence=ev,internal_gains=0.0)
    m=ThermalModel(p); s=ThermalState(room_temperature=20.0,upper_floor_temperature=20.0,lower_floor_temperature=20.0,slab_temperature=22.0,buffer_tank_temperature=35.0)
    w=(0.0,0.0,0.0,0.0); c=vs._valve_draw_circuits(m,s,0.0,0.0,0.0)
    f=getattr(vs,'_settled_two_zone',None) or vs._settled_groups
    for l in (25.0,30.0,35.0,45.0):
        st,q=f(m,s,w,c,l); 
        # what the plant itself does from that state, one short step: it must stand still
        st.buffer_tank_temperature=l; st.outdoor_temperature=0.0
        n=m.simulate_step(st,0.0,0.0,dt_hours=0.05)
        print(f.__name__,'evidence',ev,'level',l,'fed kW',round(q,4),'upper',round(st.upper_floor_temperature,3),'lower',round(st.lower_floor_temperature,3),'| drift K/h upper',round((n.upper_floor_temperature-st.upper_floor_temperature)/0.05,3),'slab',round((n.slab_temperature-st.slab_temperature)/0.05,3), 'bend',[getattr(x,'bend',None) for x in c] if l==25.0 else '')
