// usage: node replace_drive.mjs <tree> <label> <old-file> <new-file>  -- replaces exactly-one occurrence, runs assertAcceptance
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const [tree, label, oldF, newF] = process.argv.slice(2)
const dir = path.join(tree, 'tools/policy'); const src = fs.readFileSync(path.join(dir, 'policy_lint.mjs'), 'utf8')
const o = fs.readFileSync(oldF, 'utf8'), n = fs.readFileSync(newF, 'utf8')
const c = src.split(o).length - 1
if (c !== 1) { console.log(`NOT APPLIED ${label}: anchor matched ${c}`); process.exit(3) }
const f = path.join(dir, `.policy_lint.hand-${label}.mjs`); fs.writeFileSync(f, src.replace(o, n))
const said = []; const real = console.log; console.log = (...a) => said.push(a.join(' '))
let rc
try { const mod = await import(pathToFileURL(f).href); rc = mod.assertAcceptance(mod.derivations()) }
catch (e) { rc = 'THREW ' + String(e.message).split('\n')[0] } finally { console.log = real; fs.rmSync(f, { force: true }) }
const r = said.filter((s) => /FIXTURE (VACUOUS|OVER-FIRES)/.test(s)).map((s) => s.trim().slice(0, 220))
console.log(`${label} APPLIED rc=${rc} refusals=${r.length}`); for (const x of r.slice(0, 3)) console.log('  ' + x)
console.log('  last: ' + (said.filter(Boolean).slice(-1)[0] || '').trim().slice(0, 200))
