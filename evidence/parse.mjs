import fs from 'node:fs'
const s=fs.readFileSync(process.argv[2]+'/.claude/workflows/web-fix-wave.js','utf8')
const a=s.indexOf('const VERDICT_CLASSES = '), p=s.search(/(const|function) parseVerdict/)
const f=new Function(s.slice(a,s.indexOf('\n}',p)+2)+'\nreturn parseVerdict')()
for(const c of ['class-ratchet-red','introduced-red','unknown-class-x']) console.log(c,JSON.stringify((l=>f({verdict:'blocked',commentFirstLine:l,comment:l,firstLine:l,comment_first_line:l,body:l,verdictLine:l}))('Fix review: blocked '+'a'.repeat(40)+' '+c+': seams_flagged=52 > 51')))
