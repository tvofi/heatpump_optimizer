// Harness (D5 C1, A12): brief_lint.mjs's comment above its acceptance sum says a failing acceptance leaves
// "the other two" reported, i.e. three acceptances; the summed calls in the default-run block are counted.
//   node $OUT/harness/A12/brief_acceptances.mjs --root .
// Key: the number word in "still reports the other <N>" (+1 for the failing one) vs the `acceptanceRc += <fn>(`
// statements inside main()'s `if (defaultRun) {` block, each a function the module defines (checked by name).
// RESULT stated_total=<n> summed=<n> mismatch=<0|1>
import fs from 'node:fs'; import path from 'node:path'
const root = process.argv[process.argv.indexOf('--root') + 1] || '.'
const src = fs.readFileSync(path.join(root, 'tools/policy/brief_lint.mjs'), 'utf8')
const W = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14 }
const m = src.match(/still\s*\n?\/\/\s*reports the other (\w+)|still reports the other (\w+)/)
const stated = (W[(m[1] || m[2])] ?? NaN) + 1
const at = src.indexOf('let acceptanceRc = 0')
const block = src.slice(at, src.indexOf('process.exit', at))
const calls = [...block.matchAll(/acceptanceRc \+= (\w+)\(/g)].map((x) => x[1])
const defined = calls.filter((f) => new RegExp(`function ${f}\\(`).test(src))
console.log(`summed: ${defined.join(', ')}`)
console.log(`RESULT stated_total=${stated} summed=${defined.length} mismatch=${stated !== defined.length ? 1 : 0}`)
