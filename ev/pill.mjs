// Reviewer's probe: the header pill with both plans empty, by mode, with and without a configured supply switch.
import {createRequire} from "node:module"; import {readFileSync} from "node:fs"; import {pathToFileURL} from "node:url";
const {chromium}=createRequire(import.meta.url)("playwright"); const [,,tree,planP]=process.argv;
const rig=await import(pathToFileURL(tree+"/tests/card_rig.mjs"));
const st=rig.planStates(JSON.parse(readFileSync(planP,"utf8"))); const q=typeof rig.qaTopologies==="function"?rig.qaTopologies():rig.qaTopologies;
const b=await chromium.launch(); const p=await b.newPage(); await p.setContent("<!DOCTYPE html><body>");
await p.addScriptTag({content:readFileSync(tree+"/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js","utf8")});
const base=JSON.parse(JSON.stringify(Object.values(q)[0]));
const slots=[]; (function w(o){if(o&&typeof o==="object"){if(o.key&&"entity" in o)slots.push(o.key+"="+(o.entity||""));Object.values(o).forEach(w)}})(base); console.log("slots:",slots.join(" ").slice(0,700));
for(const sw of ["switch.hp",""]) for(const mode of ["auto","comfort","boost"]){
 const topo=JSON.parse(JSON.stringify(base)); let set=0;(function w(o){if(o&&typeof o==="object"){if(o.key==="heat_pump_switch_entity"){o.entity=sw||null;set++;}Object.values(o).forEach(w)}})(topo);
 const s=JSON.parse(JSON.stringify(st)); for(const k of Object.keys(s))if(/plan/.test(k)){s[k].state="no plan";delete s[k].attributes.forecast;s[k].attributes.setup_topology=topo;}
 s["switch.heat_pump_optimizer_optimizer_active"]={entity_id:"switch.heat_pump_optimizer_optimizer_active",state:"on",attributes:{mode}};
 s["sensor.heat_pump_optimizer_optimization_status"]={entity_id:"sensor.heat_pump_optimizer_optimization_status",state:"error",attributes:{control_connected:!!sw}};
 const t=await p.evaluate(s=>{const c=document.createElement("heatpump-optimizer-card");document.body.appendChild(c);c.setConfig({type:"custom:heatpump-optimizer-card"});c.hass={states:s,language:"en",locale:{language:"en"}};const r=[...c.shadowRoot.querySelectorAll("ha-card *")].filter(e=>!e.children.length&&/own curve|without a plan|Fallback|Planning/.test(e.textContent)).map(e=>e.textContent.trim());const h=c.shadowRoot.querySelector("ha-card").textContent.match(/(Fallback[^]*?curve|\w+: running without a plan)/);c.remove();return h&&h[0]},s);
 console.log(`supply switch ${sw?"configured":"none      "} slot_edits=${set} mode=${mode.padEnd(8)} pill="${t}"`);
}
await b.close();
