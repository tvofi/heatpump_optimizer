import fs from 'node:fs'
const s=fs.readFileSync('tools/policy/brief_lint.mjs','utf8')
const grab=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b))
const code=grab('const VERSION_ARROW_RE','// ---------------------------------------------------------------------------\n// class 5')
const f=new Function(code+';return versionLiteralsIn')()
console.log(JSON.stringify(f('VERSION 1.0.0 -> 2.0.0')))
