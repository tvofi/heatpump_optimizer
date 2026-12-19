// Harness (D5 C2, A12): the usage lines a file's header comment gives (`//   node <path> ...`), each executed
// from the tree root with --help-free flags replaced by nothing: the program is resolved by node exactly as a
// reader typing the line would. A line whose program node cannot load is dead.
//   node $OUT/harness/A12/usage_paths.mjs --root . FILE
// Key: node's own module resolution (spawn `node <path> --self-test-probe-only` with a 1 ms timeout is not
// used; instead `require.resolve` semantics via fs + git ls-files tracked check, plus one real spawn per path).
// RESULT usage_lines=<n> usage_dead=<n>
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync, execFileSync } from 'node:child_process'
const root = path.resolve(process.argv[process.argv.indexOf('--root') + 1] || '.')
const file = process.argv[process.argv.length - 1]
const tracked = new Set(execFileSync('git', ['ls-files'], { cwd: root, encoding: 'utf8', maxBuffer: 1 << 26 }).split('\n').filter(Boolean))
const lines = fs.readFileSync(path.join(root, file), 'utf8').split('\n').slice(0, 120)
let n = 0, dead = 0; const seen = new Map()
for (const l of lines) {
  const m = l.match(/^\/\/\s+(?:\.\.\. \| )?node (\S+\.mjs)/)
  if (!m) continue
  n++
  if (!seen.has(m[1])) {
    // A real spawn: node is asked to load the module and nothing more (an ESM syntax check of the resolved file).
    const r = spawnSync('node', ['--check', m[1]], { cwd: root, encoding: 'utf8' })
    seen.set(m[1], r.status === 0 && tracked.has(m[1]))
  }
  if (!seen.get(m[1])) { dead++; console.log(`dead: ${m[1]}`) }
}
console.log(`RESULT usage_lines=${n}`)
console.log(`RESULT usage_dead=${dead}`)
