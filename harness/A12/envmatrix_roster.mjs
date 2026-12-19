// Harness (D5 C1, A12): policy_lint_envmatrix.mjs's comment states how many outcomes the matrix declares;
// DECLARED_ROWS is evaluated from the file's own source and its length compared.
//   node $OUT/harness/A12/envmatrix_roster.mjs --root .
// Key: the number word in "the <N> outcomes this matrix declares" vs DECLARED_ROWS.length (evaluated).
// RESULT stated=<n> declared=<n> mismatch=<0|1>
import fs from 'node:fs'; import path from 'node:path'
const root = process.argv[process.argv.indexOf('--root') + 1] || '.'
const src = fs.readFileSync(path.join(root, 'tools/policy/policy_lint_envmatrix.mjs'), 'utf8')
const W = { ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17 }
const m = src.match(/\/\/ (\w+) outcomes this matrix declares/) || src.match(/the\s*\n?\/\/\s*(\w+) outcomes this matrix declares/)
const stated = W[m[1].toLowerCase()] ?? +m[1]
const i = src.indexOf('const DECLARED_ROWS = [')
const j = src.indexOf('\n]\n', i)
const rows = eval(src.slice(i + 'const DECLARED_ROWS = '.length, j + 2))
console.log(`RESULT stated=${stated} declared=${rows.length} mismatch=${stated !== rows.length ? 1 : 0}`)
