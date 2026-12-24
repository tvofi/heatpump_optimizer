// Reviewer's capture: changed views at the head, phone/desktop x light/dark, as one contact sheet each.
import {fileURLToPath} from "node:url"; import {createRequire} from "node:module"; import {readFileSync,writeFileSync} from "node:fs";
const require=createRequire(import.meta.url); const {chromium}=require("playwright");
const [,,planP,out]=process.argv; const repo=fileURLToPath(new URL("..",import.meta.url));
const rig=await import(repo+"tests/card_rig.mjs"); const FROZEN=rig.FROZEN||new Date("2026-01-15T10:00:00");
const src=readFileSync(repo+"custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js","utf8");
const states=rig.withActuals(rig.planStates(JSON.parse(readFileSync(planP,"utf8"))));
const b=await chromium.launch();
await Promise.all([["phone",375,812,true],["desktop",1280,800,false]].flatMap(d=>[false,true].map(dark=>[...d,dark])).map(async([nm,w,h,touch,dark])=>{
 const ctx=await b.newContext({viewport:{width:w,height:h},isMobile:touch,hasTouch:touch,colorScheme:dark?"dark":"light"});
 await ctx.clock.setFixedTime(FROZEN); const p=await ctx.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
 const vars=dark?"--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--card-background-color:#1c1c1c;--ha-card-background:#1c1c1c;--divider-color:#444;--primary-color:#03a9f4;background:#111":"background:#fafafa";
 await p.setContent(`<!DOCTYPE html><meta name="viewport" content="width=device-width"><html style="${vars}"><body style="margin:8px;font-family:Roboto,Arial">`);
 await p.addScriptTag({content:src}); const shots=[];
 const snap=async l=>{await p.waitForTimeout(120);shots.push([l,(await p.screenshot()).toString("base64")]);};
 const set=(over)=>p.evaluate(({st,dark})=>{let c=window.__c;if(!c){c=window.__c=document.createElement("heatpump-optimizer-card");document.body.appendChild(c);c.setConfig({type:"custom:heatpump-optimizer-card"});}
   c.hass={states:st,language:"en",locale:{language:"en"},themes:{darkMode:dark},user:{is_admin:true},callApi:()=>new Promise(()=>{}),callService:async()=>{throw new Error("refused")}};},{st:over,dark});
 if(rig.qaTopologies){try{const q=typeof rig.qaTopologies==="function"?rig.qaTopologies():rig.qaTopologies;const t=Object.values(q)[0];for(const k of Object.keys(states))if(/plan/.test(k)&&states[k].attributes&&states[k].attributes.forecast)states[k].attributes.setup_topology=t;}catch(e){console.log("topo",String(e))}}
 await set(states); await snap("tile");
 const noplan=JSON.parse(JSON.stringify(states)); const sp=Object.keys(states).filter(k=>/plan/.test(k)&&k.startsWith("sensor."));
 for(const k of sp){noplan[k].state="no plan"; for(const a of ["forecast","actions"]) delete noplan[k].attributes[a];}
 console.log(sp.join(","), Object.keys(rig).join(","));
 for(const base of new Set(sp.flatMap(k=>[k.replace(/^sensor\./,"").replace(/_plan.*$/,""),k.replace(/^sensor\./,"").replace(/_(space|dhw)?_?(heating|hot_water)?_?plan.*$/,"")]))){const id=`switch.${base}_optimizer_active`;noplan[id]={entity_id:id,state:"on",attributes:{mode:"comfort"}};} const swid="any";
 await set(noplan); await snap("comfort, no plan ("+swid+")");
 await set(states); await p.evaluate(()=>window.__c.dialog.open()); await snap("dialog plan");
 const box=await p.evaluate(()=>{const s=window.__c.shadowRoot.querySelector("dialog.expanded .chartwrap svg");const r=s&&s.getBoundingClientRect();return r&&[r.left,r.top,r.width,r.height]});
 if(box){for(const f of [0.3,0.62]){await p.mouse.move(box[0]+box[2]*f,box[1]+box[3]*0.4);await p.evaluate(()=>0);await snap("tooltip "+f);}}
 const n=await p.evaluate(()=>window.__c.shadowRoot.querySelectorAll("dialog.expanded .dlg-tab").length);
 for(let i=1;i<n;i++){const t=await p.evaluate(i=>{const e=window.__c.shadowRoot.querySelectorAll("dialog.expanded .dlg-tab")[i];e.click();return e.textContent.trim()},i);await snap("tab "+t);}
 if(errs.length)console.log("PAGEERR",nm,dark,errs.slice(0,3));
 const q=await ctx.newPage(); await q.setViewportSize({width:touch?1560:1960,height:400});
 await q.setContent(`<body style="margin:6px;display:flex;flex-wrap:wrap;gap:6px;font:12px Arial">`+shots.map(([l,s])=>`<div style="width:${touch?250:640}px">${l}<br><img style="width:100%" src="data:image/png;base64,${s}"></div>`).join(""));
 await q.waitForTimeout(200); await q.screenshot({path:`${out}/sheet-${nm}-${dark?"dark":"light"}.png`,fullPage:true}); console.log(nm,dark,shots.map(x=>x[0]).join(" / "));
}));
await b.close();
