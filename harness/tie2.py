import os,sys; os.environ['PKG']=os.environ['HOME']+'/w/v/'+sys.argv[1]; sys.argv=['x','0','1']
sys.path.insert(0,os.environ['HOME']+'/w'); from eq import *
F,Rr=em.Emitter(em.EMITTER_FLOOR),em.Emitter(em.EMITTER_RADIATORS)
for mass in (.1,.5,1.,3.):
    p=tm.ThermalParameters(two_zone_enabled=True,max_electrical_power=12.,upper_floor_thermal_mass=mass,lower_floor_thermal_mass=3.,zone_emitters=(('upper',(Rr,F)),('lower',(F,))))
    m=tm.ThermalModel(p); L=vs.direct_limits(p,1.); s=zg.with_zone_temperatures(p,tm.ThermalState(),np.array([20.,30.]),np.array([22.,23.]))
    x=[20.,30.,22.,23.]; c=zp.zone_circuits(p,1.); hot=max(x[i] for i in c.places); known=np.full((1,1),L.sure*(L.ceiling_c-hot))
    ph=lambda j,t,rows: known[j][rows]
    setattr(ph,'known',known)
    r=zp.simulate_nzone(m,s,ph,tm.WeatherSeries(outdoor_temps=np.zeros(1)),(1,1),1.,limits=L)
    print(mass,'pump',round(known[0,0],3),'refused',r.refused[0,0],'air',r.air[0,:,1])
