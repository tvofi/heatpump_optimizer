// Usage (from tree root): node $S/harness/G2_1.mjs <functionName> [<functionName>...]
// Empties each named function's return in a copy of tools/policy/policy_lint.mjs
// written beside the original, runs the real assertAcceptance, and prints
// RESULT acceptance_rc_<name>=<rc>. Name "none" = null control (unmutated).
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const HERE = path.resolve('tools/policy'); const SRC = fs.readFileSync(path.join(HERE, 'policy_lint.mjs'), 'utf8')
for (const name of process.argv.slice(2)) {
  let text = SRC
  if (name !== 'none') {
    const re = new RegExp(`^((?:export )?function ${name}\\(([^)]*)\\) \\{)$`, 'm')
    text = SRC.replace(re, (_m, sig) => `${sig}\n  return [] // MUTANT`)
    if (text === SRC) { console.log(`RESULT applied_${name}=0`); continue }
    console.log(`RESULT applied_${name}=1`)
  }
  const f = path.join(HERE, `.policy_lint.mutant-h${name}.mjs`)
  fs.writeFileSync(f, text)
  const said = []; const real = console.log; console.log = (...a) => said.push(a.join(' '))
  let rc
  try { const mod = await import(pathToFileURL(f).href); rc = mod.assertAcceptance(mod.derivations()) }
  catch (e) { rc = 'THREW ' + String(e.message).split('\n')[0] }
  finally { console.log = real; fs.rmSync(f, { force: true }) }
  const first = said.find((s) => /FIXTURE (VACUOUS|OVER-FIRES)/.test(s)) || '(none)'
  console.log(`RESULT acceptance_rc_${name}=${rc}`); console.log(`  first refusal: ${first.trim().slice(0, 200)}`)
}
