// usage: node empty_drive.mjs <tree> <fnName|-> [retexpr]   ('-' = null control)
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const [tree, name, ret = '[]'] = process.argv.slice(2)
const dir = path.join(tree, 'tools/policy'); const src = fs.readFileSync(path.join(dir, 'policy_lint.mjs'), 'utf8')
let text = src
if (name !== '-') {
  const re = new RegExp(`^((?:export )?function ${name}\\(([^)]*)\\) \\{)$`, 'm')
  text = src.replace(re, (_m, sig) => `${sig}\n  return ${ret} // MUTANT`)
  if (text === src) { console.log(`NOT APPLIED ${name}`); process.exit(3) }
}
const f = path.join(dir, `.policy_lint.hand-${name === '-' ? 'null' : name}.mjs`)
fs.writeFileSync(f, text)
const said = []; const real = console.log; console.log = (...a) => said.push(a.join(' '))
let rc
try { const mod = await import(pathToFileURL(f).href); rc = mod.assertAcceptance(mod.derivations()) }
catch (e) { rc = 'THREW ' + String(e.message).split('\n')[0] }
finally { console.log = real; fs.rmSync(f, { force: true }) }
const refusals = said.filter((s) => /FIXTURE (VACUOUS|OVER-FIRES)/.test(s)).map((s) => s.trim().slice(0, 220))
console.log(`${name} rc=${rc} refusals=${refusals.length}`); for (const r of refusals.slice(0, 3)) console.log('  ' + r)
console.log('  last: ' + (said.filter(Boolean).slice(-1)[0] || '').trim().slice(0, 200))
