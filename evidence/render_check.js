const {chromium}=require('playwright');const fs=require('fs');const cp=require('child_process');
const files=cp.execSync("git ls-files '*.md'",{encoding:'utf8'}).split('\n').filter(f=>f&&!f.startsWith('dev/'));
const blocks=[];for(const f of files){for(const m of fs.readFileSync(f,'utf8').matchAll(/^```mermaid\n([\s\S]*?)^```/gm))blocks.push([f,m[1]]);}
blocks.push(['NULL-CONTROL','flowchart LR\n  A --> --> ((('] );
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.setContent('<html><body></body></html>');await p.addScriptTag({path:process.argv[2]});
const v=await p.evaluate(()=>{mermaid.initialize({startOnLoad:false});return 'ok'});
let ok=0,bad=[];for(const [f,src] of blocks){const r=await p.evaluate(async(s)=>{try{const {svg}=await mermaid.render('d'+Math.random().toString(36).slice(2),s);return svg.length>200?'ok':'short'}catch(e){return 'ERR '+String(e).slice(0,120)}},src);
if(r==='ok')ok++;else bad.push(f+': '+r);}
console.log(`mermaid=${process.argv[2].split('/').slice(-4,-2).join('/')} blocks=${blocks.length} ok=${ok}`);bad.forEach(x=>console.log('  FAIL '+x));await b.close();})();
