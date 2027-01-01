// V2 for D6-s8-03. Own metric: share of pixels darker than 40/255 in a Chromium screenshot of each drawing the card document embeds from docs/img/model,
// and the length of the style text tests/setup_qa_render.mjs cuts from the card. Run from the tree: node <this> [--perturb]; --perturb lends the two-tank style block.
import {createRequire} from 'module'; import fs from 'fs'; const require=createRequire('/'); 
let pw; try{pw=require('playwright')}catch{pw=createRequire('/opt/')('playwright')}
const doc=fs.readFileSync('docs/dashboard-card.md','utf8'); const pics=[...new Set([...doc.matchAll(/img\/model\/[\w-]+\.svg/g)].map(m=>'docs/'+m[0]))];
const style=s=>(s.match(/<style>[\s\S]*?<\/style>/)||[''])[0]; const lend=style(fs.readFileSync('docs/img/model/hydronic-two-tank.svg','utf8'));
const b=await pw.chromium.launch(); const pg=await b.newPage({viewport:{width:900,height:700}});
for(const f of pics){let s=fs.readFileSync(f,'utf8'); if(process.argv.includes('--perturb')&&/single-buffer/.test(f)) s=s.replace(style(s),lend);
 await pg.setContent('<body style="margin:0;background:#fff"><div style="width:900px">'+s.replace(/<\?xml[^>]*>/,'')+'</div>'); const png=(await pg.screenshot()).toString('base64');
 const d=await pg.evaluate(async p=>{const i=new Image();i.src='data:image/png;base64,'+p;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);const a=x.getImageData(0,0,c.width,c.height).data;let n=0;for(let k=0;k<a.length;k+=4)if(a[k]<40&&a[k+1]<40&&a[k+2]<40)n++;return n/(a.length/4)},png);
 console.log(`RESULT dark_share ${f.split('/').pop()}=${d.toFixed(3)} style_chars=${style(s).replace(/<\/?style>/g,'').trim().length}`)}
const card=fs.readFileSync('custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js','utf8'); const re=(fs.readFileSync('tests/setup_qa_render.mjs','utf8').match(/cardSrc\.match\((\/.*?\/)\)/)||[])[1];
console.log(`RESULT renderer_pattern=${re} matched_chars=${(card.match(eval(re))||[''])[0].length}`); await b.close();
