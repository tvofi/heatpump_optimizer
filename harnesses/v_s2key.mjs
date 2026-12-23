// Verifier harness D13-s2-02/03/04. Drives production frictionResolves; own rule for the rest. Run from a checkout root: node v_s2key.mjs <s2/window.json>
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; import {execFileSync} from 'node:child_process'
const L=await import(pathToFileURL(path.resolve('tools/policy/policy_lint.mjs')))
const dir=d=>fs.readdirSync(`dev/governance/${d}`).filter(f=>f.endsWith('.md')).map(f=>f.slice(0,-3))
for(const d of ['roles','dimensions','rules']){const a=dir(d);const ok=a.filter(x=>L.frictionResolves(x));console.log(d,a.length,'bare accepted',ok.length,ok.join(' '),'| refused',a.filter(x=>!ok.includes(x)).join(' '))
 console.log('  with .md accepted',a.filter(x=>L.frictionResolves(x+'.md')).length)}
const W=JSON.parse(fs.readFileSync(process.argv[2],'utf8'))
const budgets=execFileSync('node',['tools/policy/policy_lint.mjs','--budgets'],{encoding:'utf8',maxBuffer:1e8}).split('\n').map(l=>/^(\S+\.md)\s+\d+\s/.exec(l)?.[1]).filter(Boolean)
console.log('budget paths',budgets.length,'rules printed as',budgets.filter(p=>/rules\//.test(p)).slice(0,3))
let late=0,canon=0,res=0,all=0,canonAll=0;const ids={}
for(const p of W.prs){ if(!p.friction)continue
 for(const e of L.frictionEntries(p.friction)){const id=String(e.id??e.rule??e.key??'').replace(/#.*$/,'');all++;const c=/^dev\/governance\/rules\//.test(id);canonAll+=c
  if(p.merged_at>'2026-12-18T08:09:06Z'){late++;res+=!!L.frictionResolves(id);if(c&&!budgets.includes(id)){canon++;ids[id]=(ids[id]??0)+1}}}}
console.log({all,canonAll,late,res,canon,ids}); console.log('sample entry',JSON.stringify(L.frictionEntries(W.prs.find(p=>p.friction&&p.friction.length>30).friction)[0]))
const src=fs.readFileSync('.claude/workflows/web-fix-wave.js','utf8')
const grab=(re)=>re.exec(src)[1].replace(/\/\/.*$/gm,'')
const taught=[...grab(/VERDICT_CLASSES = \[([\s\S]*?)\n\]/).matchAll(/'([a-z-]+)'/g)].map(m=>m[1]); const alias=[...grab(/VERDICT_ALIASES = \{([\s\S]*?)\n\}/).matchAll(/'?([a-z-]+)'?\s*:\s*'/g)].map(m=>m[1])
const cnt={};let b=0;for(const p of W.prs)for(const v of p.verdicts){const m=/^Fix review:\s*blocked\s+[0-9a-f]{40}(?:\s+([a-z][a-z0-9-]*)\s*:)?/.exec(v.first);if(m){b++;const c=m[1]??'(none)';if(!taught.includes(c)&&!alias.includes(c))cnt[c]=(cnt[c]??0)+1}}
console.log('taught',taught.length,'aliases',alias.length,'blocked',b,'untaught',Object.values(cnt).reduce((a,c)=>a+c,0),'words',Object.keys(cnt).length)
