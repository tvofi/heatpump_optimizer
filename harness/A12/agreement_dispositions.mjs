// Harness (D5 C1, A12): the disposition kinds agreement.mjs's comments enumerate for SHARED_GRAMMARS,
// against the kinds its discovery arm accepts and the kinds its registry uses.
//   node $OUT/harness/A12/agreement_dispositions.mjs --root .
// Key: the comment at the SHARED_GRAMMARS declaration (backticked `<kind>:` spans) vs (a) the kinds the
// discovery arm's own regex accepts, executed on each registry value, and (b) SHARED_GRAMMARS' values.
// RESULT unnamed_kinds = accepted kinds the comment does not name; entries_of_unnamed_kinds = registry entries using them.
import fs from 'node:fs'; import path from 'node:path'
const root = process.argv[process.argv.indexOf('--root') + 1] || '.'
const src = fs.readFileSync(path.join(root, 'tools/policy/agreement.mjs'), 'utf8')
const lines = src.split('\n')
const decl = lines.findIndex((l) => l.startsWith('const SHARED_GRAMMARS = {'))
let i = decl - 1; const block = []
while (i >= 0 && lines[i].startsWith('//')) block.unshift(lines[i--])
const named = new Set([...block.join(' ').matchAll(/`([a-z-]+):/g)].map((m) => m[1]))
const acc = src.match(/if \(!\/\^\(([a-z|-]+)\):\\S\/\.test\(d\)\)/)
const accepted = acc[1].split('|')
const accRe = new RegExp(`^(${acc[1]}):\\S`)
const j = src.indexOf('\n}\n', src.indexOf('const SHARED_GRAMMARS = {'))
const reg = eval('(' + src.slice(src.indexOf('{', src.indexOf('const SHARED_GRAMMARS = {')), j + 2) + ')')
const vals = Object.values(reg)
const unnamed = accepted.filter((k) => !named.has(k))
const used = vals.filter((v) => accRe.test(v) && unnamed.some((k) => v.startsWith(k + ':'))).length
console.log(`comment names: ${[...named].join(', ')}; discovery accepts: ${accepted.join(', ')}; registry entries: ${vals.length}`)
console.log(`RESULT unnamed_kinds=${unnamed.length}`)
console.log(`RESULT entries_of_unnamed_kinds=${used}`)
