#!/usr/bin/env node
// Drives small-fix.js with stand-in agents, and trial.py on a small repository of its own. No model runs.
//   node dev/audit/harnesses/r13_workflow_trial/test_trial.mjs
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { execFileSync, spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
let bad = 0
const ok = (name, cond, seen) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${name}${cond ? '' : `: ${JSON.stringify(seen)}`}`); if (!cond) bad++ }

// ---- the header: a pure literal, first, naming every phase and model the body uses
const src = fs.readFileSync(path.join(HERE, 'small-fix.js'), 'utf8')
const head = /^export const meta = (\{[\s\S]*?\n\})\n/.exec(src)
ok('meta comes first', !!head, src.slice(0, 40))
const meta = new Function(`"use strict"; return (${head[1]})`)()
ok('meta is a literal: no call, template or spread', !/`|\.\.\.|\w\(/.test(head[1].replace(/'(?:[^'\\]|\\.)*'/g, "''")), head[1])
const titles = meta.phases.map((p) => p.title)
const used = [...src.matchAll(/phase\('(\w+)'\)|phase: '(\w+)'/g)].map((m) => m[1] ?? m[2])
ok('every phase used is declared', used.length === 6 && used.every((t) => titles.includes(t)), used)
ok('nothing a workflow lacks is used', !/Date\.now|Math\.random|new Date|require\(|import |process\.|setTimeout/.test(src.replace(/\/\/.*$/gm, '')), 0)

// ---- the body, with stand-ins
const Async = Object.getPrototypeOf(async () => {}).constructor
const body = new Async('args', 'agent', 'phase', 'log', 'budget', src.replace('export const meta', 'const meta'))
const fnv = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(s)) h = Math.imul(h ^ b, 0x01000193) >>> 0; return h.toString(16).padStart(8, '0') }
const B = 'b'.repeat(40), H = (n) => String(n).repeat(40)
const ARGS = { id: 'x-1', tool_dir: '/t', repo: '/r', base: B, started: 1 }
const line = (round, h, failures = [], over = {}) => {
  const t = JSON.stringify({ id: 'x-1', base: B, head: h, round, ok: !failures.length, at: 2, seconds: 3, gate: { mode: 'SCOPED', ran: [], left_to_ci: [] }, failures, ...over })
  return { line: `TRIAL-CHECK ${fnv(t)} ${t}` }
}
const red = [{ check: 'test-at-head', detail: 'rc=1' }]
const rev = (h, verdict = 'merge', findings = []) => ({ verdict, head: h, own_mutant: { where: 'f:1', change: 'x', killed: true }, findings })
const block = [{ where: 'f:2', what: 'SECRET-OF-REVIEWER', blocks: true }]
const done = { status: 'committed' }
const drive = async (answers, args = ARGS) => {
  const calls = []
  const agent = async (prompt, opts) => {
    calls.push({ prompt, ...opts })
    const next = answers.shift()
    if (next === undefined) throw new Error('the script asked for more than the stand-ins hold')
    if (next instanceof Error) throw next
    return next
  }
  const out = await body(args, agent, () => {}, () => {}, { total: null, spent: () => calls.length * 10, remaining: () => Infinity })
  return { out, calls, left: answers.length, order: calls.map((c) => c.label.split(' ')[0]).join(' ') }
}
let r = await drive([done, line(0, H(1)), rev(H(1), 'merge', [{ where: 'f:3', what: 'a note', blocks: false }])])
ok('straight through: REVIEWED with three agents', r.out.status === 'REVIEWED' && r.out.head === H(1) && r.out.agents === 3 && r.out.repair_rounds === 0 && r.out.notes.length === 1 && r.out.output_tokens === 30, r.out)
ok('every call names its model and a schema', r.calls.every((c) => c.model && c.schema && c.phase), r.calls.map((c) => c.model))
ok('the models are fixer sonnet, check haiku, reviewer opus', r.calls.map((c) => c.model).join() === 'sonnet,haiku,opus', 0)

r = await drive([done, line(0, H(1), red), done, line(1, H(2)), rev(H(2))])
ok('a red check goes back to a fixer, no reviewer is spent', r.out.status === 'REVIEWED' && r.order === 'fix check fix check review' && r.out.repair_rounds === 1 && r.calls[2].prompt.includes('test-at-head'), r.order)

r = await drive([{ status: 'committed', question: 'FIXER-REASONING' }, line(0, H(1)), rev(H(1), 'blocked', block), done, line(1, H(2)), rev(H(2))])
ok('a block goes back to a fixer', r.out.status === 'REVIEWED' && r.calls[3].prompt.includes('SECRET-OF-REVIEWER'), r.out)
ok('no reviewer or check is shown what a fixer or an earlier reviewer said', r.calls.filter((c) => !c.label.startsWith('fix')).every((c) => !/FIXER-REASONING|SECRET-OF-REVIEWER/.test(c.prompt)), 0)

r = await drive([0, 1, 2].flatMap((n) => [done, line(n, H(n + 1)), rev(H(n + 1), 'blocked', block)]))
ok('two repairs and no more: NOT-REVIEWED at nine agents', r.out.status === 'NOT-REVIEWED' && r.out.agents === 9 && r.out.open.length === 1 && !('head' in r.out), r.out)

r = await drive([null, null])
ok('a fixer that returns nothing twice: NO-RESULT', r.out.status === 'NO-RESULT' && r.out.stage === 'fixer' && r.out.agents === 2, r.out)
r = await drive([new Error('api'), done, line(0, H(1)), rev(H(1))])
ok('an error is asked again once', r.out.status === 'REVIEWED' && r.out.repeats === 1, r.out)
r = await drive([{ status: 'blocked', question: 'which file?' }])
ok('a fixer with a question stops the run', r.out.status === 'BLOCKED' && r.out.question === 'which file?' && r.out.agents === 1, r.out)

const forged = { line: line(0, H(1), red).line.replace('"ok":false', '"ok":true') }
r = await drive([done, forged, { line: 'all green' }])
ok('a check line that was altered or made up is no result', r.out.status === 'NO-RESULT' && r.out.stage === 'check', r.out)
r = await drive([done, line(1, H(1)), line(0, H(1), [], { base: H(9) })])
ok('a line of another round or base is no result', r.out.status === 'NO-RESULT', r.out)
r = await drive([done, line(0, B, [{ check: 'commit', detail: '' }])])
ok('no new commit: NO-PROGRESS', r.out.status === 'NO-PROGRESS', r.out)

r = await drive([done, line(0, H(1)), null, null])
ok('a silent reviewer is never a merge', r.out.status === 'NO-RESULT' && r.out.stage === 'reviewer', r.out)
r = await drive([done, line(0, H(1)), rev(H(7)), rev(H(1), 'blocked', [])])
ok('a verdict on another head, or a block without a reason, is no result', r.out.status === 'NO-RESULT', r.out)
r = await drive([done, line(0, H(1)), rev(H(1), 'merge', block), done, line(1, H(2)), rev(H(2))])
ok('merge beside a blocking finding counts as blocked', r.order === 'fix check review fix check review' && r.out.status === 'REVIEWED', r.order)

r = await drive([null, done, line(0, H(1)), rev(H(1), 'blocked', block), done, line(1, H(2)), rev(H(2), 'blocked', block), done, line(2, H(3)), rev(H(3))])
ok('a repeat is taken from the nine: AGENT-CAP', r.out.status === 'AGENT-CAP' && r.out.agents === 9 && r.left === 1, r.out)

for (const [name, over] of [['id', { id: 'x; rm' }], ['relative path', { repo: 'r' }], ['quoted path', { tool_dir: "/t'$(x)" }], ['short base', { base: 'abc' }], ['reviewer below fixer', { fixer_model: 'opus', reviewer_model: 'sonnet' }]]) {
  let threw = false
  try { await drive([], { ...ARGS, ...over }) } catch (e) { threw = /args|model/.test(e.message) }
  ok(`refused before any agent: ${name}`, threw, over)
}

// ---- pairs.json
const pairs = JSON.parse(fs.readFileSync(path.join(HERE, 'pairs.json'), 'utf8')).pairs
const all = pairs.flatMap((p) => [p.workflow, p.today])
ok('every change has its fields, an id of its own and a mutant inside its files', all.every((c) => c.id && c.title && c.issue && c.defect && c.test && (c.mutant ? c.mutant.old !== c.mutant.new && c.files.includes(c.mutant.file) : c.test.includes('{trial} greps'))) && new Set(all.map((c) => c.id)).size === all.length, all.map((c) => c.id))
ok('the two changes of a pair are of one kind: both with a mutant or both without', pairs.every((p) => !p.workflow.mutant === !p.today.mutant), 0)

// ---- trial.py on a repository of its own
const top = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'trialtest')))
try {
  const repo = path.join(top, 'repo'), tdir = path.join(top, 'tool')
  const sh = (cwd, ...c) => execFileSync(c[0], c.slice(1), { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim()
  const put = (dir, f, t) => { fs.mkdirSync(path.dirname(path.join(dir, f)), { recursive: true }); fs.writeFileSync(path.join(dir, f), t) }
  fs.mkdirSync(repo); fs.mkdirSync(tdir)
  fs.copyFileSync(path.join(HERE, 'trial.py'), path.join(tdir, 'trial.py'))
  put(tdir, 'pairs.json', JSON.stringify({ pairs: [{ workflow: { id: 'one', title: 't', issue: 1, defect: 'd', files: ['tool.py'], test: 'python3 tool.py', mutant: { file: 'tool.py', old: 'return n < 0', new: 'return False' } }, today: { id: 'two', title: 't', issue: 1, defect: 'd', files: ['many.sh'], test: 'python3 {trial} greps 1 bash many.sh' } }] }))
  put(repo, 'many.sh', 'git grep -q refuses; git grep -q refuses; echo said\n')
  put(repo, 'tool.py', 'def refuses(n):\n    return n < 0\n\nassert not refuses(1)\n')
  put(repo, 'tests/structure.py', '')
  put(repo, 'tests/closure.py', 'import os, sys\nd = sys.argv[sys.argv.index("--workdir") + 1]\nopen(os.path.join(d, "scope.txt"), "w").write("MODE: SCOPED -- 1\\n")\nopen(os.path.join(d, "scope.run"), "w").write("tests/a.py\\ntests/stress.py\\n")\n')
  put(repo, 'tests/a.py', ''); put(repo, 'tests/stress.py', 'raise SystemExit(1)\n')
  sh(top, 'git', 'init', '-q', '--bare', 'origin.git'); sh(repo, 'git', 'init', '-q')
  sh(repo, 'git', 'remote', 'add', 'origin', path.join(top, 'origin.git'))
  for (const k of ['AUTHOR_NAME', 'AUTHOR_EMAIL', 'COMMITTER_NAME', 'COMMITTER_EMAIL']) delete process.env[`GIT_${k}`]
  const commit = (dir, m, ...id) => { sh(dir, 'git', 'add', '-A'); sh(dir, 'git', ...id, 'commit', '-qm', m); return sh(dir, 'git', 'rev-parse', 'HEAD') }
  const base = commit(repo, 'base', '-c', 'user.name=t', '-c', 'user.email=t@e')
  let id = 'one'
  const T = (verb, ...rest) => spawnSync('python3', [path.join(tdir, 'trial.py'), verb, id, '--repo', repo, '--base', base, ...rest], { encoding: 'utf8' })
  const check = (...rest) => { const p = T('check', ...rest); const m = /TRIAL-CHECK (\w+) (.*)/.exec(p.stdout); if (!m) return { p }; return { ...JSON.parse(m[2]), sealed: fnv(m[2]) === m[1] } }
  const names = (c) => (c.failures ?? [{ check: 'no line' }]).map((f) => f.check).join()

  ok('plant: the defect is live at the base', T('plant').status === 0, T('plant').stdout)
  const tree = T('setup').stdout.trim()
  ok('setup twice finds the same tree', T('setup').stdout.trim() === tree && fs.existsSync(tree), tree)
  let c = check()
  ok('nothing committed is refused, and the seal agrees with the script\'s sum', names(c) === 'commit' && c.sealed, c)
  const good = fs.readFileSync(path.join(tree, 'tool.py'), 'utf8')
  put(tree, 'tool.py', good + '# more\n'); commit(tree, 'a change that kills nothing')
  c = check('--push')
  ok('a change that leaves the mutant alive is refused and not pushed', names(c) === 'mutant-at-head' && sh(repo, 'git', 'ls-remote', 'origin') === '', c)
  put(tree, 'tool.py', good + 'if not refuses(-1):\n    raise ValueError("boom")\n'); commit(tree, 'a crash')
  c = check()
  ok('a crash is not a named check', names(c) === 'mutant-at-head' && /crash/.test(c.failures[0].detail), c)
  put(tree, 'tool.py', good + 'assert refuses(-1), "a negative number is refused"\n'); const h = commit(tree, 'a control')
  c = check('--push', '--round', '1')
  ok('the sound change passes, stress.py is left to CI, and the branch is pushed', c.ok && c.head === h && c.round === 1 && c.gate.left_to_ci.join() === 'tests/stress.py' && c.gate.ran.length === 2 && sh(repo, 'git', 'ls-remote', 'origin').startsWith(h), c)
  const rt = T('review-tree', '--head', h).stdout.trim()
  put(rt, 'tool.py', 'broken'); T('review-tree', '--head', h)
  ok('the reviewer\'s tree is another one, at the head, clean again when asked for again', rt !== tree && sh(rt, 'git', 'status', '--porcelain') === '' && sh(rt, 'git', 'rev-parse', 'HEAD') === h, rt)
  put(tree, 'tests/a.py', 'raise SystemExit(1)\n'); put(tree, 'new.py', '# /ro' + 'ot/x\n'); commit(tree, 'subject\n\nreasoning', '-c', 'user.name=other', '-c', 'author.name=other'); put(tree, 'left.txt', '')
  c = check('--push')
  ok('other files, a new file, a box path, a body, an identity, a dirty tree and a red scoped script are each named', ['clean-tree', 'files', 'box-path', 'message', 'identity', 'tests/a.py'].every((k) => names(c).split(',').includes(k)) && names(c).split(',').filter((k) => k === 'files').length === 2, c)
  ok('and the published branch has not moved', sh(repo, 'git', 'ls-remote', 'origin').startsWith(h), 0)
  id = 'two'
  ok('plant: too many searches at the base', T('plant').status === 0, T('plant').stdout)
  const two = T('setup').stdout.trim()
  put(two, 'many.sh', 'git grep -q refuses; echo else\n'); commit(two, 'fewer searches, another answer')
  c = check()
  ok('fewer searches with another output are refused', names(c) === 'same-output', c)
  put(two, 'many.sh', 'git grep -q refuses; echo said\n'); commit(two, 'fewer searches')
  c = check()
  ok('fewer searches with the same output pass', c.ok, c)
  ok('no arm leaves a work tree behind', sh(repo, 'git', 'worktree', 'list').split('\n').length === 4, sh(repo, 'git', 'worktree', 'list'))
} finally { fs.rmSync(top, { recursive: true, force: true }) }

console.log(bad ? `RESULT trial_test_failures=${bad}` : 'RESULT trial_test_failures=0')
process.exit(bad ? 1 : 0)
