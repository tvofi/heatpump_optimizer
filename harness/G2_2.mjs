// Run from tree root: node <this> 
// Metric: number of `policy_lint.mjs --list` classes (CHECKS) whose checking
// function is in neither CORPUS_CHECK_NAMES nor LOOP_CHECK_NAMES, i.e. that
// policy_lint_mutants.mjs never empties. Class->function: CHECKS[].fn when set;
// otherwise the function lintFile / the loop mode calls for that class (map below).
import path from 'node:path'; import { pathToFileURL } from 'node:url'
const mod = await import(pathToFileURL(path.resolve('tools/policy/policy_lint.mjs')).href)
const FN = { citations: ['checkCitations'], counts: ['checkCounts'], 'no-gh': ['checkNoGh'], 'pr-body': ['checkPrBody'],
  record: ['checkRecord'], render: ['checkRender'], stats: ['frictionEntries', 'frictionKey', 'statsHistogram'], sunset: ['checkSunset'] }
const mutated = new Set([...mod.CORPUS_CHECK_NAMES, ...mod.LOOP_CHECK_NAMES.map((e) => e.name)])
const none = []
for (const c of mod.CHECKS) {
  const fns = c.fn ? [c.fn] : (FN[c.name] || [])
  if (!fns.some((f) => mutated.has(f))) none.push(c.name)
}
console.log(`classes=${mod.CHECKS.length} unmutated=[${none.join(', ')}]`)
console.log(`RESULT classes_with_no_mutant=${none.length}`)
