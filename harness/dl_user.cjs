// usage: node card_download.cjs <old card.js> <new card.js>
// Both cards' own download functions in Chromium against a server that answers as Home Assistant 2026.12.4 does:
// auth/sign_path signs for any user; /api/diagnostics is admin only (401), 404 when the entry has no diagnostics, attachment on 200.
const fs=require("fs"),http=require("http"),{chromium}=require("playwright");
const cut=(src,head)=>{const i=src.indexOf(head);if(i<0)throw Error("no "+head);return src.slice(i,src.indexOf("\n}\n",i)+3);};
const pick=(f)=>{const s=fs.readFileSync(f,"utf8");return (s.match(/^const SETTINGS_PATH = .*$/m)||[""])[0]+"\n"+
 ["function navigateTo(","function haLink(","async function configEntryId(","async function downloadDiagnostics("].map(h=>cut(s,h)).join("\n");};
let hits=[];
const srv=http.createServer((q,r)=>{const u=new URL(q.url,"http://x");
 if(u.pathname.startsWith("/api/diagnostics/")){const st=+(u.searchParams.get("st")||q.headers["x-st"]||200);hits.push(st);
  if(st!==200){r.writeHead(st,{"content-type":"text/plain"});return r.end(st===401?"401: Unauthorized":"");}
  r.writeHead(200,{"content-type":"application/json","content-disposition":'attachment; filename="config_entry-heatpump_optimizer-E1.json"'});return r.end('{"data":1}');}
 r.writeHead(200,{"content-type":"text/html"});r.end("<button id=b>x</button>");});
(async()=>{await new Promise(k=>srv.listen(0,k));const base=`http://localhost:${srv.address().port}`;
 const br=await chromium.launch();
 const CASES=[["admin",200,"ok",0],["user without admin rights",401,"ok",0],["entry without diagnostics",404,"ok",0],["sign_path refused, admin",200,"throw",0],["sign_path refused, no admin",401,"throw",0],["sign_path answers after 6 s",200,"ok",6000]];
 const run=async(label,file,[name,st,sign,wait])=>{
  const cx=await br.newContext({acceptDownloads:true});const p=await cx.newPage();const ev=[];
  cx.on("page",n=>{ev.push("new tab");});
  const dl=[];const hook=x=>x.on("download",async d=>{dl.push([d.suggestedFilename(),(await d.failure())||"saved"]);});hook(p);cx.on("page",hook);
  await p.goto(base);await p.addScriptTag({content:pick(file)});
  await p.evaluate(({st,sign,wait,noadmin})=>{const host={plan:{resolveEntity:()=>"sensor.x"},hass:{user:{is_admin:!noadmin},callWS:async m=>{
    if(m.type==="config/entity_registry/get")return{config_entry_id:"E1"};
    if(wait)await new Promise(k=>setTimeout(k,wait));if(sign==="throw")throw Error("no");return{path:m.path+"?authSig=t&st="+st};},
    hassUrl:x=>location.origin+x,fetchWithAuth:x=>fetch(x,{headers:{"x-st":String(st)}})}};
    document.getElementById("b").onclick=()=>downloadDiagnostics(host);},{st,sign,wait,noadmin:st===401});
  await p.click("#b");await p.waitForTimeout(wait+1800);
  const tabs=cx.pages().slice(1);const txt=[];for(const t of tabs)txt.push((await t.evaluate(()=>document.body.innerText).catch(()=>"?")));
  console.log(`${label} | ${name} | downloads=${JSON.stringify(dl)} | tabs left=${tabs.length} ${JSON.stringify(txt)} | card tab at ${p.url().replace(base,"")}`);await cx.close();};
 await Promise.all(CASES.flatMap(c=>[run("old",process.argv[2],c),run("new",process.argv[3],c)]));
 await br.close();srv.close();})();
