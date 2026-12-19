// Harness (D5 C1, A12): fragments_sync.mjs's header states how many web-*.js scripts carry the shared block;
// the program itself is run and its own count of compared scripts read from its verdict line.
//   node $OUT/harness/A12/fragments_copies.mjs --root .
// Key: number words before "web-*.js" in the header comment vs "across N script(s)" printed by
// `node tools/policy/fragments_sync.mjs` at the tree root.
// RESULT stated_mentions=<n> actual=<n> false_mentions=<n>
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process'
const root = path.resolve(process.argv[process.argv.indexOf('--root') + 1] || '.')
const src = fs.readFileSync(path.join(root, 'tools/policy/fragments_sync.mjs'), 'utf8')
const header = src.split('\n').filter((l) => l.startsWith('//')).slice(0, 25).join(' ')
const W = { three: 3, four: 4, five: 5, six: 6 }
const stated = [...header.matchAll(/\b(three|four|five|six) `?web-\*\.js/g)].map((m) => W[m[1]])
const out = execFileSync('node', ['tools/policy/fragments_sync.mjs'], { cwd: root, encoding: 'utf8' })
const actual = +out.match(/across (\d+) script\(s\)/)[1]
console.log(out.trim().split('\n').pop().slice(0, 160))
console.log(`RESULT stated_mentions=${stated.length} actual=${actual} false_mentions=${stated.filter((n) => n !== actual).length}`)
