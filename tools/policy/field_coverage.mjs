// field_coverage.mjs -- every field a governance check's input carries is either
// READ by that check or IGNORED with a reason (round-9 class I3 barrier, from the
// root-cause seat's prototype at handoff/r9-rca-i3 844d14b7).
//
// THE SHAPE IT REFUSES. A governance check is demonstrated failing on the defect
// that motivated it, and so reads the fields that defect varied. The fields the
// policy asserts but no defect has varied yet are read by nothing, and the next
// audit round finds one: `--hooks` read the script and never the matcher
// (D11-s2-02), the per-file cap read lines and never bytes (D11-s2-01), the only
// reader of the live ruleset carried rule TYPES and never a rule's parameters,
// so `dismiss_stale_reviews_on_push` changed under decision 0008 step 3(d)
// unseen (D11-s1-01). Each fix added the one field its finding named.
//
// THE BOUNDED DIRECTION (decision 0003). The list of fields a check must read
// cannot be completed; the list of fields it may IGNORE can, because the fields
// are derived from the artifact itself. So: every leaf of the input is perturbed
// to a value that violates the property, and the real check is run on it. A
// leaf whose perturbation leaves the check green is BLIND unless IGNORE names it
// with a reason; an IGNORE entry that matches no leaf is DEAD. A field the
// artifact gains later (GitHub adds a ruleset parameter, settings.json gains a
// key) is enumerated on the next run without anyone listing it.
//
// NOT GREEN BY SKIPPING. The unperturbed input must be green (else nothing is
// measured); a check that skips, errors or exits outside {0,1} on a perturbation
// is a refusal, never a detection; a registration that enumerates zero leaves is
// a refusal. ONE exception, the ruleset arm's LOAD: the live object comes from
// the API, `policy-docs` runs this and is itself a required context, and an
// outage must not block every merge -- so an unreachable API prints the same
// UNCHECKED skip `required-contexts` prints and refuses nothing. Once loaded,
// the ruleset arm refuses like the others.
//
// THE CHECK SET IS DERIVED, NOT REGISTERED (tvofi's card C10). The set is
// policy_lint.mjs's CHECKS table, the programs codeowners_gap.py reports
// PINNED, carry_audit's owed-carry, and stamp.py's rule 4. Each entry of it is in DECLARED, naming the arm
// that covers its input or saying why it has none; an entry DECLARED lacks is
// REFUSED as unregistered, and a DECLARED key the set no longer yields is DEAD.
// So a new check is refused until someone says what it reads.
//
//   node tools/policy/field_coverage.mjs [--only hooks|ruleset|budgets|approvals|replay_cuts|registry|census]
//        [--ruleset-json FILE]   # the live ruleset object; without it `gh api`
//   node tools/policy/field_coverage.mjs --self-test
//
// exit 0: no BLIND, no DEAD, no refusal. exit 1 otherwise. exit 2: usage.

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { execFileSync, spawn, spawnSync } from 'node:child_process'
import { RULESET_VOLATILE, RULESET_TOKEN_HIDDEN, TOKEN_HIDDEN_SKIP_RE, unexpectedSkips, at, canon, locate } from './counts.mjs'
import { checkBudgets, sizes, policyBudgets, CHECKS } from './policy_lint.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')
const SENTINEL = '__field_coverage__'

// ---- generic ---------------------------------------------------------------

function leaves(v, p = []) {
  if (Array.isArray(v)) return v.length ? v.flatMap((x, i) => leaves(x, [...p, i])) : [p]
  if (v && typeof v === 'object') {
    const ks = Object.keys(v)
    return ks.length ? ks.flatMap((k) => leaves(v[k], [...p, k])) : [p]
  }
  return [p]
}
const show = (p) => p.map((k) => (typeof k === 'number' ? `[${k}]` : `.${k}`)).join('').replace(/^\./, '')
const pattern = (p) => show(p).replace(/\[\d+\]/g, '[*]')

function get(o, p) { return p.reduce((x, k) => x[k], o) }
// A value that breaks the property the field carries, chosen by type: a flipped
// boolean, a different number, a string no tool/context/path is called, an
// empty collection given a member (an empty `exclude` that gains one excludes).
function perturbed(obj, p) {
  const o = structuredClone(obj)
  const v = get(o, p)
  const set = (x) => { if (!p.length) return x; get(o, p.slice(0, -1))[p.at(-1)] = x; return o }
  if (typeof v === 'boolean') return set(!v)
  if (typeof v === 'number') return set(v + 1)
  if (typeof v === 'string') return set(SENTINEL)
  if (v === null) return set(SENTINEL)
  if (Array.isArray(v)) return set([SENTINEL])
  return set({ [SENTINEL]: SENTINEL })
}

// An IGNORE key without `*` names a field and everything under it.
function matches(glob, pat) {
  if (!glob.includes('*')) return pat === glob || pat.startsWith(glob + '.') || pat.startsWith(glob + '[')
  const re = new RegExp('^' + glob.replace(/\[\*\]/g, '\u0001').replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*\*/g, '\u0000').replace(/\*/g, '[^.\\[]*').replace(/\u0000/g, '.*').replace(/\u0001/g, '\\[\\*\\]') + '$')
  return re.test(pat)
}

function run(cmd, args, opts = {}) {
  return new Promise((resolve) => {
    const c = spawn(cmd, args, { cwd: ROOT, ...opts })
    let out = ''
    c.stdout.on('data', (d) => { out += d })
    c.stderr.on('data', (d) => { out += d })
    c.on('close', (code) => resolve({ code, out }))
  })
}

// ---- registrations ---------------------------------------------------------
//
// verdict(obj) -> 'red' | 'green' | 'skip:<why>' | 'error:<why>'

const HOOKS = {
  name: 'hooks',
  check: 'policy_lint.mjs --hooks',
  artifact: '.claude/settings.json',
  load: () => JSON.parse(fs.readFileSync(path.join(ROOT, '.claude/settings.json'), 'utf8')),
  ignore: {
    'permissions': 'tool permissions are not a hook; --hooks judges hooks and nothing else reads this key',
    'attribution': "the harness's commit and PR attribution text, not a hook (R10-FLY-NO-FOOTERS); --hooks judges hooks. What it hides is refused downstream whatever this key holds: ref_privacy.py's push guard and policy_lint.mjs's body contract",
  },
  async verdict(obj) {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'fc-hooks-'))
    const f = path.join(tmp, 'settings.json')
    fs.writeFileSync(f, JSON.stringify(obj, null, 2))
    const { code, out } = await run('node', [at('.claude/workflows/policy_lint.mjs'), '--hooks', path.relative(ROOT, f)])
    fs.rmSync(tmp, { recursive: true, force: true })
    if (code === 0) return 'green'
    if (code === 1) return 'red'
    return `error:exit ${code}: ${out.trim().split('\n').pop()}`
  },
}

// `counts.mjs:liveRequiredContexts` reads the live ruleset here
// and the only comparison is `requiredContextsDrift`, run here unmodified in a
// fresh process (the reader memoizes) with `gh` answered from the object under
// test. The branch view is derived from that object, as GitHub derives it.
const GH_STUB = `#!/usr/bin/env node
const fs = require('fs')
const rs = JSON.parse(fs.readFileSync(process.env.FC_RULESET, 'utf8'))
const fx = (JSON.parse(fs.readFileSync(process.env.FC_FIXTURE, 'utf8')).ruleset_objects) || {}
const rid = process.env.FC_RULE_ID
const p = (process.argv[3] || '').split('?', 1)[0]
if (/\\/rules\\/branches\\/main$/.test(p)) {
  process.stdout.write(JSON.stringify((rs.rules || []).map((r) => ({ ...r, ruleset_source_type: 'Repository', ruleset_source: rs.source, ruleset_id: rs.id }))))
} else if (/\\/rulesets$/.test(p)) {
  const list = [...Object.entries(fx).filter(([k]) => k !== rid).map(([, v]) => v), rs]
  process.stdout.write(JSON.stringify(list))
} else if (/\\/rulesets\\/[^/]+$/.test(p)) {
  const id = p.slice(p.lastIndexOf('/') + 1)
  process.stdout.write(JSON.stringify(id === String(rs.id) ? rs : (fx[id] || rs)))
} else { process.stderr.write('gh stub: ' + p); process.exit(1) }
`
const RULESET_PROBE = `
import { liveRequiredContexts, liveRequiredContextsWhy, requiredContextsDrift, at } from ${JSON.stringify(pathToFileURL(path.join(HERE, 'counts.mjs')).href)}
import fs from 'node:fs'
const rel = '.claude/workflows/fixtures/required-contexts.json'
const fixture = JSON.parse(fs.readFileSync(at(rel), 'utf8'))
const live = liveRequiredContexts()
const drift = live == null ? [] : requiredContextsDrift(rel, fixture, live)
process.stdout.write(JSON.stringify({ live: live != null, why: liveRequiredContextsWhy(), drift: drift.length }))
`
let rulesetSource = null
const RULESET = {
  name: 'ruleset',
  check: 'counts.mjs liveRequiredContexts + requiredContextsDrift (policy-docs: required-contexts)',
  artifact: 'the live main-protect-checks ruleset object',
  skipOnLoad: true,
  load: () => {
    const raw = rulesetSource ? fs.readFileSync(rulesetSource, 'utf8')
      : execFileSync('gh', ['api', `repos/${ruleRepo()}/rulesets/${ruleId()}`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })
    return JSON.parse(raw)
  },
  // What the comparison may ignore is the COMPARATOR's list, imported, never a
  // second copy (class I4).
  ignore: Object.fromEntries(RULESET_VOLATILE.map((k) => [k, 'GitHub rewrites it with no boundary change (RULESET_VOLATILE)'])),
  async verdict(obj) {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'fc-ruleset-'))
    fs.writeFileSync(path.join(tmp, 'ruleset.json'), JSON.stringify(obj))
    fs.writeFileSync(path.join(tmp, 'gh'), GH_STUB, { mode: 0o755 })
    fs.writeFileSync(path.join(tmp, 'probe.mjs'), RULESET_PROBE)
    const env = { ...process.env, PATH: `${tmp}:${process.env.PATH}`, FC_RULESET: path.join(tmp, 'ruleset.json'), FC_FIXTURE: at('tools/policy/fixtures/required-contexts.json'), FC_RULE_ID: String(ruleId()) }
    const { code, out } = await run('node', [path.join(tmp, 'probe.mjs')], { env })
    fs.rmSync(tmp, { recursive: true, force: true })
    if (code !== 0) return `error:probe exit ${code}: ${out.trim().split('\n').pop()}`
    // The comparator's skip lines print ahead of the probe's JSON, the last line.
    const r = JSON.parse(out.trim().split('\n').pop())
    if (!r.live) return `skip:${r.why}`
    return r.drift ? 'red' : 'green'
  },
}
// The budget-raise gate's owner-approval predicate (carry-1648, from F11.2):
// the input is one review as GitHub returns it, a healthy owner approval at the
// head; each field is perturbed and `approval()` must stop approving. The body
// is perturbed to a declaration the predicate exists to refuse, since any
// other string is a legitimate owner body.
const HEAD = 'a'.repeat(40)
const APPROVALS = {
  name: 'approvals',
  check: 'budget_raise_gate.py approval()',
  artifact: 'an owner approval at the head, in the GitHub review shape',
  load: () => ({ id: 1, node_id: 'PRR_x', user: { login: 'tvofi', id: 70032254, type: 'User', node_id: 'U_x', site_admin: false },
    body: '', state: 'APPROVED', html_url: 'https://github.com/x', pull_request_url: 'https://api.github.com/x',
    author_association: 'OWNER', _links: {}, submitted_at: '2026-09-27T00:00:00Z', commit_id: HEAD }),
  violate: { body: 'Approved on behalf of tvofi by the orchestrator (mandate)' },
  ignore: {
    id: 'the review id orders nothing; the API returns reviews in submission order',
    node_id: 'an opaque GraphQL id', 'user.node_id': 'an opaque GraphQL id', 'user.site_admin': 'GitHub staff flag, not an identity',
    html_url: 'a link', pull_request_url: 'a link', _links: 'links', submitted_at: 'order comes from the list, not the stamp',
    author_association: 'GitHub derives it from user, which is read',
  },
  async verdict(obj) {
    const code = `import json,sys,pathlib\nfor d in ('.claude/workflows','tools/policy'):\n    if pathlib.Path(d,'budget_raise_gate.py').is_file():\n        sys.path.insert(0,d); break\nimport budget_raise_gate as g\nok,_=g.approval([json.loads(sys.argv[1])],sys.argv[2])\nprint('green' if ok else 'red')`
    const { code: rc, out } = await run('python3', ['-I', '-c', code, JSON.stringify(obj), HEAD])
    return rc === 0 ? out.trim() : `error:exit ${rc}: ${out.trim().split('\n').pop()}`
  },
}

// The replay lane's declared level cut (tests/replay.py COST_CUTS,
// R10-HOTFIX-REPLAY-CLASS-CUT): the cut is the input of two checks, the
// projection the class budgets are derived through (`cycle_cost:class_rule`)
// and `cycle_cost:level_shift`, which accepts a class that has drawn nothing
// since a shift only while a declared cut explains it. Each field is perturbed
// on the committed draw table and the two must stop agreeing with the tree.
// The verdict calls the functions, not `controls()`, whose fixtures import
// Home Assistant's dependencies; `replay` itself imports under `-I`.
const REPLAY_CUTS = {
  name: 'replay_cuts',
  check: 'tests/replay.py level_shift_offenders + derive_cost_classes over cost_draws',
  artifact: 'the first cut of tests/replay.py COST_CUTS',
  load: () => {
    const got = spawnSync('python3', ['-I', '-c', "import json,sys\nsys.path[:0]=['tests','tests/hastub']\nimport replay\nprint(json.dumps(replay.COST_CUTS[0]))"], { cwd: ROOT, encoding: 'utf8' })
    if (got.status !== 0) throw new Error(`python3 exit ${got.status}: ${(got.stderr || '').trim().split('\n').pop()}`)
    return JSON.parse(got.stdout)
  },
  // Any non-empty text is evidence; the property is that evidence is stated.
  violate: { evidence: '' },
  ignore: {
    commit: 'names the cut for its reader; the projection reads factor and from, the shift reads from, fixture, metric, factor and evidence',
  },
  // The perturbed first cut replaces COST_CUTS[0] inside the module's full
  // tuple: the tables are derived under every cut, so a verdict over the first
  // alone reads red on any tree declaring a second synthetic one.
  // `prelude` runs after the import; the self-test doctors the module with it.
  async verdict(obj, prelude = '') {
    const code = `import json,sys\nsys.path[:0]=['tests','tests/hastub']\nimport replay as R\n${prelude}\ncuts=(json.loads(sys.argv[1]),)+tuple(R.COST_CUTS[1:])\nsyn='synthetic-dhw-only.json'\nraw=R.cost_draws(cuts=())\n_,off=R.level_shift_offenders(raw,R.cost_draw_created(),syn,cuts=cuts)\nkeyed=R.derive_cost_classes(R.cost_draws(cuts=cuts),syn)[1]\nprint('red' if off or keyed!=R.COST_CLASS_BUDGETS[syn] else 'green')`
    const { code: rc, out } = await run('python3', ['-I', '-c', code, JSON.stringify(obj)])
    return rc === 0 ? out.trim() : `error:exit ${rc}: ${out.trim().split('\n').pop()}`
  },
}

function ruleFixture() { return JSON.parse(fs.readFileSync(at('.claude/workflows/fixtures/required-contexts.json'), 'utf8')) }
function ruleRepo() { return ruleFixture().branch_endpoint.replace(/^repos\//, '').replace(/\/rules\/branches\/main$/, '') }
function ruleId() { return ruleFixture().rulesets[0] }

// The per-file cap's input is the row `sizes()` measures for a capped file. The
// fields are that row's keys, read off the real function; each is perturbed by
// changing the FILE so that only that measurement moves.
const widen = (raw) => raw.split('\n').map((l) => (l ? l + ' ' + 'x'.repeat(60) : l)).join('\n')
// Past the recorded line cap: a field is read only if growth past its cap reddens.
const addLine = (raw, cap) => raw + 'x\n'.repeat(Math.max(1, cap - (raw.match(/\n/g) || []).length + 1))
const BUDGETS = {
  name: 'budgets',
  check: 'policy_lint.mjs checkBudgets, per-file arm',
  artifact: 'the sizes() row of every capped policy file',
  // Row keys and how the file is edited so that key's value moves (addLine also moves bytes).
  edits: { lines: addLine, bytes: widen },
  ignore: {
    file: 'the row key itself, not a measurement',
    always: 'load class: the always_loaded_tokens aggregate reads it; a per-file cap is load-class-blind by design',
  },
}

async function budgetsRun(report) {
  const budget = policyBudgets()
  const BIG = 2 ** 52
  const files = Object.keys(budget.files).filter((f) => !f.startsWith('.claude/workflows/fixtures/'))
  const keys = Object.keys(sizes([files[0]])[0] || {})
  if (!keys.length || !files.length) { report.refused.push('budgets: enumerated no row keys or no capped file'); return }
  const tmpDir = fs.mkdtempSync(path.join(ROOT, '.fc-budgets-'))
  try {
    for (const key of keys) {
      if (key in BUDGETS.ignore) { report.ignored.push(`budgets ${key}: ${BUDGETS.ignore[key]}`); continue }
      const edit = BUDGETS.edits[key]
      if (!edit) { report.blind.push(`budgets row key \`${key}\`: no edit moves it and IGNORE does not name it`); continue }
      let blind = 0; let healthyRed = 0; let checked = 0
      for (const f of files) {
        const raw = fs.readFileSync(at(f), 'utf8')
        const rel = path.relative(ROOT, path.join(tmpDir, f.replace(/\//g, '__')))
        // Budget object: the real one, the file's own cap under the temp name,
        // every aggregate out of reach, so only the per-file arm can answer.
        const b = { ...budget, files: { [rel]: budget.files[f] }, always_loaded_tokens: BIG, corpus_tokens: BIG,
          roles: Object.fromEntries(Object.entries(budget.roles || {}).map(([k, v]) => [k, { ...v, cap: BIG }])) }
        if (budget.files_tokens) b.files_tokens = { [rel]: budget.files_tokens[f] }
        fs.writeFileSync(path.join(ROOT, rel), raw)
        if (checkBudgets([rel], b).some((x) => x.where === rel)) { healthyRed++; continue }
        const moved = edit(raw, budget.files[f])
        fs.writeFileSync(path.join(ROOT, rel), moved)
        const [r0] = sizes([f]); const [r1] = sizes([rel])
        // `bytes` must move alone (lines held); `lines` cannot move without
        // bytes, so for it only its own movement is required.
        const moved_ = keys.filter((k) => k !== 'file' && k !== 'always' && r0[k] !== r1[k])
        const ok = key === 'lines' ? moved_.includes('lines') : moved_.length === 1 && moved_[0] === key
        if (!ok) { report.refused.push(`budgets ${f}: the ${key} edit moved ${moved_.join(',') || 'nothing'}`); continue }
        checked++
        if (!checkBudgets([rel], b).some((x) => x.where === rel)) blind++
      }
      report.runs += files.length
      if (healthyRed) report.refused.push(`budgets ${key}: ${healthyRed} capped file(s) already red unperturbed`)
      if (blind) report.blind.push(`budgets row key \`${key}\`: ${blind} of ${files.length} capped files grow in ${key} with the per-file check green`)
      else if (checked === files.length) report.read.push(`budgets ${key}: ${checked} of ${files.length} capped files reddened`)
      else report.refused.push(`budgets ${key}: only ${checked} of ${files.length} capped files could be measured`)
    }
  } finally { fs.rmSync(tmpDir, { recursive: true, force: true }) }
}

async function jsonRun(reg, report) {
  let base
  try { base = reg.load() } catch (e) {
    const why = String(e.message).split('\n')[0]
    if (reg.skipOnLoad) { console.log(`  skip     ${reg.name}: cannot load ${reg.artifact} (${why}); its field coverage is UNCHECKED this run, not confirmed`); return }
    report.refused.push(`${reg.name}: cannot load ${reg.artifact}: ${why}`); return
  }
  const v0 = await reg.verdict(base)
  if (v0 !== 'green') { report.refused.push(`${reg.name}: ${reg.artifact}, unperturbed, is already ${v0}, so nothing is measured`); return }
  const ls = leaves(base).filter((p) => p.length)
  if (!ls.length) { report.refused.push(`${reg.name}: enumerated zero fields`); return }
  const globs = Object.keys(reg.ignore)
  for (const g of globs) if (!ls.some((p) => matches(g, pattern(p)))) report.dead.push(`${reg.name}: IGNORE \`${g}\` matches no field of ${reg.artifact}`)
  const pend = Object.keys(reg.pending || {})
  for (const g of pend) if (!ls.some((p) => matches(g, pattern(p)))) (report.pending ||= []).push(`${reg.name}: PENDING \`${g}\` awaits its field in ${reg.artifact}; strict (DEAD if absent) once the follow-up moves it to IGNORE`)
  globs.push(...pend)
  const todo = ls.filter((p) => !globs.some((g) => matches(g, pattern(p))))
  report.ignored.push(...ls.filter((p) => globs.some((g) => matches(g, pattern(p)))).map((p) => `${reg.name} ${show(p)}`))
  // A registration may name the value that breaks a field's property where a
  // sentinel of the right type does not (a review body that declares an agent).
  const perturb = (p) => {
    const v = reg.violate && reg.violate[pattern(p)]
    if (v === undefined) return perturbed(base, p)
    const o = structuredClone(base); get(o, p.slice(0, -1))[p.at(-1)] = v; return o
  }
  const results = await Promise.all(todo.map(async (p) => [p, await reg.verdict(perturb(p))]))
  report.runs += results.length + 1
  for (const [p, v] of results) {
    if (v === 'red') report.read.push(`${reg.name} ${show(p)}`)
    else if (v === 'green') report.blind.push(`${reg.name} \`${show(p)}\` = ${JSON.stringify(get(base, p))}: perturbed, ${reg.check} stays green`)
    else report.refused.push(`${reg.name} ${show(p)}: ${v} (a skip or an error is not a detection)`)
  }
}

// ---- the derived check set (tvofi's card C10) ------------------------------
//
// Each key is an entry the set yields; its value names the arm that covers the
// check's input, or `none` with the reason it has no arm here. A reason that
// names a structured input is a residual on the record, not a claim of cover.
const ARMS = ['hooks', 'ruleset', 'budgets', 'approvals']
const PROSE = 'reads policy prose, not a structured input'
const DECLARED = {
  'check citations': { none: PROSE },
  'check counts': { none: PROSE },
  'check no-gh': { none: PROSE },
  'check budgets': { arm: 'budgets' },
  'check orphan-caps': { none: 'reads the key set of policy_budgets.json files{} against the tree, no field of an entry' },
  'check index': { none: PROSE },
  'check duplicates': { none: PROSE },
  'check pr-body': { none: 'reads a pull-request body, prose; its head field is pr-contract\'s (F11.2)' },
  'check named-docs': { none: PROSE },
  'check citation-presence': { none: PROSE },
  'check coverage': { none: 'reads the tracked file list against POLICY_GLOBS, not a structured input' },
  'check provenance': { none: 'reads recorded_at of policy_known_bad.json; residual, no arm here' },
  'check ledger-growth': { none: 'reads the entries of policy_known_bad.json at the merge base and at head; driven in assertAcceptance, no arm here' },
  'check required-contexts': { arm: 'ruleset' },
  'check row-freeze': { none: 'reads the plan\'s delivery table and the rulings, prose' },
  'check decisions': { none: 'reads the decision records, prose; driven in assertAcceptance' },
  'check rule-binding': { none: 'reads rule frontmatter paths: against the tree; residual, no arm here' },
  'check record': { none: 'reads merge history, not a structured input' },
  'check render': { none: PROSE },
  'check stats': { none: 'a report; refuses nothing' },
  'check sunset': { none: PROSE },
  'pinned .claude/workflows/agreement.mjs': { none: 'the agreement lane; its corpora are live instances of registered concepts, not a check input field' },
  'pinned .claude/workflows/agreement_py.py': { none: 'the lane\'s Python readers, run under -I; no input field of its own' },
  'pinned .claude/workflows/brief_lint.mjs': { none: 'reads the wave rosters and carries; residual, no arm here' },
  'pinned .claude/workflows/check-wave-script.mjs': { none: 'drives the wave script\'s branches, code not data' },
  'pinned .claude/workflows/field_coverage.mjs': { none: 'this program; its input is DECLARED and the arms above' },
  'pinned .claude/workflows/figure_lint.mjs': { none: 'reads a body\'s figures, prose' },
  'pinned .claude/workflows/fragments_sync.mjs': { none: 'byte-compares fragments, no field to skip' },
  'pinned .claude/workflows/policy_lint.mjs': { arm: 'hooks' },
  'pinned .claude/workflows/render_md.mjs': { none: PROSE },
  'pinned .claude/workflows/rules_sync.mjs': { none: 'byte-compares generated rules, no field to skip' },
  'pinned .claude/workflows/vendor/markdown-it.min.js': { none: 'a vendored parser, not a check' },
  'pinned tools/policy/dependabot_contract.mjs': { none: 'reads a Dependabot PR\'s author, commit list and changed paths against the base\'s .github/dependabot.yml; graded by policy_lint\'s acceptance fixture (one arm, one refusing control per clause) and entities.py\'s YAML census, no arm here' },
  'pinned tests/coverage_ratchet.py': { none: 'reads the coverage budget file; residual, no arm here' },
  'pinned tools/audit/preflight.sh': { none: 'runs other checks; no input of its own' },
  'pinned tools/audit/prepr.sh': { none: 'runs other checks over a body; no input of its own' },
  'pinned tools/audit/prepare_baseline.sh': { none: 'check-wave-script reads its ISOLATED_DIMS line as text; it grades no input here' },
  'pinned tools/pr/figure_block.py': { none: 'reads the figures a pull-request body states against the commands that produced them; graded by its own self-test, no arm here' },
  'pinned tools/audit/machinery_ratchet.py': { none: 'reads machinery_budgets.json through load_budgets(), which refuses a key it does not read and requires each it does (its --self-test pins both), and merge history; no arm here' },
  'pinned tools/audit/round6/D11/fix/codeowners_gap.py': { none: 'reads CODEOWNERS and workflows; residual (D11-s1-03), no arm here' },
  'pinned tools/audit/seat/gh_read.py': { none: 'the read rule gh_read_run.py imports: classifies gh stderr, grades no input field; its self_test, run inside record_row.py\'s, pins every classifier alternative from both sides' },
  'pinned tools/audit/seat/gh_read_run.py': { none: 'runs one gh read under gh_read\'s rule and passes its answer through unchanged; reads no input field of its own, graded by its --self-test' },
  'stamp rule 4': { none: 'reads commit parents and subjects; residual (D11-s1-02), no arm here' },
  'carry_audit owed-carry': { none: 'reads the prose of a body item (a carry index beside a not-done phrase), not a structured input; graded by carry_audit --self-test, whose rows fail under the arm\'s two mutants' },
}

function derivedSet(report) {
  const set = CHECKS.map((c) => `check ${c.name}`)
  const cg = spawnSync('python3', ['-I', locate('tools/audit/round6/D11/fix/codeowners_gap.py')], { cwd: ROOT, encoding: 'utf8' })
  const pinned = [...new Set((cg.stdout || '').split('\n').map((l) => /^#\s+PINNED (\S+)$/.exec(l)).filter(Boolean).map((m) => canon(m[1])))]
  if (cg.status !== 0 || !pinned.length) report.refused.push(`registry: codeowners_gap.py yielded no PINNED program (exit ${cg.status})`)
  set.push(...pinned.map((f) => `pinned ${f}`))
  const stamp = fs.readFileSync(path.join(ROOT, 'tools/release/stamp.py'), 'utf8')
  if (/^def rule4_problem\(/m.test(stamp)) set.push('stamp rule 4')
  else report.refused.push('registry: tools/release/stamp.py defines no rule4_problem, so rule 4 is not in the set')
  const audit = fs.readFileSync(path.join(ROOT, 'tools/audit/carry_audit.py'), 'utf8')
  if (/^OWED_CARRY = /m.test(audit)) set.push('carry_audit owed-carry')
  else report.refused.push('registry: tools/audit/carry_audit.py defines no OWED_CARRY, so its owed-carry arm is not in the set')
  return set
}

function registryRun(report) {
  const set = derivedSet(report)
  for (const k of set) {
    const d = DECLARED[k]
    if (!d) report.refused.push(`registry: \`${k}\` is unregistered: DECLARED names neither an arm for its input nor none`)
    else if (d.arm && !ARMS.includes(d.arm)) report.refused.push(`registry: \`${k}\` names arm \`${d.arm}\`, which does not exist`)
    else if (d.arm) report.read.push(`registry ${k}: arm ${d.arm}`)
    else if (typeof d.none === 'string' && d.none.trim()) report.none.push(`${k}: ${d.none}`)
    else report.refused.push(`registry: \`${k}\` declares neither an arm nor a reason`)
  }
  // A `pending` entry registers a check before the change that adds it to the
  // set lands, because CI grades a head with its base's copy of this program:
  // absent, it is printed and not DEAD; present, it is graded like any other.
  // Its follow-up drops the key, making the entry strict again.
  for (const k of Object.keys(DECLARED)) {
    if (set.includes(k)) continue
    if (typeof DECLARED[k].pending === 'string' && DECLARED[k].pending.trim()) (report.pending ||= []).push(`registry: DECLARED \`${k}\` awaits its check in the derived set (${DECLARED[k].pending})`)
    else report.dead.push(`registry: DECLARED \`${k}\` is no longer in the derived set`)
  }
}


// ---- the census arm (class N-silent-zero, round 9) --------------------------
// A count-printing instrument whose failure path prints the same number as its
// success path reads a clean zero over a set it never enumerated (D7-s3-02,
// D13-s1-01, D9-s2-71). Each registered census is run on a temporary copy of
// the tree, once as it is and once with ONE planted member of the thing it
// counts; its printed count must rise by exactly that one. A count that does not
// move is BLIND, and an instrument whose count line cannot be read is REFUSED,
// never a pass: the unreadable output is the silent zero itself.
// A count that moves is not yet a barrier: `gate` names the budget row that
// must refuse the planted member, and a census whose instrument stays green on
// that row is UNGATED. A printed count nobody gates rose 124 -> 152 across
// v6.7.14..v7.0.0 with the ratchet green (R10-N-structure-blind).
// `instrument` is the program the census runs (`argv` after python3, in the
// tree copy) and how that program's refusal on the `gate` row reads.
const STRUCTURE_PY = {
  argv: ['tests/structure.py'],
  refuses: (out, gate) => out.split('\n').some((l) => l.startsWith(`FAIL ${gate} `)),
}
// The ci-ratchet job's own reader and comparison over tests/ci_budgets.json,
// with the score vector restricted to one vector.measure job: ci_ratchet's
// archscore arm is the only gate on these rows, and on the card's .js (#2401).
const ciRatchet = (job) => ({
  argv: ['-c', [
    'import json, sys',
    "sys.path.insert(0, 'tests')",
    'import ci_ratchet as R',
    'table = json.loads(R.BUDGETS.read_text())',
    'problems = R.budget_problems(table)',
    "if problems: sys.exit('\\n'.join(problems))",
    `lines, grew = R.compare(table, R.archscore_metrics(only={${JSON.stringify(job)}}))`,
    "print('\\n'.join(lines))",
    'sys.exit(1 if grew else 0)',
  ].join('\n')],
  refuses: (out, gate) => out.split('\n').some((l) => l.startsWith(`  GREW  ${gate}: `)),
})
// The count ci_ratchet prints on a row, graded or not.
// No RegExp is built from the key: a row is read by comparing its key as a string.
const RATCHET_LINE = /^  (?:ok|GREW)\s+(\S+): (\d+) \(budget /
const ratchetRow = (key) => (out) => {
  for (const l of out.split('\n')) { const m = RATCHET_LINE.exec(l); if (m && m[1] === key) return m[2] }
  return undefined
}
const CENSUSES = [
  {
    name: 'structure.py dead_methods',
    gate: 'dead_methods',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\nclass _CensusPlant:\n    def _planted_dead_method(self):\n        return 1\n' },
    read: (out) => /^  dead_methods = (\d+)\b/m.exec(out)?.[1],
  },
  {
    name: 'structure.py dead_top_level_symbols',
    gate: 'dead_top_level_symbols',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\ndef _planted_dead_function():\n    return 1\n' },
    read: (out) => /^RESULT dead_top_level_symbols=(\d+)\b/m.exec(out)?.[1],
  },
  {
    // A live class whose as_dict only an untyped load reaches: other classes
    // define as_dict, so the census can keep it by name only.
    name: 'structure.py name_kept_members',
    gate: 'name_kept_members',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\nclass _CensusKept:\n    def as_dict(self):\n        return {}\n\n\n(lambda x: (x.as_dict(), _CensusKept))\n' },
    read: (out) => /^RESULT name_kept_members=(\d+)\b/m.exec(out)?.[1],
  },
  {
    // A package from-import the importing module never loads (R11 D7-s1-03).
    // Planted in a module that already imports from .const, so no new edge.
    // LIVENESS_ROW does not match this row's name, so the registry does not
    // demand this census; it is registered all the same.
    name: 'structure.py unloaded_package_imports',
    gate: 'unloaded_package_imports',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/away.py', add: '\n\nfrom .const import DOMAIN as _census_unused_package_import\n' },
    read: (out) => /^RESULT unloaded_package_imports=(\d+)\b/m.exec(out)?.[1],
  },
  {
    // The class is live, so only its constant is dead (R12 D7-k3-4).
    name: 'structure.py dead_class_constants',
    gate: 'dead_class_constants',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\nclass _CensusConstants:\n    _planted_dead_constant = 1\n\n\n(lambda: _CensusConstants)\n' },
    read: (out) => /^RESULT dead_class_constants=(\d+)\b/m.exec(out)?.[1],
  },
  {
    // The outer function is live, so only the nested one is dead (R12 D7-k1-12).
    name: 'structure.py dead_nested_functions',
    gate: 'dead_nested_functions',
    instrument: STRUCTURE_PY,
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\ndef _census_outer():\n    def _planted_dead_nested():\n        return 1\n    return 2\n\n\n(lambda: _census_outer)\n' },
    read: (out) => /^RESULT dead_nested_functions=(\d+)\b/m.exec(out)?.[1],
  },
  {
    // One unused top-level card function: no other token names it.
    name: 'archscore card_dead_definitions',
    gate: 'archscore.card_dead_definitions',
    instrument: ciRatchet('card'),
    plant: { file: 'custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js', add: '\n\nfunction _censusPlantedDeadCardFunction() {\n  return 1\n}\n' },
    read: ratchetRow('archscore.card_dead_definitions'),
  },
  {
    // structure.py's dead census re-pointed by vector.py at its flattened copy.
    name: 'archscore dead_members',
    gate: 'archscore.dead_members',
    instrument: ciRatchet('structure'),
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\ndef _planted_dead_function():\n    return 1\n' },
    read: ratchetRow('archscore.dead_members'),
  },
  {
    name: 'archscore public_unused',
    gate: 'archscore.public_unused',
    instrument: ciRatchet('public_unused'),
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\ndef census_planted_public():\n    return 1\n' },
    read: ratchetRow('archscore.public_unused'),
  },
  {
    name: 'archscore unread_private_globals',
    gate: 'archscore.unread_private_globals',
    instrument: ciRatchet('unread_private_globals'),
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\n_CENSUS_PLANTED_UNREAD = 1\n' },
    read: ratchetRow('archscore.unread_private_globals'),
  },
  {
    name: 'archscore unused_boundary_imports',
    gate: 'archscore.unused_boundary_imports',
    instrument: ciRatchet('layering'),
    plant: { file: 'custom_components/heatpump_optimizer/const.py', add: '\n\nfrom homeassistant.core import callback as _census_unused_import\n' },
    read: ratchetRow('archscore.unused_boundary_imports'),
  },
]
// Which rows must carry a census. A ratchet row counting definitions nothing
// reaches is a census whether or not one is registered: its key names the
// class, and a row the arm never plants is gated blind (the card's row before
// #2441). Each such row names a census here, or an exemption with its reason.
const LIVENESS_ROW = /dead|kept|unused|unread|orphan/
const CENSUS_TABLES = ['tests/structure_budgets.json', 'tests/ci_budgets.json']
const CENSUS_EXEMPT = {
  'archscore.family_orphan_overrides': 'counts ENTITY_FAMILY_OVERRIDES entries homing a key in a family of fewer than two, not unreached definitions; the append-only plant cannot reach it, since family_splits.overrides reads the first assignment only',
}
// CI grades with the base's copy of this file, so a liveness row and its census
// cannot land together: the census lands first with a `pending` reason, printed
// and not run until its row exists, and graded like any other from then on.
function censusRegistry(report, censuses = CENSUSES, rows = undefined) {
  rows ??= () => CENSUS_TABLES.flatMap((f) => Object.keys(JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'))))
  const all = new Set(rows())
  const waits = (c) => !all.has(c.gate) && typeof c.pending === 'string' && c.pending.trim() !== ''
  for (const c of censuses.filter(waits)) (report.pending ??= []).push(`census ${c.name}: no row ${c.gate} yet: ${c.pending}`)
  censuses = censuses.filter((c) => !waits(c))
  const gated = new Set(censuses.map((c) => c.gate))
  for (const k of [...all].filter((k) => LIVENESS_ROW.test(k)).sort()) {
    if (!gated.has(k) && !(k in CENSUS_EXEMPT)) report.refused.push(`census registry: row ${k} counts unreached definitions and no census plants it (register one in CENSUSES, or exempt it with a reason)`)
  }
  for (const g of gated) if (!all.has(g)) report.refused.push(`census registry: a census gates ${g}, which is no row of ${CENSUS_TABLES.join(' or ')}`)
  for (const k of Object.keys(CENSUS_EXEMPT)) if (!all.has(k)) report.dead.push(`census registry: CENSUS_EXEMPT \`${k}\` is no longer a row`)
  return censuses
}
// The copy of the tree the instruments run on: only what they read.
function censusTree() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'census-'))
  const noCache = { recursive: true, filter: (src) => !src.includes('__pycache__') }
  fs.mkdirSync(path.join(dir, 'tests'), { recursive: true })
  for (const f of ['structure.py', 'structure_budgets.json', 'seam_map.json', 'ci_ratchet.py', 'ci_budgets.json']) fs.copyFileSync(path.join(ROOT, 'tests', f), path.join(dir, 'tests', f))
  for (const d of ['custom_components/heatpump_optimizer', 'tools/audit/archscore']) fs.cpSync(path.join(ROOT, d), path.join(dir, d), noCache)
  return dir
}
// `{ n, gated }`: the printed count, and whether the run refused on the census's row.
// `plain` keeps an instrument's run on the unplanted tree, the same for every
// census that names it, so one more census costs one run and not two.
function censusCount(c, dir, plain = new Map()) {
  if (!c.instrument) return null
  const key = JSON.stringify(c.instrument.argv)
  const r = plain.get(key) ?? spawnSync('python3', c.instrument.argv, { cwd: dir, encoding: 'utf8' })
  plain.set(key, r)
  const out = `${r.stdout}\n${r.stderr}`
  const n = c.read(out)
  return n === undefined ? null : { n: Number(n), gated: r.status !== 0 && c.instrument.refuses(out, c.gate) }
}
function censusRun(report, censuses = CENSUSES, tree = censusTree, count = censusCount) {
  let dir = null
  const plain = new Map()
  try {
    dir = tree()
    for (const c of censuses) {
      if (typeof c.gate !== 'string' || !c.gate) { report.refused.push(`census ${c.name}: names no budget row (\`gate\`) that refuses a rise`); continue }
      const base = count(c, dir, plain)
      if (base === null) { report.refused.push(`census ${c.name}: its count line cannot be read at the unplanted tree`); continue }
      if (base.gated) { report.refused.push(`census ${c.name}: already refused on ${c.gate} unplanted, so nothing is measured`); continue }
      const f = path.join(dir, c.plant.file); const was = fs.readFileSync(f, 'utf8')
      fs.writeFileSync(f, was + c.plant.add)
      const planted = count(c, dir)
      fs.writeFileSync(f, was)
      if (planted === null) report.refused.push(`census ${c.name}: its count line cannot be read once a member is planted`)
      else if (planted.n !== base.n + 1) report.blind.push(`census ${c.name}: one planted member moved the count ${base.n} -> ${planted.n}, not by one`)
      else if (!planted.gated) report.blind.push(`census ${c.name}: UNGATED, ${base.n} -> ${planted.n} with one planted member and no refusal on ${c.gate}`)
      else report.read.push(`census ${c.name}: ${base.n} -> ${planted.n} with one planted member, refused on ${c.gate}`)
    }
  } finally { if (dir) fs.rmSync(dir, { recursive: true, force: true }) }
}

// The arms main() runs, in order; `--only` names one. The census arm is the
// registry pass and the planted runs together, so the self-test drives this
// entry (with a stub run) and an arm that drops the registry is seen.
const RUNS = {
  hooks: (report) => jsonRun(HOOKS, report),
  ruleset: (report) => jsonRun(RULESET, report),
  budgets: (report) => budgetsRun(report),
  approvals: (report) => jsonRun(APPROVALS, report),
  replay_cuts: (report) => jsonRun(REPLAY_CUTS, report),
  registry: (report) => registryRun(report),
  census: (report, { run = censusRun, censuses = CENSUSES, rows } = {}) => { run(report, censusRegistry(report, censuses, rows)) },
}

// --self-test: each verdict this program can return, driven on a synthetic
// registration and a doctored DECLARED, so that emptying a refusal is seen.
async function selfTest() {
  const bad = []
  const t = (name, ok) => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${name}`); if (!ok) bad.push(name) }
  const fresh = () => ({ read: [], blind: [], dead: [], refused: [], ignored: [], none: [], runs: 0 })
  // A check that reads `a` and not `b`: `b` is BLIND, and IGNORE on it clears it.
  const reg = (ignore, verdict) => ({ name: 'probe', check: 'probe', artifact: 'probe', load: () => ({ a: 1, b: 'x' }), ignore,
    verdict: verdict || (async (o) => (o.a === 1 ? 'green' : 'red')) })
  let r = fresh(); await jsonRun(reg({}), r)
  t('a field the check never reads is BLIND', r.blind.length === 1 && /`b`/.test(r.blind[0]) && r.read.length === 1)
  r = fresh(); await jsonRun(reg({ b: 'why' }), r)
  t('an IGNORE with a reason clears it', !r.blind.length && r.ignored.length === 1)
  r = fresh(); await jsonRun(reg({ c: 'why' }), r)
  t('an IGNORE matching no field is DEAD', r.dead.length === 1)
  const regP = (ignore, pending) => ({ ...reg(ignore), pending })
  r = fresh(); await jsonRun(regP({}, { c: 'later' }), r)
  t('a PENDING matching no field is printed, not DEAD, and clears nothing else', !r.dead.length && r.pending?.length === 1 && r.blind.length === 1)
  r = fresh(); await jsonRun(regP({}, { b: 'later' }), r)
  t('a PENDING matching a field clears it like an IGNORE', !r.dead.length && !r.blind.length && !r.pending?.length && r.ignored.length === 1)
  r = fresh(); await jsonRun(regP({ c: 'why' }, { b: 'later' }), r)
  t('an ordinary IGNORE beside a PENDING is still DEAD (the tolerance is not general)', r.dead.length === 1)
  r = fresh(); await jsonRun(reg({}, async () => 'red'), r)
  t('an input red before any perturbation is REFUSED', r.refused.length === 1 && !r.read.length)
  r = fresh(); await jsonRun(reg({}, async (o) => (o.a === 1 && o.b === 'x' ? 'green' : 'skip:down')), r)
  t('a skip on a perturbation is REFUSED, never a detection', r.refused.length === 2 && !r.read.length)
  r = fresh(); await jsonRun({ ...reg({}), load: () => { throw new Error('down') } }, r)
  t('a load failure is REFUSED', r.refused.length === 1)
  r = fresh(); await jsonRun({ ...reg({}), skipOnLoad: true, load: () => { throw new Error('down') } }, r)
  t('the ruleset arm\'s load failure is a printed skip, not a refusal', !r.refused.length && !r.read.length)
  // The #1721 hotfix review's two surviving mutants: (1) env-matrix's "nothing
  // skipped" row accepting any skip once the token-hidden line is present; (2)
  // the UNCHECKED pattern loosened past the one field a token cannot see.
  const hiddenLine = (f) => `  skip  required-contexts  ruleset 23698884 field \`${f}\` is absent from the live read (this token cannot see it); it is UNCHECKED this run, not confirmed`
  const other = '  skip  checkProvenance-pin  no origin/main to drive against'
  t('env-matrix\'s nothing-skipped row passes the token-hidden line alone', unexpectedSkips(hiddenLine('bypass_actors')).length === 0)
  t('and fails on a second, non-token skip line beside it', unexpectedSkips(`${hiddenLine('bypass_actors')}\n${other}`).length === 1)
  t('and fails on a lone non-token skip line', unexpectedSkips(other).length === 1)
  t('the UNCHECKED pattern matches every field the token cannot see', RULESET_TOKEN_HIDDEN.length > 0 && RULESET_TOKEN_HIDDEN.every((f) => TOKEN_HIDDEN_SKIP_RE.test(hiddenLine(f))))
  t('and refuses the same line for any other field (pinned to bypass_actors)', !TOKEN_HIDDEN_SKIP_RE.test(hiddenLine('dismiss_stale_reviews_on_push')) && !TOKEN_HIDDEN_SKIP_RE.test(hiddenLine('rules')))
  // The census arm, driven on a synthetic tree and counter so no real instrument runs.
  const synth = (counter, gate = 'probe_row') => { const rr = fresh(); censusRun(rr, [{ name: 'probe', gate, plant: { file: 'f.txt', add: 'x' }, read: () => '0' }], () => { const d = fs.mkdtempSync(path.join(os.tmpdir(), 'census-st-')); fs.writeFileSync(path.join(d, 'f.txt'), ''); return d }, counter); return rr }
  const len = (d) => fs.readFileSync(path.join(d, 'f.txt'), 'utf8').length
  const lenCount = (c, d) => ({ n: len(d), gated: len(d) > 0 })
  r = synth(lenCount)
  t('a census whose count rises by one for one planted member, refused on its row, is read', r.read.length === 1 && !r.blind.length && !r.refused.length)
  r = synth(() => ({ n: 0, gated: false }))
  t('a count that never moves is BLIND (the silent zero)', r.blind.length === 1)
  r = synth((c, d) => ({ n: len(d) * 2, gated: len(d) > 0 }))
  t('a count that moves by the wrong amount is BLIND', r.blind.length === 1)
  r = synth(() => null)
  t('a count line that cannot be read is REFUSED, never a pass', r.refused.length === 1)
  r = synth((c, d) => ({ n: len(d), gated: false }))
  t('a count that moves while its row never refuses is UNGATED, BLIND (R10-N-structure-blind)', r.blind.length === 1 && /UNGATED/.test(r.blind[0]) && !r.read.length)
  r = synth(lenCount, '')
  t('a census naming no gate row is REFUSED', r.refused.length === 1 && !r.read.length)
  r = synth(() => ({ n: 0, gated: true }))
  t('a census already refused unplanted is REFUSED, not read', r.refused.length === 1 && !r.read.length)
  t('every registered census names its gate row, its instrument, a reader and a plant', CENSUSES.every((c) => c.gate && c.instrument && typeof c.read === 'function' && c.plant?.file && c.plant?.add))
  t('a census with no instrument reads no count, so it is REFUSED', censusCount({ name: 'probe', gate: 'g', read: () => '0' }, os.tmpdir()) === null)
  {
    // A stand-in instrument whose count is the tree file's length: three censuses
    // share its unplanted run, and each planted run is its own.
    const src = "import os\nopen('runs','a').write('r')\nn=os.path.getsize('f.txt')\nprint('n=%d' % n)\nraise SystemExit(n > 0)"
    const c = (name, add) => ({ name, gate: 'g', instrument: { argv: ['-c', src], refuses: () => true }, plant: { file: 'f.txt', add }, read: (out) => /n=(\d+)/.exec(out)?.[1] })
    let runs = 0; const rr = fresh()
    const tree = () => { const d = fs.mkdtempSync(path.join(os.tmpdir(), 'census-st-')); fs.writeFileSync(path.join(d, 'f.txt'), ''); return d }
    censusRun(rr, [c('one', 'x'), c('two', 'y'), c('three', 'zz')], tree, (...a) => { const v = censusCount(...a); runs = fs.statSync(path.join(a[1], 'runs')).size; return v })
    t('censuses of one instrument share its unplanted run, and every planted run is its own', runs === 4 && rr.read.length === 2 && rr.blind.length === 1 && /three/.test(rr.blind[0]))
  }
  const ratchet = ciRatchet('card'); const row = ratchetRow('archscore.card_dead_definitions')
  t('the ci-ratchet reader refuses on its own row only', ratchet.refuses('  GREW  archscore.card_dead_definitions: 1 (budget 0)', 'archscore.card_dead_definitions') && !ratchet.refuses('  ok    archscore.card_dead_definitions: 0 (budget 0)', 'archscore.card_dead_definitions') && !ratchet.refuses('  GREW  archscore.card_dead_definitions_x: 1 (budget 0)', 'archscore.card_dead_definitions'))
  t('the ci-ratchet row reader reads its own row only', row('  ok    archscore.card_dead_definitions: 3 (budget 4)') === '3' && row('  GREW  archscore.card_dead_definitions: 5 (budget 4)') === '5' && row('  ok    archscore.card_dead_definitionsX: 3 (budget 4)') === undefined && row('  ?     archscore.card_dead_definitions: not derived this run') === undefined)
  const meta = ratchetRow('archscore.a\\d+'); const dotted = ratchetRow('archscore.a.b')
  t('a row key holding regex metacharacters or a backslash matches only literally', meta('  ok    archscore.a\\d+: 7 (budget 9)') === '7' && meta('  ok    archscore.a12: 7 (budget 9)') === undefined && meta('  ok    archscore.a\\dd: 7 (budget 9)') === undefined && dotted('  ok    archscore.aXb: 7 (budget 9)') === undefined && dotted('  ok    archscore.a.b: 7 (budget 9)') === '7')
  const registry = (rows, cs = [{ gate: 'dead_x' }]) => { const rr = fresh(); censusRegistry(rr, cs, () => rows); return rr }
  r = registry(['dead_x', 'recorded_at', 'archscore.family_orphan_overrides'])
  t('the census registry reads a liveness row its census gates', !r.refused.length && !r.dead.length)
  r = registry(['dead_x', 'archscore.unused_y', 'archscore.family_orphan_overrides'])
  t('a liveness row no census gates is REFUSED (the card row before #2441)', r.refused.length === 1 && /archscore\.unused_y/.test(r.refused[0]))
  r = registry(['other_row'])
  t('a census gating no row is REFUSED', r.refused.length === 1 && /dead_x/.test(r.refused[0]))
  const lone = ['dead_x', 'archscore.family_orphan_overrides']; const waiting = (pending) => [{ gate: 'dead_x' }, { name: 'later', gate: 'dead_later', pending }]
  r = registry(lone, waiting('its follow-up'))
  t('a pending census whose row does not exist is printed, not REFUSED', !r.refused.length && r.pending?.length === 1 && /dead_later/.test(r.pending[0]))
  r = registry(lone, waiting(' '))
  t('a pending with an empty reason is no tolerance: the census is REFUSED', r.refused.length === 1 && /dead_later/.test(r.refused[0]) && !r.pending)
  r = registry([...lone, 'dead_later'], waiting('its follow-up'))
  t('a pending census whose row exists gates it, and is not printed pending', !r.refused.length && !r.pending)
  r = registry(['dead_x'])
  t('an exemption naming no row is DEAD', r.dead.length === 1 && r.dead[0].includes('family_orphan_overrides'))
  {
    // main()'s census arm, driven with a stub run: the registry must refuse an
    // ungated liveness row there, and the planted runs must still be reached.
    const rr = fresh(); let ran = null
    RUNS.census(rr, { run: (rep, cs) => { ran = cs }, censuses: [], rows: () => ['archscore.dead_y', 'archscore.family_orphan_overrides'] })
    t("main's census arm runs the registry pass (an ungated row is REFUSED) and then the planted runs", rr.refused.length === 1 && /archscore\.dead_y/.test(rr.refused[0]) && Array.isArray(ran))
    const ranOn = (rows) => { let got; RUNS.census(fresh(), { run: (rep, cs) => { got = cs.map((c) => c.gate).join() }, censuses: waiting('its follow-up'), rows: () => rows }); return got }
    t('the planted runs skip a pending census only until its row exists', ranOn(lone) === 'dead_x' && ranOn([...lone, 'dead_later']) === 'dead_x,dead_later')
    t('main runs every arm --only can name, census among them', Object.keys(RUNS).join(',') === 'hooks,ruleset,budgets,approvals,replay_cuts,registry,census')
  }
  {
    // REPLAY_CUTS on a tree declaring a second synthetic cut, its tables
    // re-derived under every cut as a re-record leaves them: the unperturbed
    // first cut reads green, its evidence emptied reads red.
    const second = "R.COST_CUTS=R.COST_CUTS+({'commit':'probe','fixture':'synthetic-dhw-only.json','metric':'cpu_ratio','from':'2026-11-30T00:00:00Z','factor':1.5,'evidence':'probe'},)\nR.COST_CLASS_BUDGETS['synthetic-dhw-only.json']=R.derive_cost_classes(R.cost_draws(),'synthetic-dhw-only.json')[1]"
    const first = REPLAY_CUTS.load()
    t('replay_cuts: a second synthetic cut leaves the unperturbed first cut green', await REPLAY_CUTS.verdict(first, second) === 'green')
    t('replay_cuts: and its emptied evidence still red', await REPLAY_CUTS.verdict({ ...first, evidence: '' }, second) === 'red')
  }
  const saved = { ...DECLARED }
  try {
    delete DECLARED['check budgets']
    DECLARED['check no-such-check'] = { none: 'probe' }
    DECLARED['stamp rule 4'] = { arm: 'no-such-arm' }
    DECLARED['check pending-probe'] = { none: 'probe', pending: 'its follow-up' }
    DECLARED['check citations'] = { none: 'probe', pending: 'its follow-up' }
    r = fresh(); registryRun(r)
    t('a derived check DECLARED lacks is REFUSED as unregistered', r.refused.some((x) => /`check budgets` is unregistered/.test(x)))
    t('a DECLARED key the set does not yield is DEAD', r.dead.some((x) => /no-such-check/.test(x)))
    t('a DECLARED arm that does not exist is REFUSED', r.refused.some((x) => /no-such-arm/.test(x)))
    t('a pending DECLARED key the set does not yield is printed, not DEAD', !r.dead.some((x) => /pending-probe/.test(x)) && (r.pending || []).some((x) => /pending-probe/.test(x)))
    t('a pending DECLARED key the set yields is graded like any other, not printed pending', r.none.some((x) => /^check citations: probe$/.test(x)) && !(r.pending || []).some((x) => /`check citations`/.test(x)))
    DECLARED['check pending-probe'] = { none: 'probe', pending: ' ' }
    r = fresh(); registryRun(r)
    t('a pending with an empty reason is no tolerance: DEAD', r.dead.some((x) => /pending-probe/.test(x)))
  } finally {
    for (const k of Object.keys(DECLARED)) delete DECLARED[k]
    Object.assign(DECLARED, saved)
  }
  console.log(bad.length ? `FIELD COVERAGE SELF-TEST: ${bad.length} FAILED` : 'FIELD COVERAGE SELF-TEST ok')
  process.exit(bad.length ? 1 : 0)
}

async function main() {
  const argv = process.argv.slice(2)
  if (argv[0] === '--self-test') return selfTest()
  let only = null
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--only') only = argv[++i]
    else if (argv[i] === '--ruleset-json') rulesetSource = path.resolve(argv[++i])
    else { console.error(`usage: field_coverage.mjs [--only hooks|ruleset|budgets|approvals|replay_cuts|registry|census] [--ruleset-json FILE]`); process.exit(2) }
  }
  if (only && !(only in RUNS)) { console.error(`--only ${only}: no such arm`); process.exit(2) }
  const t0 = Date.now()
  const report = { read: [], blind: [], dead: [], refused: [], ignored: [], none: [], runs: 0 }
  for (const [name, arm] of Object.entries(RUNS)) if (!only || only === name) await arm(report)
  for (const x of report.read) console.log(`  read     ${x}`)
  for (const x of report.ignored) console.log(`  ignored  ${x}`)
  for (const x of report.none) console.log(`  none     ${x}`)
  for (const x of report.blind) console.log(`  BLIND    ${x}`)
  for (const x of report.pending || []) console.log(`  pending  ${x}`)
  for (const x of report.dead) console.log(`  DEAD     ${x}`)
  for (const x of report.refused) console.log(`  REFUSED  ${x}`)
  const bad = report.blind.length + report.dead.length + report.refused.length
  console.log(`RESULT read=${report.read.length} ignored=${report.ignored.length} declared_none=${report.none.length} blind=${report.blind.length} dead=${report.dead.length} refused=${report.refused.length} runs=${report.runs} seconds=${((Date.now() - t0) / 1000).toFixed(1)}`)
  console.log(bad ? 'FIELD COVERAGE REFUSED: a BLIND field, a DEAD entry or a REFUSED run above' : 'FIELD COVERAGE ok')
  process.exit(bad ? 1 : 0)
}

main()
