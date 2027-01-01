"""Prototype 2: a valved sub-step as one matrix on [nodes, tank, wood, 1, pump kW, circuits' kW, wood draw]. Bounds are asked once over the span; the step
where one binds is walked again with them, by the same lines (``asked``). Rows a bound does not touch keep their floats either way."""
import math, os
from collections import defaultdict
import numpy as np
from heatpump_optimizer import zone_physics as zp, valve_store as vs, thermal_model as tm, cop_law, mixing_valve
from heatpump_optimizer.emitters import bent
from heatpump_optimizer.zone_groups import sum_circuits
K0=273.15; STAT=defaultdict(int); INF=math.inf
add,mx,mn,sub,div,mul,ein=np.add,np.maximum,np.minimum,np.subtract,np.divide,np.multiply,np.einsum
A0=np.array
ONE,ZERO,KEL=A0(1.0),A0(0.0),A0(K0)

def pump_law(model, power, level, weather):
    orig=ORIG_HEAT(model,power,level,weather); p=model.params
    if p.mixing_valve_mode not in mixing_valve.THROTTLING_MODES: return orig
    carnot=p.cop_flow_carnot and p.cop_map is None
    fixed=not p.cop_flow_carnot and p.cop_map is None   # no lift on the tank: the COP of the step is one number
    by=power.T.copy(order="C"); n=len(by); runs=by.any(axis=1).tolist()
    derated=bool(p.cop_partload_derate)
    out=tm._step_floats(n,weather.outdoor_temps); hum=tm._step_floats(n,weather.humidity,None)
    ref=p.cop_flow_reference_temp; rating=p.cop_reference_temp; low=rating-(1.0-0.3)/0.025
    off=A0(p.charge_offset_space_k) if p.charge_offset_space_k>=vs.CHARGE_OFFSET_MIN_K else None
    cap=None if p.pump_max_outlet_c is None else A0(p.pump_max_outlet_c); REF=A0(ref)
    top=p.buffer_max_temp+(0.0 if off is None else float(off))
    def at(i, rows, b):
        kw=by[i][rows]
        if not runs[i]: return lambda T,o: np.copyto(o,kw)
        if derated or not (carnot or fixed): return lambda T,o: np.copyto(o,orig(i,T,rows))
        if fixed:
            heat=tm.delivered_heat_kw(p,float(model._batch_cop(out[i],hum[i],A0(ref),True)),kw)
            return lambda T,o: np.copyto(o,heat)
        factor=max(0.3,1.0+0.025*(out[i]-rating)); cop=p.cop_nominal*min(factor,1.5)*p.cop_scale
        if p.defrost_derate is not None: cop=cop*model._derate_factor(out[i],hum[i])
        t=(low if out[i]<low else rating if out[i]>rating else out[i])+K0
        cref=(ref+K0)/max(ref+K0-t,1.0)
        hot=(top+K0)/max(top+K0-t,1.0)/cref
        floors=ref+K0-t<1.0 or hot<cop_law.CARNOT_RATIO_FLOOR*1.0001 or hot*cop<1.0001
        if floors: return lambda T,o: np.copyto(o,orig(i,T,rows))
        t,cref,cop=A0(t),A0(cref),A0(cop)
        def heat(T,o):
            if off is not None:
                add(T,off,o)
                if cap is not None: mn(o,cap,out=o)
                mx(o,REF,out=o)
            else: mx(T,REF,out=o)
            add(o,KEL,o); sub(o,t,b); div(o,b,o); div(o,cref,o); mul(o,cop,o); mul(o,kw,o)
        return heat
    orig.at=at; orig.top=p.buffer_max_temp
    return orig

def matrices(plan):
    """[nodes, tank, wood | nodes, tank, wood, 1, pump, circuits, wood draw] of each step."""
    key=id(plan.laws); hit=MATS.get(key)
    if hit is not None and hit[0] is plan.laws and hit[1]==(plan.two_tank,plan.dt,id(plan.p)): return hit[2]
    p,c=plan.p,plan.circuits; N,C=plan.n_nodes,len(plan.places); dt=plan.dt; cb=c.c_buf; cw=c.c_wood
    res=[]
    kb=p.buffer_tank_heat_loss_coefficient
    for i,(law,rise) in enumerate(zip(plan.laws,plan.rise)):
        M=np.zeros((N+2,N+5+C),order="F"); W,K1,PU,Q,D=N+1,N+2,N+3,N+4,N+4+C
        M[:N,:N]=law[:,:N]; M[:N,Q:D]=law[:,N:]; M[:N,K1]=rise[:,0]
        ext=plan.sky.ext[i]
        M[N,N]=1-kb*dt/cb; M[N,PU]=dt/cb; M[N,Q:D]=-dt/cb; M[N,K1]=(kb*p.buffer_room_temp+(0.0 if plan.two_tank else ext))*dt/cb
        M[W,W]=1.0
        if plan.two_tank:
            kw=p.wood_tank_heat_loss_coefficient
            M[N,D]=dt/cb; M[W,W]=1-kw*dt/cw; M[W,D]=-dt/cw; M[W,K1]=(ext+kw*p.tank_room_temp)*dt/cw
        res.append(M)
    MATS[key]=(plan.laws,(plan.two_tank,plan.dt,id(plan.p)),res)
    if len(MATS)>8: MATS.pop(next(iter(MATS)))
    return res
MATS={}

def run_span(span, state, plan):
    at=getattr(plan.pump_heat,"at",None); p,c=plan.p,plan.circuits
    if not plan.throttled or at is None or plan.lift is not None or plan.store_below_kw is not None or p.valve_curve_shift_k!=0.0 or 0 in plan.track_flows or (plan.two_tank and vs.tanks_coupled(p)):
        STAT["old"]+=1; return ORIG_SPAN(span,state,plan)
    Ms=matrices(plan); two=plan.two_tank
    now=state[0][:,span.came]; T0=state[1][span.came]; wood=None if state[2] is None else state[2][span.came]
    L,S,B=span.last-span.first,plan.n_sub,len(T0); N,C=plan.n_nodes,len(plan.places); dt=plan.dt
    W,K1,PU,Q,D=N+1,N+2,N+3,N+4,N+4+C
    Z=np.empty((L*S+1,D+1,B)); Z[:,K1]=1.0; Z[:,D]=0.0
    Z[0,:N]=now; Z[0,N]=T0; Z[0,W]=0.0 if wood is None else wood
    pl=plan.places; lo,hi=int(pl[0]),int(pl[-1])+1
    sl=slice(lo,hi) if np.array_equal(pl,np.arange(lo,hi)) else None
    ua=np.repeat(c.ua,B,axis=1); cb=c.c_buf; buf=np.empty(B); sup=np.empty(B)
    byp=c.bypasses_valve
    def walk(begin,end,asked):
        """Steps begin..end of the span; True where it may stand."""
        zs=list(Z[begin*S:end*S+1]); m=0
        for l in range(begin,end):
            i=span.first+l; heat=at(i,span.rows,buf); M=Ms[i]; fs=plan.curve[i]
            FS=np.where(byp,INF,fs) if c.any_bypass else A0(fs)
            ext=plan.sky.ext[i]
            z=zs[m]
            if two: share=1.0 if z[W].min()>=fs else None
            for _ in range(S):
                z=zs[m]; T=z[N]; pk=z[PU]; q=z[Q:D]
                heat(T,pk)
                if two:
                    mx(z[W],T,out=sup); inlet=mn(sup,FS)
                    if c.any_bypass: inlet=np.where(byp,T,inlet)
                    sub(inlet, z[sl] if sl else z[pl], q)
                else: sub(mn(T,FS), z[sl] if sl else z[pl], q)
                mx(q,ZERO,out=q)
                if c.has_bend: 
                    ex=q.copy(); mul(ua,q,q)
                    for k,bd in enumerate(c.bend): q[k]=bent(q[k],ex[k],bd)
                else: mul(ua,q,q)
                if asked:
                    drawn=sum_circuits(q); fl=mn.reduce(z[pl]); loss=vs.buffer_loss_kw(p,T)
                    backed,wd,_=vs._stores_backing(p,(T,z[W] if two else None,fl),fs,drawn,pk+(0.0 if two else ext),loss,ext,dt,(cb,c.c_wood))
                    q*=backed
                    if two: z[D]=wd
                elif two:
                    drawn=sum_circuits(q)
                    if share is not None: z[D]=drawn
                    else:
                        fl=mn.reduce(z[pl]); w=vs.wood_share(z[W],T,fs,fl)
                        mul(w,drawn,z[D])
                        # the draw's two parts, as the backing adds them
                        part=drawn-z[D]; part+=z[D]
                        q*=np.divide(part,drawn,out=np.ones(B),where=part<drawn)
                y=zs[m+1]; ein("kj,jb->kb",M,z,out=y[:K1])
                if asked:
                    rate=(pk+ (z[D] if two else ext) - sum_circuits(q)-loss)/cb
                    kept,ref=vs.tank_charge_rate(p,rate,pk,T,cb,dt)
                    y[N]=np.where(ref>0,T+kept*dt,y[N])
                    if two: mn(y[W],mx(z[W],zp.WOOD_TANK_MAX_TEMP),out=y[W])
                m+=1
        if asked: return None
        # the bounds, once over every sub-step walked
        z=Z[begin*S:end*S]; T=z[:,N]; qs=z[:,Q:D]; dr=sum_circuits(np.swapaxes(qs,0,1)); pk=z[:,PU]
        fl=(z[:,sl] if sl else z[:,pl]).min(axis=1); ext=np.repeat([plan.sky.ext[span.first+l] for l in range(begin,end)],S)[:,None]
        loss=vs.buffer_loss_kw(p,T)
        if two:
            tw=z[:,W]; wd=z[:,D]; wl=p.wood_tank_heat_loss_coefficient*(tw-p.tank_room_temp)
            bad=wd>mx(ext-wl+c.c_wood*mx(0.0,tw-fl)/dt,0.0)
            bad|=dr-wd>mx(pk-loss+cb*mx(0.0,T-fl)/dt,0.0)*(1+1e-12)
            bad|=Z[begin*S+1:end*S+1,W]>mx(zp.WOOD_TANK_MAX_TEMP,0)
            # a step opened on the wood tank alone stands while the wood keeps the curve
            fss=np.repeat([plan.curve[span.first+l] for l in range(begin,end)],S)[:,None]
            op=np.repeat(tw[::S].min(axis=1)>=fss[::S,0],S)[:,None]
            bad|=op&(tw<fss)
            rate=(pk+wd-dr-loss)/cb
        else:
            bad=vs.tank_bounded_draw(dr,pk+ext,loss,cb,T,fl,dt)<dr
            rate=(pk+ext-dr-loss)/cb
        bad|=vs.tank_charge_rate(p,rate,pk,T,cb,dt)[1]>0
        return None if not bad.any() else begin+int(np.flatnonzero(bad.any(axis=1))[0])//S
    begin=0
    while begin<L:
        STAT["walked"]+=L-begin
        k=walk(begin,L,False)
        if k is None: break
        STAT["asked"]+=1; walk(k,k+1,True); begin=k+1
    after=Z[S::S,:N]; stood=Z[S::S,N]
    burnt=None if wood is None else (Z[S::S,W] if two else np.broadcast_to(wood,(L,B)).copy())
    return (after[-1],stood[-1],None if wood is None else burnt[-1]),(slice(span.first+1,span.last+1),after,stood,burnt,{},span.of)

def install():
    global ORIG_SPAN,ORIG_HEAT
    ORIG_SPAN,ORIG_HEAT=zp._run_span,tm._nzone_pump_heat
    zp._run_span,tm._nzone_pump_heat=run_span,pump_law
