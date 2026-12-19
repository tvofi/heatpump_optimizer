// Run from tree root: node <this>
// For a class whose check function is NOT in policy_lint_mutants' enumeration
// (no-gh) and, as the null control, one that IS (duplicates): delete the
// class's REQUIRED_ROT pin line AND empty its check, then run the real
// assertAcceptance. rc=0 means the class is gutted with every in-run pin green;
// only a mutation-lane arm could then notice, and no-gh has none.
// RESULT acceptance_rc_<class>_pin_and_check_removed=<rc>; RESULT lane_has_arm_<class>=<0|1>
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const HERE = path.resolve('tools/policy'); const SRC = fs.readFileSync(path.join(HERE, 'policy_lint.mjs'), 'utf8')
const lane = await import(pathToFileURL(path.join(HERE, 'policy_lint.mjs')).href)
const armed = new Set([...lane.CORPUS_CHECK_NAMES, ...lane.LOOP_CHECK_NAMES.map((e) => e.name)])
const cases = [['no-gh', "  'no-gh': { count: 1 },\n", 'checkNoGh'], ['duplicates', '  duplicates: { count: 1 },\n', 'checkDuplicates']]
for (const [cls, pin, fn] of cases) {
  if (SRC.split(pin).length !== 2) { console.log(`RESULT applied_${cls}=0`); continue }
  let t = SRC.replace(pin, '')
  const t2 = t.replace(new RegExp(`^(function ${fn}\\([^)]*\\) \\{)$`, 'm'), '$1\n  return [] // MUTANT')
  if (t2 === t) { console.log(`RESULT applied_${cls}=0`); continue }
  const f = path.join(HERE, `.policy_lint.mutant-g29${fn}.mjs`); fs.writeFileSync(f, t2)
  const said = []; const real = console.log; console.log = (...a) => said.push(a.join(' '))
  let rc; try { const m = await import(pathToFileURL(f).href); rc = m.assertAcceptance(m.derivations()) } catch (e) { rc = 'THREW' } finally { console.log = real; fs.rmSync(f, { force: true }) }
  console.log(`RESULT acceptance_rc_${cls}_pin_and_check_removed=${rc}`)
  console.log(`RESULT lane_has_arm_${cls}=${armed.has(fn) ? 1 : 0}`)
  const first = said.find((s) => /FIXTURE (VACUOUS|OVER-FIRES)/.test(s)); if (first) console.log('  first refusal: ' + first.trim().slice(0, 160))
}
