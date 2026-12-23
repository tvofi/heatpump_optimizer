// Reviewer-built. usage: node since_ref.mjs <envmatrix source> <clone> <label>
// Runs the since-ref block of the given policy_lint_envmatrix.mjs verbatim over an already built clone.
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync } from 'node:child_process'
const [src, dir, label] = [fs.readFileSync(process.argv[2], 'utf8'), process.argv[3], process.argv[4]]
const a = src.indexOf("if (badref.error) add('since-ref / built'"), b = src.indexOf('\n}\n', src.indexOf('const okRef')) + 2
const sh = (cmd, args, o) => { const r = spawnSync(cmd, args, { encoding: 'utf8', ...o }); return { rc: r.status, out: (r.stdout || '') + (r.stderr || '') } }
const program = (d, n) => path.join(d, 'tools/policy', n)
const BAD_REF = 'refs/heads/no-such-ref-for-the-review'
const why = (o) => (o.match(/^.*(?:ERROR|RECORD:|refuse).*$/m) || [''])[0].trim().slice(0, 200)
const add = (n, ok, d) => console.log(`RESULT ${label}: ${ok ? 'ok  ' : 'FAIL'} ${n}${ok ? '' : ' -- ' + d}`)
new Function('badref', 'add', 'sh', 'program', 'BAD_REF', 'why', 'process', src.slice(a, b))({ dir }, add, sh, program, BAD_REF, why, process)
