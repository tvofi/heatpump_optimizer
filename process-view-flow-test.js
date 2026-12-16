(() => {
const find=(root,tag)=>{for(const el of root.querySelectorAll('*')){if(el.tagName===tag)return el; if(el.shadowRoot){const r=find(el.shadowRoot,tag); if(r) return r;}} return null;};
const c=find(document,'VEDPANNA-CARD');
const realHass=c._hass, realTopo=c._topo, realApply=c._applyTopology;
const E=c._config.entities;
const st=(id,state,attrs={})=>({entity_id:id,state:String(state),attributes:attrs,last_changed:new Date().toISOString(),last_updated:new Date().toISOString()});
const baseEdges=realTopo.edges;
const variants={
  live:{},
  burning_hpA:{states:{[E.burning]:'on',[E.near_full]:'on',[E.rise]:'8',[E.hp_power]:'1.5',[E.hp_heat]:'5'},topo:{}},
  dhw_B_meter:{states:{[E.hp_power]:'2',[E.hp_heat]:'6','sensor.test_duty':'hot_water','sensor.test_flow':['24',{unit_of_measurement:'L/min'}]},ents:{hp_duty:'sensor.test_duty',hp_flow:'sensor.test_flow'}},
  valvepos_pump:{states:{'sensor.test_pos':'30','switch.test_pump':'on','sensor.test_ret':'27'},ents:{valve_pos:'sensor.test_pos',house_pump:'switch.test_pump',house_return:'sensor.test_ret'}},
  pump_off:{states:{'switch.test_pump':'off',[E.hp_power]:'0',[E.hp_heat]:'0'},ents:{house_pump:'switch.test_pump'}},
  no_wood:{topo:{edges:baseEdges.filter(e=>e[0]!=='wood_tank'),wood:{present:false}}},
  no_dhw_one_zone:{topo:{edges:baseEdges.filter(e=>e[1]!=='dhw_tank'&&e[1]!=='lower_zone'),dhw:false,two_zone:false}},
  future_slots:{topo:{slots:[...realTopo.slots,{key:'mixing_valve_position_entity',entity:'sensor.test_pos'},{key:'house_flow_meter_entity',entity:'sensor.test_hflow'}]},states:{'sensor.test_pos':'55','sensor.test_hflow':['0.31',{unit_of_measurement:'kg/s'}]},useApply:true},
};
const results={};
for (const [name,v] of Object.entries(variants)) {
  try {
    const states={...realHass.states};
    for (const [id,val] of Object.entries(v.states||{})) { const [s,a]=Array.isArray(val)?val:[val,{}]; states[id]={...(states[id]||st(id,s)),state:String(s),attributes:{...((states[id]||{}).attributes||{}),...a}}; }
    const topo={...realTopo,...(v.topo||{})};
    if (v.useApply) { states['sensor.test_topo']=st('sensor.test_topo','x',{setup_topology:topo}); c._config.topology_entity='sensor.test_topo'; c._topoId=null; c._topoSig=null; c._applyTopology=realApply; }
    else { c._applyTopology=()=>{}; c._topo=topo; }
    c._config.entities={...E,...(v.ents||{})};
    c._hass={...realHass,states};
    c._lastKey=null; c._render();
    const F=c._lastFlows, m=F.m;
    const svg=c.shadowRoot.querySelector('.mwrap svg');
    const mm=svg.getScreenCTM().inverse(); const box=(el)=>{const r=el.getBoundingClientRect(); const p1=new DOMPoint(r.left,r.top).matrixTransform(mm), p2=new DOMPoint(r.right,r.bottom).matrixTransform(mm); return [p1.x,p1.y,p2.x,p2.y];};
    const labels=[...svg.querySelectorAll('text, rect.tagbg, rect.lvl, rect.lcd, rect.actuator, circle.probe')].map(t=>({n:(t.textContent||t.getAttribute('class')).trim().slice(0,20),b:box(t)}));
    const overl=[];
    for(const p of [...svg.querySelectorAll('path')].filter(e=>e.querySelector('title'))){const L=p.getTotalLength(); for(let d=0; d<=L; d+=3){const pt=p.getPointAtLength(d); const l=labels.find(l=>pt.x>l.b[0]-2&&pt.x<l.b[2]+2&&pt.y>l.b[1]-2&&pt.y<l.b[3]+2); if(l){overl.push(p.querySelector('title').textContent.split(' · ')[0]+' ⟂ '+l.n); break;}}}
    // balances (kg/s): wood tank, buffer tank, each T on the bottom pipe
    const wood=!!svg.querySelector('[aria-label^="Vedpanna"]');
    const bal={
      buffer:(m.A+m.x)-(m.vb)-m.L1,
      T570:m.L1-m.hp-m.L2, T507:m.L2-(svg.querySelector('[aria-label^="Shuntventil"]')?m.ret:0)-m.L3, T480:m.L3+(m.h+m.B)-m.bw,
      wood: wood ? m.bw-m.vw-m.x : 0,
      valve:(m.vw+m.vb+m.ret)-m.h,
    };
    const bad=Object.entries(bal).filter(([k,x])=>Math.abs(x)>1e-6).map(([k,x])=>k+'='+x.toFixed(3));
    results[name]={hp:m.hp.toFixed(2),house:m.h.toFixed(2),f:m.f.toFixed(2),wood_share:m.sw.toFixed(2),A:m.A.toFixed(2),B:m.B.toFixed(2),boiler:m.b.toFixed(2),
      anim:svg.querySelectorAll('.mflow').length, reversed:[...svg.querySelectorAll('.mflow')].filter(e=>e.style.animationDirection==='reverse').length,
      imbalance:bad.length?bad:'ok', overlaps:overl.length?overl:'none', src:F.src, readout:c.shadowRoot.querySelector('.flows')?.innerText.replace(/\s+/g,' ').slice(0,260)};
  } catch(e) { results[name]={error:String(e.stack||e).slice(0,400)}; }
}
// restore
c._applyTopology=realApply; c._config.entities=E; delete c._config.topology_entity; c._topoId=null; c._topoSig=null; c._hass=realHass; c._lastKey=null; c.hass=realHass;
return results;
})()
