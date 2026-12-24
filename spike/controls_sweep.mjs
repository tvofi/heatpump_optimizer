// Do the chart buttons meet the "now" label? Design evidence for row 26; never merged.
//   node spike/controls_sweep.mjs <plan payload> gap [width step] [shard/of]   every width, 320 to 1920
//   node spike/controls_sweep.mjs <plan payload> pan                           20 real pans, six languages
// Env: CARD (a patched card), HEIGHTS, WIDTHS (comma lists). One JSON line per size;
// pipe them to spike/controls_summary.py. "gap" is the vertical distance between the
// label row and the nearest button: above 0, no pan and no language can make them meet.
import {fileURLToPath} from "node:url"; import {createRequire} from "node:module"; import {readFileSync} from "node:fs";
const require=createRequire(import.meta.url); const {chromium}=require("playwright");
const [,,planP,mode,step="1",shard="0/1"]=process.argv;
const repo=fileURLToPath(new URL("..",import.meta.url));
const rig=await import(repo+"tests/card_rig.mjs");
const FROZEN=rig.FROZEN||new Date("2026-01-15T10:00:00");const plan=JSON.parse(readFileSync(planP,"utf8"));
let src=readFileSync(repo+"custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js","utf8");
src=readFileSync(process.env.CARD||repo+"custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js","utf8");
const states=rig.withActuals(rig.planStates(plan));
const [si,sn]=shard.split("/").map(Number);
const b=await chromium.launch();
const LANGS=mode==="pan"?["en","sv","de","da","nb","fi"]:["en"];
const HEIGHTS=(process.env.HEIGHTS||"800").split(",").map(Number);
const out=[];
for(const touch of [true,false]){
 const ctx=await b.newContext({viewport:{width:800,height:800},isMobile:touch,hasTouch:touch});
 await ctx.clock.setFixedTime(FROZEN);const p=await ctx.newPage(); const errs=[];p.on("pageerror",e=>errs.push(String(e)));
 await p.setContent('<!DOCTYPE html><meta name="viewport" content="width=device-width"><body style="margin:8px">');
 await p.addScriptTag({content:src});
 await p.evaluate(st=>{const c=document.createElement("heatpump-optimizer-card");document.body.appendChild(c);c.setConfig({type:"custom:heatpump-optimizer-card"});c.hass={states:st,language:"en",locale:{language:"en"},callApi:()=>new Promise(()=>{})};window.__c=c;window.__st=st;
  window.__m=(root)=>{const q=root.querySelector("text.now-label");const bs=[...root.querySelectorAll(".viewctl button")];const w=root.querySelector(".chartwrap");
    const r=e=>{const x=e.getBoundingClientRect();return [x.left,x.top,x.right,x.bottom]};
    return {l:q&&r(q),t:q&&q.textContent,b:bs.map(r),w:w&&r(w),s:w&&r(w.querySelector("svg"))}};},states);
 const WS=process.env.WIDTHS?process.env.WIDTHS.split(",").map(Number):Array.from({length:Math.floor(1600/+step)+1},(_,i)=>320+i*+step);
 for(let wi=0;wi<WS.length;wi++){const w=WS[wi]; if(wi%sn!==si)continue;
  for(const h of (mode==="gap"?HEIGHTS:(process.env.HEIGHTS?HEIGHTS:[812]))){
   await p.setViewportSize({width:w,height:h});
   const res=await p.evaluate(async({mode,LANGS})=>{const c=window.__c;const raf=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
     const ov=(a,b)=>a&&b[0]<a[2]&&b[2]>a[0]&&b[1]<a[3]&&b[3]>a[1];
     const R={};c.hass={states:{...window.__st},language:"en",locale:{language:"en"},callApi:()=>new Promise(()=>{})};c.renderForced&&c.renderForced();await raf();
     for(const where of ["tile","dialog"]){
      if(where==="dialog"){c.dialog.open();await raf();await raf();}
      const root=()=>where==="dialog"?c.shadowRoot.querySelector("dialog.expanded"):c.shadowRoot.querySelector("ha-card");
      if(mode==="gap"){await raf();const m=__m(root());
        // pan-free: vertical distance between the label row and every button; negative = some pan collides
        R[where]={gap:m.l&&m.b.length?Math.min(...m.b.map(x=>Math.max(m.l[1]-x[3],x[1]-m.l[3]))):null,bh:m.b[0]&&m.b[0][3]-m.b[0][1],cw:m.w&&m.w[2]-m.w[0],n:m.b.length,row:!!root().querySelector(".viewctl.row"),svgh:m.s[3]-m.s[1]};
      } else { const L={};
       for(const lg of LANGS){c.hass={states:window.__st,language:lg,locale:{language:lg},callApi:()=>new Promise(()=>{})};await raf();
        const lim=c.view.limits;const now=Date.now();let reset=0,any=0,seen=0,word="",x0=9,x1=-9;const span=lim.maxSpan;
        for(let i=0;i<20;i++){c.view.range={start:now-(i+0.5)/20*span,span};(c.view.renderView?c.view.renderView():c.render());await raf();const m=__m(root());if(!m.l)continue;seen++;word=m.t;{const f=(m.l[0]-m.s[0])/(m.s[2]-m.s[0]);x0=Math.min(x0,f);x1=Math.max(x1,f);}if(m.b[2]&&ov(m.l,m.b[2]))reset++;if(m.b.some(x=>ov(m.l,x)))any++;}
        c.view.range=null;c.view.renderView&&c.view.renderView();await raf();
        L[lg]=[seen,reset,any,word,+x0.toFixed(2),+x1.toFixed(2)];}
       R[where]=L;}
      if(where==="dialog"){c.dialog.close();await raf();}
     }
     return R;},{mode,LANGS});
   out.push({touch,w,h,...res});
  }}
 if(errs.length)console.error("PAGEERR",errs.slice(0,3));
 await ctx.close();}
await b.close(); for(const o of out)console.log(JSON.stringify(o));
