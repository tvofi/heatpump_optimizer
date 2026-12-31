import fs from 'node:fs'
const g=(root)=>{const s=fs.readFileSync(root+'/.claude/workflows/audit-find.js','utf8');const b=s.match(/\/\/ DISPATCH:BEGIN[\s\S]*?\/\/ DISPATCH:END/)[0];return new Function(b+'\nreturn denominatorGaps')()}
const H=g(process.argv[2]); let seats=0,hitB=[],hitZ=[],lostB=0,lostZ=0
const d=process.argv[2]+'/dev/audit/rounds/'
for(const r of ['round10','round11']) for(const f of fs.readdirSync(d+r).filter(x=>/^reports-.*json$/.test(x))){const j=JSON.parse(fs.readFileSync(`${d}${r}/${f}`));for(const [id,rep] of Object.entries(j.reports??{})){if(!rep?.coverage?.length||rep.coverage.some(c=>c.universe===undefined))continue;seats++
 const dim=id.split('-')[0];const steps=[...new Set(rep.coverage.map(c=>c.step.split('.').pop()))]
 const gaps=H({dim,steps},rep,[]);const b=gaps.filter(x=>/both closed/.test(x)),z=gaps.filter(x=>/printed nothing/.test(x))
 if(b.length){hitB.push(`${r}/${f}:${id}[${b.length}] findings=${rep.findings.length}`);lostB+=rep.findings.length} if(z.length){hitZ.push(`${r}/${f}:${id} ${z} findings=${rep.findings.length}`);lostZ+=rep.findings.length}}}
console.log({seats,closed_and_unfinished:hitB.length,findings_in_them:lostB,universe0:hitZ.length,findings0:lostZ});console.log(hitB.join('\n'));console.log(hitZ.join('\n'))
