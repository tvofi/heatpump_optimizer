// v_verdict.mjs: with VERDICT_CLASSES unreadable, which key does a blocked verdict take? (units 609bbdaae8, 15e5f08789). Run from the baseline root.
import fs from 'node:fs'
const s=fs.readFileSync('tools/policy/policy_lint.mjs','utf8'), w=fs.readFileSync('.claude/workflows/web-fix-wave.js','utf8')
const lit=/const VERDICT_RE = new RegExp\(\n([\s\S]*?)\n\)/.exec(w)[1]; console.log(lit)
const sha='a'.repeat(40)
for (const c of [['tests-red','head-moved'],[]]) { const re=new Function('VERDICT_CLASSES',`return new RegExp(${lit})`)(c)
 for (const t of ['tests-red','head-moved']) { const m=re.exec(`Fix review: blocked ${sha} ${t}: x`); console.log(JSON.stringify(c),t,'->',m?(m[1]?m[1]:m[5]?m[5].toLowerCase():'other'):'no match') } }
