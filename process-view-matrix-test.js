(() => {
// Renders the live card for every layout the optimizer can publish (topology.layout_edges, v10.4.11)
// and reports, per cell: crash, what the card drew, edges it could not draw, overlaps, mass imbalance.
const find=(root,tag)=>{for(const el of root.querySelectorAll('*')){if(el.tagName===tag)return el; if(el.shadowRoot){const r=find(el.shadowRoot,tag); if(r) return r;}} return null;};
const c=find(document,'VEDPANNA-CARD');
const realHass=c._hass, realTopo=c._topo, E0={...c._config.entities};
const st=(id,state,attrs={})=>({entity_id:id,state:String(state),attributes:attrs,last_changed:new Date().toISOString(),last_updated:new Date().toISOString()});
const edgesFor=(key,{two_zone,wood,dhw_coil,dhw,combi})=>{ // mirror of topology.layout_edges
  const e=[['heat_pump','buffer_tank']]; const chain=[['wood_tank','buffer_tank']];
  if(key==='no_valve'){e.push(['buffer_tank','upper_zone']); if(two_zone)e.push(['buffer_tank','lower_zone']); if(wood)e.push(...chain);}
  else if(key==='single_tank_valve'){e.push(['buffer_tank','mixing_valve'],['mixing_valve','upper_zone']); if(two_zone)e.push(['mixing_valve','lower_zone']); if(wood)e.push(...chain);}
  else if(key==='two_tank_4way'){e.push(['buffer_tank','mixing_valve'],['wood_tank','mixing_valve'],['mixing_valve','upper_zone'],['mixing_valve','lower_zone']); if(dhw_coil)e.push(['wood_tank','dhw_tank']);}
  else if(key==='valve_upper_direct_slab'){e.push(['buffer_tank','mixing_valve'],['mixing_valve','upper_zone'],['buffer_tank','lower_zone']); if(wood)e.push(...chain);}
  else if(key==='slab_shunt'){e.push(['buffer_tank','mixing_valve'],['mixing_valve','upper_zone'],['buffer_tank','slab_shunt'],['slab_shunt','lower_zone']);}
  if(dhw)e.push([combi?'buffer_tank':'heat_pump','dhw_tank']);
  return e;
};
const cells=[];
for(const layout of ['no_valve','single_tank_valve','two_tank_4way','valve_upper_direct_slab','slab_shunt'])
 for(const two_zone of [false,true]) for(const wood of [false,true]) for(const dhw of [false,true]) for(const combi of [false,true]) for(const dhw_coil of [false,true]){
  if(!dhw&&(combi||dhw_coil)) continue; if(combi&&dhw_coil) continue;
  if(layout==='two_tank_4way'&&(!two_zone||!wood)) continue;          // topology_layout_valid
  if(layout==='valve_upper_direct_slab'&&(!two_zone||wood)) continue;
  if(layout==='slab_shunt'&&!two_zone) continue;
  if(dhw_coil&&!wood) continue;
  cells.push({layout,two_zone,wood,dhw,combi,dhw_coil});
 }
const out=[];
for(const cell of cells){
  const name=[cell.layout,cell.two_zone?'2z':'1z',cell.wood?'wood':'-',cell.dhw?(cell.combi?'combi':cell.dhw_coil?'dhw+coil':'dhw'):'-'].join(' ');
  try{
    const edges=edgesFor(cell.layout,cell);
    const topo={...realTopo,layout:cell.layout,edges,two_zone:cell.two_zone,dhw:cell.dhw,dhw_wood_coil:cell.dhw_coil,
      wood:{...(realTopo.wood||{}),present:cell.wood}, two_tank_modelled:cell.layout==='two_tank_4way',
      zone_emitters:cell.two_zone?realTopo.zone_emitters:{upper:(realTopo.zone_emitters||{}).upper}};
    const states={...realHass.states,'sensor.test_topo':st('sensor.test_topo','x',{setup_topology:topo})};
    c._config.topology_entity='sensor.test_topo'; c._topoSig=null;
    c._hass={...realHass,states}; c._applyTopology(c._hass); c._lastKey=null; c._render();
    const svg=c.shadowRoot.querySelector('.mwrap svg');
    const labels=[...svg.querySelectorAll('[aria-label]')].map(e=>e.getAttribute('aria-label').split(/[ :·,]/)[0]);
    const drawn=[...new Set(labels)];
    const places=new Set(edges.flat());
    const want={wood_tank:/Vedtank|Vedpanna/,buffer_tank:/Buffert/,mixing_valve:/Shunt|4-väg|Blandn/,dhw_tank:/Varmvatten/,slab_shunt:/shunt/i,heat_pump:/Värmepump/,lower_zone:/Nedervåning/,upper_zone:/Övervåning/};
    const missing=[...places].filter(p=>want[p]&&!drawn.some(d=>want[p].test(d)));
    const extra=Object.entries(want).filter(([p,re])=>!places.has(p)&&drawn.some(d=>re.test(d))).map(([p])=>p);
    const F=c._lastFlows||{}; const m=F.m||{};
    out.push({cell:name, drawn:drawn.join(','), missing:missing.join(',')||'-', extra:extra.join(',')||'-', flows:Object.keys(m).length?`hp ${(+m.hp).toFixed(2)} house ${(+m.h).toFixed(2)}`:'none'});
  }catch(e){ out.push({cell:name, error:String(e).slice(0,160)}); }
}
delete c._config.topology_entity; c._topoSig=null; c._config.entities=E0; c._hass=realHass; c._lastKey=null; c.hass=realHass;
return {cells:out.length, rows:out};
})()
