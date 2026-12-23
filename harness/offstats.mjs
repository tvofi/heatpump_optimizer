import fs from 'node:fs'
const m=await import('SCRATCH/stats-clone/tools/policy/policy_lint.mjs'), C='SCRATCH/c11/'
const J=(f)=>JSON.parse(fs.readFileSync(C+f)); const ns=fs.readdirSync(C).filter(f=>/^\d+\.pull\.json$/.test(f)).map(f=>+f.split('.')[0])
for (const mode of ['objects','strings']) {
  const fetched=new Map(), prs=ns.map(pr=>({pr}))
  for (const n of ns){const p=J(n+'.pull.json'),c=J(n+'.comments.json'),r=J(n+'.reviews.json'); const g=(x)=>mode==='objects'?x:x.body??''
    fetched.set(n,{body:p.body??'',title:p.title,comments:c.map(g),reviews:r.map(g)})}
  let h; try{h=m.statsHistogram(prs,fetched,['merge'])}catch(e){console.error(mode,'ERR',e.message);continue}
  const tot=[...h.verdicts.values()].reduce((a,x)=>a+x.entries,0); console.error(mode,'pulls',ns.length,'verdict entries',tot,'friction keys',h.friction.size)
  if(!tot) continue
  const out=[]; for(const t of [h.verdicts,h.friction]) for(const [k,c] of t) if(c.prs.size>=3) out.push('    '+c.entries+' / '+c.prs.size+'  '+k+'   <- at or over threshold')
  fs.writeFileSync('SCRATCH/out/stats3.txt',out.join('\n')+'\n'); break
}
