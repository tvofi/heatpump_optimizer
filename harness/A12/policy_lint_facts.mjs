// Harness (D5 C1/C2, A12): facts policy_lint.mjs's comments state about the tree and the code, executed.
//   node $OUT/harness/A12/policy_lint_facts.mjs --root .
// Keys: (1) header usage lines `//   node <path>`: <path> must be a tracked file (git ls-files);
// (2) the comment's "exactly <N> extensionless tracked files" vs git ls-files entries whose basename has no dot;
// (3) the comment's "teaches <N> BLOCK CLASSES" vs policy_lint.mjs's exported blockClasses() run on the tree.
// RESULT usage_dead = usage lines naming an untracked program; extensionless_stated/actual; block_classes_stated/actual;
// RESULT false_claims = usage_dead + [extensionless mismatch] + [block-class mismatch].
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process'
const root = path.resolve(process.argv[process.argv.indexOf('--root') + 1] || '.')
const rel = 'tools/policy/policy_lint.mjs'
const src = fs.readFileSync(path.join(root, rel), 'utf8')
const tracked = new Set(execFileSync('git', ['ls-files'], { cwd: root, encoding: 'utf8', maxBuffer: 1 << 26 }).split('\n').filter(Boolean))
const W = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, sixteen: 16, 'twenty-seven': 27 }
const num = (s) => (/^\d+$/.test(s) ? +s : W[s.toLowerCase()])
let usageDead = 0
for (const l of src.split('\n').slice(0, 80)) {
  const m = l.match(/^\/\/\s+(?:\.\.\. \| )?node (\S+\.mjs)/)
  if (m && !tracked.has(m[1])) usageDead++
}
const ex = src.match(/The tree has exactly (\w+)\s*\n?\/\/\s*extensionless tracked files/)
const exStated = num(ex[1])
const exActual = [...tracked].filter((f) => !f.split('/').pop().includes('.')).length
const bc = src.match(/script also teaches (\S+) BLOCK CLASSES/)
const bcStated = num(bc[1])
const cwd = process.cwd(); process.chdir(root)
const m = await import(path.join(root, rel))
const bcActual = (m.blockClasses() || []).length
process.chdir(cwd)
console.log(`RESULT usage_dead=${usageDead}`)
console.log(`RESULT extensionless_stated=${exStated} extensionless_actual=${exActual}`)
console.log(`RESULT block_classes_stated=${bcStated} block_classes_actual=${bcActual}`)
console.log(`RESULT false_claims=${usageDead + (exStated !== exActual ? 1 : 0) + (bcStated !== bcActual ? 1 : 0)}`)
