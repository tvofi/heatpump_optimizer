// Control-flow check for web-fix-wave.js.
//
// WHY THIS EXISTS. A resumability audit found that everything protecting the
// CODE in this repository is enforced. That is CI, closure.py, the orphan check, the
// ratchet, the claim files, stamp.py's refusals. Meanwhile everything protecting
// the RESUME is merely remembered. The reason: tests/closure.py lists `.claude/` as
// INERT and closure.py's merge check actively FAILS if an INERT file appears in
// a recorded closure. The gate contains a check that keeps this directory
// unchecked. So this runs by hand, and by hand is better than not at all:
//
//     node tools/policy/check-wave-script.mjs
//
// It stubs agent()/log()/phase()/parallel() and drives the real script body, so
// it exercises the branching rather than a copy of it. Run it after ANY edit to
// web-fix-wave.js. The Reconcile gate and the resume stages are the machinery
// a wave resume rests on. Both shipped once without ever having been run.
//
// It is now wired into CI, as the `wave-script` job in .github/workflows/
// governance.yml, on the tests/card_browser.mjs precedent. A never-scoped job
// drives it. It was the last file in that position running by hand only.

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { spawnSync } from 'node:child_process'
import { at, listDir } from './counts.mjs'

// Role contracts and dimension briefs (R9-RO-5). `listDir('tools/audit/briefs')`
// still sees them through the move map; this reads the directories they live in.
function briefListing() {
  const out = []
  for (const d of ['dev/governance/roles', 'dev/governance/dimensions']) {
    let names = []
    try { names = fs.readdirSync(at(d)) } catch { continue }
    for (const f of names) if (f.endsWith('.md')) out.push([f, at(`${d}/${f}`)])
  }
  return out.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0))
}

const here = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(here, '..', '..')
const STAY = path.join(ROOT, '.claude', 'workflows')
// A dimension id: D<n>, or DX0, the owner-only dimension the owner ruled
// outside D0..Dn. Every id pattern below is built from this one, so a pattern
// that admits D<n> and refuses DX0 cannot be written here by omission.
const DIM_ID = String.raw`D(?:\d+|X0)`
const isBriefFile = (f) => new RegExp(`^${DIM_ID}\\.md$`).test(f)
const quotedDims = (text) => [...(text ?? '').matchAll(new RegExp(`'(${DIM_ID}|[A-Z]\\d+)'`, 'g'))].map((m) => m[1])
const isFinderLabel = (l) => new RegExp(`^${DIM_ID}-s\\d+$`).test(l)
const isLensLabel = (l) => new RegExp(`^${DIM_ID}-\\d+/v\\d$`).test(l)
// A verifier's label, <dim>[#<k>]/<tail>; group 1 is the dimension.
const verifierLabelRe = (tail) => new RegExp(`^(${DIM_ID})(?:#\\d+)?/(?:${tail})$`)
const src = fs.readFileSync(path.join(STAY, 'web-fix-wave.js'), 'utf8')
// Drop the `export const meta = {...}` literal: it is ESM syntax, and the rest
// of the file is an async function body by construction.
const stripMeta = (s) => {
  const i = s.indexOf('export const meta')
  return s.slice(0, i) + s.slice(s.indexOf('\n}\n', i) + 3)
}
const body = stripMeta(src)

async function run({ groups, groupsFile, reconResult, agentImpl, script = body, log = () => {}, args }) {
  const calls = []
  const agent = async (prompt, opts) => {
    calls.push(opts?.label ?? '?')
    if (opts?.label?.startsWith('reconcile')) return reconResult
    return agentImpl ? agentImpl(prompt, opts) : null
  }
  const fn = new Function('agent', 'log', 'phase', 'parallel', 'args',
    `return (async () => { ${script} })()`)
  const out = await fn(agent, log, () => {},
    (thunks) => Promise.all(thunks.map((t) => t().catch(() => null))),
    args ?? { groups, groupsFile, repo: '/repo', fork: 'deadbeef', session: 'claude-web' })
  return { out, calls }
}

const G = (group, resume) => ({ group, issues: [1], brief: 'b', resume })
const OK = { provenance_ok: true, groups: [{ group: 'g', matches: true, observed: 'x' }], mismatches: [], summary: 'ok' }
let pass = 0, fail = 0
// JSON.stringify(undefined) is undefined, not a string, so `.slice` on it
// throws and kills the run at whichever assertion happened to be first. A
// harness that stops reporting halfway is worse than one that reports a FAIL.
// This is exactly how the control run for the verdict grammar died.
const J = (x) => JSON.stringify(x ?? null) ?? 'undefined'
const t = (n, c, d = '') => { c ? (pass++, console.log('  ok   ' + n)) : (fail++, console.log('  FAIL ' + n + ' ' + d)) }
// A block that throws reports as a failure, never as a truncated run. Every
// grouped assertion below runs inside it: without that the first unexpected
// throw ends the process and the remaining assertions are silently unreported,
// which is indistinguishable from their having passed.
const block = async (label, fn) => {
  try { await fn() } catch (e) { fail++; console.log(`  FAIL ${label} threw: ${e.message.slice(0, 120)}`) }
}
const throws = async (n, re, opts) => {
  try { await run(opts); t(n, false, 'did not throw') }
  catch (e) { t(n, re.test(e.message), e.message.slice(0, 90)) }
}

console.log('-- Provenance and the fail-closed Reconcile gate')
await throws('a wave refuses to run without a committed roster', /groupsFile is required/,
  { groups: [G('A')], reconResult: OK })
await throws('a roster that disagrees with origin stops the wave', /no longer matches origin/,
  { groups: [G('A')], groupsFile: 'r.json', reconResult: { provenance_ok: true, groups: [{ group: 'A', matches: false, observed: 'no PR' }], mismatches: ['A'], summary: 's' } })
await throws('a roster that is not the committed file stops the wave', /do not match the committed roster/,
  { groups: [G('A')], groupsFile: 'r.json', reconResult: { provenance_ok: false, groups: [], mismatches: [], summary: 'differs' } })
await throws('a reconciler that returns nothing stops the wave', /unverified roster/,
  { groups: [G('A')], groupsFile: 'r.json', reconResult: null })

console.log('-- Resume stages')
await block('group 1', async () => {
  const { out, calls } = await run({ groups: [G('A', { stage: 'done', merged_pr: 383, merge_sha: 'b0703f7' })], groupsFile: 'r.json', reconResult: OK })
  t('stage done reports merged and spends no agent', out.results[0].merged === true && out.results[0].pr === 383 && calls.filter((c) => !c.startsWith('reconcile')).length === 0, J(calls))
})
await block('group 2', async () => {
  const { calls } = await run({
    groups: [G('A', { stage: 'merge', pr: 385, head_sha: 'bf9bda6' })], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('merge') ? { merged: true, sha: 'm1' } : o.label.startsWith('main after') ? { green: true } : null })
  t('stage merge skips fixer AND reviewer', !calls.some((c) => c.startsWith('fix ') || c.startsWith('review ')) && calls.some((c) => c.startsWith('merge ')), J(calls))
})
await block('group 3', async () => {
  const { calls } = await run({
    groups: [G('A', { stage: 'review', pr: 384, head_sha: 'f1063e2' })], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('review') ? { verdict: 'blocked', comment: 'Fix review: blocked a227743 harness: measured with the fixer\'s harness' } : null })
  t('stage review skips the fixer only', !calls.some((c) => c.startsWith('fix ')) && calls.some((c) => c.startsWith('review ')), J(calls))
})
await block('group 4', async () => {
  const { out, calls } = await run({
    groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('fix') ? { pr: 'I ran out of budget', head_sha: 'abc' } : null })
  t('a fixer that returns prose in `pr` is refused, after one retry',
    out.results[0].pr === null && calls.filter((c) => c.startsWith('fix ')).length === 2, J(calls))
})

console.log('-- The stage vocabulary the rosters actually use')
await block('group 5', async () => {
  // The defect this pins: the script and the committed rosters had drifted into
  // two vocabularies sharing one word, so 29 of 84 groups reached the
  // fresh-fixer branch. This asserts every stage a roster carries is one the
  // script recognises -- measured from the rosters, never from a list here,
  // because a list here would drift the same way.
  const known = [...src.matchAll(/const KNOWN_STAGES = \[([^\]]*)\]/g)]
    .flatMap((m) => [...m[1].matchAll(/'([a-z-]+)'/g)].map((x) => x[1]))
  // AND THE POPULATION IS AN OPERAND TOO. `known.length > 0` guarded the list
  // read out of the script and left the side the ENVIRONMENT decides unguarded. The
  // rosters are discovered by scanning this directory, so "every stage is
  // recognised" is vacuously true over zero files. It prints the identical
  // verdict. Measured on this branch, which is what makes it live rather than
  // theoretical -- the archive deletes three of the seven rosters:
  //
  //   7 roster(s), 84 group(s)   (main)     ok  26 passed
  //   4 roster(s), 59 group(s)   (here)     ok  26 passed
  //   0 roster(s),  0 group(s)   (probe)    ok  26 passed
  //
  // A 30% drop in what a check covers must not be invisible in its own output,
  // so the counts are PRINTED as well as asserted. A floor catches the empty
  // case, and the numbers let a reader see a shrinking one.
  const rosters = listDir('.claude/workflows').filter((f) => /^wave-.*-groups\.json$/.test(f))
  const used = new Map()
  let groupsSeen = 0
  for (const f of rosters) {
    for (const g of JSON.parse(fs.readFileSync(at(`.claude/workflows/${f}`), 'utf8')).groups ?? []) {
      groupsSeen += 1
      const st = g.resume?.stage
      if (st) used.set(st, (used.get(st) ?? 0) + 1)
    }
  }
  const unknown = [...used.keys()].filter((st) => !known.includes(st))
  const atRisk = unknown.reduce((n, st) => n + used.get(st), 0)
  // `t` prints its detail only on FAILURE, so asserting the floor is not the
  // same as disclosing the population -- the first draft of this fix claimed
  // both and delivered one. The count goes to stdout unconditionally.
  console.log(`  scope  ${rosters.length} roster(s), ${groupsSeen} group(s), ${used.size} distinct stage(s)`)
  t('every resume.stage in every committed roster is one the wave script branches on',
    known.length > 0 && rosters.length > 0 && groupsSeen > 0 && unknown.length === 0,
    `rosters=${rosters.length} groups=${groupsSeen} known=[${known}] used=[${[...used.keys()]}] unknown=[${unknown}] at-risk=${atRisk}`)
})
await block('group 6', async () => {
  const { out, calls } = await run({ groups: [G('A', { stage: 'in-review', open_pr: 573, head_sha: 'a227743' })], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('review') ? { verdict: 'blocked', comment: 'Fix review: blocked a227743 harness: measured with the fixer\'s harness' } : null })
  t("stage in-review is the review stage, and reads the roster's own open_pr key",
    !calls.some((c) => c.startsWith('fix ')) && calls.some((c) => c.startsWith('review ')) &&
      out.results[0]?.pr === 573, J(calls) + ' pr=' + J(out.results[0]?.pr))
})
await block('group 7', async () => {
  const { out, calls } = await run({ groups: [G('A', { stage: 'pending' })], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('fix') ? { pr: 1, head_sha: 'h' } : o.label.startsWith('review') ? { verdict: 'merge', comment: 'Fix review: merge h' } : o.label.startsWith('merge') ? { merged: true, sha: 'm' } : { green: true } })
  t('stage pending starts a fixer, deliberately rather than by falling through',
    calls.some((c) => c.startsWith('fix ')), J(calls))
})
await block('group 8', async () => {
  const { out, calls } = await run({ groups: [G('A', { stage: 'blocked', note: '#457 stays open' })], groupsFile: 'r.json', reconResult: OK })
  t('stage blocked spends no agent and is recorded for the orchestrator',
    out.results[0].skipped === 'blocked' && !calls.some((c) => c.startsWith('fix ')), J(calls))
})
await block('group 8b', async () => {
  // One stage vocabulary (D13 class N-vocabulary-drift): the registry comparison
  // (STAGE_KIND against KNOWN_STAGES) lives in roster_lib.py's self-test; here only behaviour.
  const held = await run({ groups: [G('A', { stage: 'fixing', note: 'a fixer seat holds it' })], groupsFile: 'r.json', reconResult: OK })
  t('a registered stage naming live work (fixing) spends no agent and is held', held.out.results[0].skipped === 'fixing' && !held.calls.some((c) => c.startsWith('fix ')), J(held.calls))
  const fresh = await run({ groups: [G('A', { stage: 'not-started' })], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('fix') ? { pr: 1, head_sha: 'h' } : o.label.startsWith('review') ? { verdict: 'merge', comment: 'Fix review: merge h' } : o.label.startsWith('merge') ? { merged: true, sha: 'm' } : { green: true } })
  t('a registered stage before any work (not-started) starts a fixer', fresh.calls.some((c) => c.startsWith('fix ')), J(fresh.calls))
})
await throws('an unrecognised stage refuses instead of starting a fresh fixer', /is not one of/,
  { groups: [G('A', { stage: 'halfway' })], groupsFile: 'r.json', reconResult: OK })


console.log('-- The referent a keyed stage must carry, not only the stage word')
// THE DEFECT THIS PINS. The vocabulary check above asserts that every stage a
// roster carries is a word this script branches on. It says nothing about the
// KEY that branch then reads. At origin/main 8b2a2e9 the UX roster carried
// fourteen groups at `in-review` holding only `stage` and `note`. The
// review path reads `g.resume.pr ?? g.resume.open_pr` -- so a wave over that
// roster dispatches fourteen adversarial reviewers at PR `undefined`, from a
// worktree detached at head `undefined`. Nine more sat at `done` with no
// `merged_pr`/`merge_sha`, which the done path returns as a merge whose number
// and SHA are both undefined. The vocabulary check printed 37 passed, 0 failed
// throughout, because every one of those stage words was in KNOWN_STAGES.
//
// THE RULE, READ OFF web-fix-wave.js RATHER THAN INVENTED HERE. Since
// the #691 review, EXECUTED rather than only written down. A stage requires a
// key exactly where that script dereferences `g.resume.<key>` IN THAT STAGE'S
// OWN BRANCH, with no `??` fallback closing the chain, AND the value is a
// POINTER: a commit, a pull request or a head. Keys sharing one `??` chain are
// alternatives; separate chains are separate requirements. That is why
// review asks for `pr` OR `open_pr`, the two spellings the committed rosters
// use, and ALSO for `head_sha`.
//
// THE POINTER CLAUSE IS THE #691 REVIEW'S FIRST RESIDUAL, CLOSED HERE. The
// earlier wording ended at "hands the value to an agent or reports it as fact".
// That also covers `what` and `missing`. The fix branch's RESUMED prompt
// dereferences both bare and interpolates both into a prompt an agent is handed
// -- while STAGE_REFERENT.fix required neither. Rule and map could be read
// apart. The wording is tightened rather than the map widened, and the
// discriminant is the script's own: `pushed_sha` names a git object the RESUMED
// prompt tells a resuming fixer to re-attach to. It is the one `fix` key
// the Reconcile prompt checks against origin (`resume.stage is 'fix' but the
// branch tip differs from resume.pushed_sha`). `what` and `missing` name no
// object and origin holds no fact to reconcile them against; an absent one
// degrades a sentence. Requiring them would make this check the author of a
// prose convention rather than the reader of the script's. That is the same failure
// the stale-key guard below exists to prevent.
//
// AND THE TWO CANNOT DRIFT APART AGAIN, because the rule is now a predicate. The
// function `deriveReferents()` re-derives the whole map (rows, alternatives and the
// blocked exemption) from the branch source, and STAGE_REFERENT is asserted
// equal to it. Edit the map without the script, or the script without the map,
// and this goes red.
//
// The key `blocked` is EXEMPT, and the exemption is now DERIVED rather than asserted:
// its branch reads `g.resume.pr ?? g.resume.open_pr ?? null` and
// `g.resume.head_sha ?? null`, every chain closed by a fallback. So the rule
// yields an empty row for it and the script itself declares those keys
// optional. It spends no agent and dispatches nobody; requiring them would fail
// the one committed blocked group, whose roster is not defective. `pending` and
// a missing stage normalise to null, match no branch and read no key at all.
const STAGE_REFERENT = {
  review: [['pr', 'open_pr'], ['head_sha']],
  merge: [['pr'], ['head_sha']],
  done: [['merged_pr'], ['merge_sha']],
  fix: [['pushed_sha']],
}
const STAGE_NO_REFERENT = ['blocked']
// ONE predicate, two callers: the roster scan below and the synthetic controls
// beside it. A control that re-implements the rule tests the copy.
const referentGaps = (resume, normalise) => {
  const need = STAGE_REFERENT[normalise(resume?.stage)]
  if (!need) return []
  return need.filter((alts) => !alts.some((k) => resume[k] !== undefined && resume[k] !== null))
}

// THE SECOND #691 RESIDUAL: the stale-key guard tested `resume.<key>` against
// the WHOLE script, so a row naming a key some OTHER branch reads passed. For example,
// `merge: [['pr'], ['head_sha', 'merge_sha']]` was accepted because the done
// branch reads `merge_sha`. Both guards below are scoped to the branch instead. A
// branch is a region of source rather than a whole file.
//
// The two shapes web-fix-wave.js tests a stage in are `if (stage === '<s>') { .. }`
// and RESUMED's `g.resume?.stage === 'fix' ? `..` : ''`. Brace counting is
// balanced across `${..}`, so the block form needs no template awareness; the
// ternary form is one template literal and is taken backtick to backtick. An
// unlocatable branch returns '' and is asserted against a floor below, because
// an empty region derives an empty row, which reads exactly like an exemption.
const branchSource = (stage) => {
  const out = []
  for (const m of src.matchAll(new RegExp(`===\\s*'${stage}'`, 'g'))) {
    let i = m.index + m[0].length
    while (i < src.length && /[\s)]/.test(src[i])) i += 1
    if (src[i] === '{') {
      let depth = 0, j = i
      for (; j < src.length; j += 1) {
        if (src[j] === '{') depth += 1
        else if (src[j] === '}' && (depth -= 1) === 0) break
      }
      out.push(src.slice(i, j + 1))
    } else if (src[i] === '?') {
      const a = src.indexOf('`', i), b = src.indexOf('`', a + 1)
      if (a > 0 && b > a) out.push(src.slice(a, b + 1))
    }
  }
  return out.join('\n')
}
// Every `g.resume.<key>` in a region, grouped into its `??` chain. A chain
// whose alternatives run out into anything that is not another resume key --
// `null`, `'no note'` -- is GUARDED: the script has spelled the key optional
// and asks the roster for nothing.
const DEREF = /g\.resume\??\.([A-Za-z_][A-Za-z0-9_]*)/g
const chainsIn = (text) => {
  const chains = []
  let i = 0
  for (;;) {
    DEREF.lastIndex = i
    const m = DEREF.exec(text)
    if (!m) return chains
    const keys = [m[1]]
    let j = m.index + m[0].length, guarded = false
    for (;;) {
      const link = /^\s*\?\?\s*/.exec(text.slice(j))
      if (!link) break
      const next = /^g\.resume\??\.([A-Za-z_][A-Za-z0-9_]*)/.exec(text.slice(j + link[0].length))
      if (!next) { guarded = true; break }
      keys.push(next[1])
      j += link[0].length + next[0].length
    }
    chains.push({ keys, guarded })
    i = j
  }
}
// THE POINTER CLAUSE, AS A PREDICATE, AND IT IS A NAME TEST -- said plainly
// because it is a design choice. The script web-fix-wave.js names every referent it reads
// `pr`, `open_pr`, `merged_pr`, `head_sha`, `merge_sha`, `pushed_sha`, so the
// shape is the script's own and not this file's invention. A pointer key named
// against that convention would be invisible to the test, which is why the
// leftovers are an assertion rather than a filter. A bare key that is neither
// pointer-shaped nor on NON_POINTER_KEYS fails, and the next author decides
// which it is instead of this check deciding by silence.
const POINTER_KEY = /(^|_)(pr|sha)$/
const NON_POINTER_KEYS = ['what', 'missing', 'note', 'stage']
const deriveReferents = (stage) => {
  const rows = [], mixed = [], unclassified = [], seen = new Set()
  for (const chain of chainsIn(branchSource(stage))) {
    if (chain.guarded) continue
    const ptr = chain.keys.filter((k) => POINTER_KEY.test(k))
    if (ptr.length && ptr.length !== chain.keys.length) { mixed.push(chain.keys.join(' / ')); continue }
    if (!ptr.length) { unclassified.push(...chain.keys.filter((k) => !NON_POINTER_KEYS.includes(k))); continue }
    const sig = ptr.join('|')
    if (!seen.has(sig)) { seen.add(sig); rows.push(ptr) }
  }
  return { rows, mixed, unclassified }
}
const canonical = (rows) => (rows ?? []).map((r) => [...r].sort().join('/')).sort().join(' + ') || '(exempt)'
await block('the referent a keyed stage must carry', async () => {
  const known = [...src.matchAll(/const KNOWN_STAGES = \[([^\]]*)\]/g)]
    .flatMap((m) => [...m[1].matchAll(/'([a-z-]+)'/g)].map((x) => x[1]))
  const aliasBody = /const STAGE_ALIASES = \{([^}]*)\}/.exec(src)?.[1] ?? ''
  const alias = new Map(
    [...aliasBody.matchAll(/'?([a-z-]+)'?:\s*(?:'([a-z-]+)'|(null))/g)].map((m) => [m[1], m[2] ?? null])
  )
  const normalise = (s) => (s == null ? null : alias.has(s) ? alias.get(s) : s)

  // The map must cover every stage the script branches on. A stage added to
  // web-fix-wave.js with no row here would be scanned for nothing and pass in
  // silence -- which is the exact shape of the defect above, one level up.
  const normalised = [...new Set(known.map(normalise).filter((s) => s !== null))]
  const unmapped = normalised.filter((s) => !(s in STAGE_REFERENT) && !STAGE_NO_REFERENT.includes(s))
  t('every stage the wave script branches on has a decided referent, or a recorded exemption',
    known.length > 0 && alias.size > 0 && unmapped.length === 0,
    `known=[${known}] normalised=[${normalised}] unmapped=[${unmapped}]`)

  // ...and the map must not require a key the script has stopped reading IN THE
  // BRANCH THAT REQUIRES IT. Testing against the whole file accepted a row
  // naming any key any branch reads, so a map rotting one row at a time --
  // `merge` extended with the done branch's `merge_sha` -- passed in silence.
  const region = Object.fromEntries(
    [...Object.keys(STAGE_REFERENT), ...STAGE_NO_REFERENT].map((s) => [s, branchSource(s)]))
  // The floor for the extractor itself: a branch this cannot locate yields no
  // source, no chains and an empty row, which is indistinguishable from a
  // stated exemption. Sizes are printed rather than only asserted, on the
  // precedent of the scan below -- a region that shrank to a fragment still
  // passes a non-empty test.
  const noRegion = Object.entries(region).filter(([, text]) => text.length === 0).map(([s]) => s)
  const derived = Object.fromEntries(Object.keys(region).map((s) => [s, deriveReferents(s)]))
  for (const [s, text] of Object.entries(region)) {
    console.log(`  rule   ${s.padEnd(8)} derived ${canonical(derived[s].rows).padEnd(28)} map ${canonical(STAGE_REFERENT[s])}   ${text.length} char(s) of branch source`)
  }
  t('every stage this map decides has a locatable branch in web-fix-wave.js',
    Object.keys(region).length > 0 && noRegion.length === 0, `no branch source found for: [${noRegion}]`)

  const stale = Object.entries(STAGE_REFERENT).flatMap(([s, rows]) =>
    [...new Set(rows.flat())]
      .filter((k) => !new RegExp(`resume\\??\\.${k}\\b`).test(region[s] ?? ''))
      .map((k) => `${s}: ${k}`))
  t('every key required here is one the branch that requires it actually reads',
    stale.length === 0, `not read in its own branch: [${stale.join(', ')}]`)

  // THE CONTROL THAT KEEPS THE RULE AND THE MAP FROM BEING READ APART. The
  // paragraph above states a rule; this re-derives the map from it and compares.
  // The map stays written out rather than replaced by the derivation, because a
  // reviewer reads the map, and the AND/OR structure is a decision worth
  // seeing. It is no longer allowed to say something the script does not.
  const drift = Object.keys(region)
    .map((s) => [s, canonical(derived[s].rows), canonical(STAGE_REFERENT[s])])
    .filter(([, rule, mapped]) => rule !== mapped)
    .map(([s, rule, mapped]) => `${s}: rule says ${rule}, map says ${mapped}`)
  t('the map is exactly what the rule derives from the branch source',
    Object.keys(region).length > 0 && drift.length === 0, drift.join('; '))

  // ...and no bare key in a keyed branch is left undecided by the pointer
  // clause, so a key the rule cannot classify halts instead of vanishing.
  const odd = Object.keys(region).flatMap((s) =>
    [...derived[s].mixed.map((c) => `${s}: pointer and prose in one chain (${c})`),
      ...derived[s].unclassified.map((k) => `${s}: ${k} is neither pointer-shaped nor a recorded non-pointer`)])
  t('every bare resume key in a decided branch is classified by the rule', odd.length === 0, odd.join('; '))

  // THE POPULATION IS AN OPERAND, on the precedent of the vocabulary check
  // above: "every keyed group carries its key" is vacuously true over zero
  // rosters, zero groups, or zero groups in a keyed stage. It prints the same
  // verdict. All three carry a floor, and all three are PRINTED -- a count that
  // fell from fourteen to thirteen reads exactly like one that was always
  // thirteen, so the misses are ENUMERATED rather than counted.
  const rosters = listDir('.claude/workflows').filter((f) => /^wave-.*-groups\.json$/.test(f)).sort()
  const missing = []
  let groupsSeen = 0, keyed = 0
  for (const f of rosters) {
    for (const g of JSON.parse(fs.readFileSync(at(`.claude/workflows/${f}`), 'utf8')).groups ?? []) {
      groupsSeen += 1
      const st = normalise(g?.resume?.stage)
      if (!STAGE_REFERENT[st]) continue
      keyed += 1
      for (const alts of referentGaps(g.resume, normalise)) {
        missing.push(`${f} ${g.group ?? '(unnamed)'} at ${st}: none of ${alts.join(' / ')}`)
      }
    }
  }
  console.log(`  scope  ${rosters.length} roster(s), ${groupsSeen} group(s), ${keyed} in a stage that reads a key`)
  for (const m of missing) console.log(`  miss   ${m}`)
  t('every group in a stage the wave script reads a key for carries that key',
    rosters.length > 0 && groupsSeen > 0 && keyed > 0 && missing.length === 0,
    `rosters=${rosters.length} groups=${groupsSeen} keyed=${keyed} missing=${missing.length}`)

  // The scan is green on a repaired tree, and a scan that is green whatever it
  // reads is the failure mode this whole file exists for. Both arms of the
  // predicate are driven on synthetic groups, so the zero above is a
  // measurement rather than an absence.
  const gaps = (r) => referentGaps(r, normalise).length
  t('the defect fires: `in-review` carrying only stage and note is refused',
    gaps({ stage: 'in-review', note: 'In PR #567 with B2-B5. Decides B4-B7.' }) > 0,
    'the check cannot see the defect it was written for')
  t('the repair passes: `in-review` carrying open_pr and head_sha is accepted (null control)',
    gaps({ stage: 'in-review', open_pr: 573, head_sha: 'a227743' }) === 0, 'a healthy group is refused')
  t('`done` discriminates in both directions on merged_pr / merge_sha',
    gaps({ stage: 'done', note: 'Merged in PR #576.' }) > 0 &&
      gaps({ stage: 'done', merged_pr: 576, merge_sha: '5d73c38' }) === 0,
    'the done row does not separate a recorded merge from a remembered one')
  t('a stage the script reads no key for is not made to carry one (pending, blocked)',
    gaps({ stage: 'pending', note: 'Not started.' }) === 0 &&
      gaps({ stage: 'blocked', branch: 'b', note: 'n' }) === 0,
    'an unkeyed stage is being required to carry a referent')
  t('a null referent is a missing referent, not a present key',
    gaps({ stage: 'in-review', pr: null, open_pr: null, head_sha: null }) > 0,
    'an explicit null satisfies the check, which is how a roster patch writes one')
})

console.log('-- The verdict grammar, and the seats it dispatches')
// The reviewer's verdict was a free-text sentence and every non-merge outcome
// collapsed to one undifferentiated "not merged". A class is what lets a script
// route a blocked verdict instead of only a reader.
const REVIEW = (comment, verdict) => async (p, o) =>
  o.label.startsWith('fix') || o.label.startsWith('repair') ? { pr: 7, head_sha: 'h1' }
    : o.label.startsWith('review') || o.label.startsWith('re-review') ? { verdict: verdict ?? (/blocked/.test(comment) ? 'blocked' : 'merge'), comment }
    : o.label.startsWith('merge') ? { merged: true, sha: 'm' }
    : o.label.startsWith('root-cause') ? { cause: 'c', state: 'the process did not exist', countermeasure: null, comment: 'Root cause: c' }
    : { green: true }
await block('group 9', async () => {
  const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW('Fix review: merge aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa') })
  t('a well-formed merge verdict merges', out.results[0].merged === true, J(out.results[0]))
})
await block('group 10', async () => {
  const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW('Fix review: blocked aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa mutation-vacuous: the proof names no failing check') })
  const r = out.results[0]
  t('a blocked verdict carries its class through to the result',
    r.merged === false && r.class === 'mutation-vacuous', J(r))
  t('a blocked verdict leaves a roster patch the orchestrator can apply',
    r.rosterPatch?.stage === 'blocked' && r.rosterPatch?.pr === 7 && r.rosterPatch?.class === 'mutation-vacuous', J(r.rosterPatch))
  t('a blocked verdict is repaired once, then re-reviewed',
    calls.filter((c) => c.startsWith('repair')).length === 1 && calls.some((c) => c.startsWith('re-review')), J(calls))
})
await block('group 11', async () => {
  const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW('Fix review: blocked aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa root-cause-unanswered: the branch turned typing red and the body does not say why') })
  t('a root-cause-unanswered verdict dispatches the root-cause seat, not another repair',
    calls.some((c) => c.startsWith('root-cause')) && !calls.some((c) => c.startsWith('repair')), J(calls))
  t('the root-cause seat returns beside the fix, and the group stays unmerged',
    out.results[0].merged === false && out.results[0].rootCause?.state === 'the process did not exist', J(out.results[0]?.rootCause))
})
await block('group 11b -- the root-cause class, split by whether a cheaper detector existed', async () => {
  // #2225 (D13-s2-01). One word carried 37 of the window's 124 blocks, so a D13
  // round could not price it. A red a cheaper detector could have shown before
  // the handoff is a process yield. One whose cheapest detector is the gate
  // itself costs a review round for a missing "none exists" line. Each arm is
  // its own class, routed as itself and keyed as its own histogram row, and
  // each still blocks and dispatches the root-cause seat: the gate is not
  // loosened, only measured.
  const { statsHistogram, blockClasses } = await import(pathToFileURL(path.join(here, 'policy_lint.mjs')).href)
  for (const word of ['root-cause-detectable', 'root-cause-unrecorded']) {
    const line = `Fix review: blocked ${'a'.repeat(40)} ${word}: typing went red, unanswered`
    const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK, agentImpl: REVIEW(line) })
    const r = out.results[0]
    t(`a ${word} verdict routes as itself, blocks, and dispatches the root-cause seat rather than a repair`,
      r.merged === false && r.class === word && calls.some((c) => c.startsWith('root-cause')) && !calls.some((c) => c.startsWith('repair')),
      J({ class: r.class, calls }))
    const key = [...statsHistogram([{ pr: 7003 }], new Map([[7003, { body: '', comments: [{ body: line }] }]]),
      ['merge', 'blocked', ...(blockClasses() ?? [])]).verdicts.keys()].join('+')
    // Keyed raw is not enough: the histogram keys an UNTAUGHT word raw too, so
    // the row agrees with the wave's route only once the vocabulary teaches it.
    t(`the stats histogram keys ${word} as its own row, the same class the wave routes`, key === word && key === r.class, `key=${key} route=${r.class}`)
  }
  // The split measures nothing unless the reviewer is told which word means
  // which: the prompt is that definition for a web wave. So each word is pinned
  // to its own definition (a swap of the two fails both).
  let prompt = ''
  await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => { if (o.label.startsWith('review')) prompt = p; return REVIEW(`Fix review: merge ${'a'.repeat(40)}`)(p, o) } })
  t('the reviewer prompt defines root-cause-detectable as a red a cheaper detector could have shown before the handoff',
    /use root-cause-detectable if a detector cheaper than that check could have shown the red before the handoff/.test(prompt), 'definition missing or moved')
  t('the reviewer prompt defines root-cause-unrecorded as a red whose cheapest detector is the check that went red',
    /root-cause-unrecorded if the cheapest detector is the check that went red/.test(prompt), 'definition missing or moved')
})
await block('group 12', async () => {
  const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW('Fix review: nonsense', 'merge') })
  const r = out.results[0]
  t('an unreadable verdict never merges, whatever the schema field says',
    r.merged === false && /unparseable/.test(r.why ?? ''), J(r.why).slice(0, 80))
  t('an unreadable verdict is not retried as a repair request',
    !calls.some((c) => c.startsWith('repair')), J(calls))
})
await block('group 13', async () => {
  // #1239 (D13-02), measured at the round-5 baseline: 16 of 30 blocked
  // verdicts fell outside this grammar. These were 7 bare (no class word), 9 with a
  // class word the vocabulary never taught. Every one of them took the
  // unparseable path, which drops the head SHA the reviewer measured and
  // leaves the wave no route but "blocked, no reason". The grammar below now
  // reads both shapes: the class words stay the taught list for ROUTING. But
  // a verdict that names a full head SHA is never discarded unreadable.
  // The head is the one thing a later round cannot re-derive. (This group's
  // old fixture used `h1` as its SHA, so the abbreviated-SHA refusal fired
  // before the class arm and the pin exercised no vocabulary at all.)
  const sha = 'a'.repeat(40)
  const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW(`Fix review: blocked ${sha} not-a-real-class: invented`, 'blocked') })
  const r = out.results[0]
  t('a blocked verdict with an untaught class word parses and routes to other',
    r.merged === false && r.class === 'other',
    J(r))
  t('and the untaught word survives in the why rather than vanishing into "unparseable"',
    /^not-a-real-class:/.test(r.why ?? '') && !/unparseable/.test(r.why ?? ''), J(r.why).slice(0, 90))
  t('an untaught class word is repaired once, exactly like a taught one -- the repair round is the proof the verdict ROUTED (unparseable verdicts skip it)',
    calls.filter((c) => c.startsWith('repair')).length === 1 && calls.some((c) => c.startsWith('re-review')), J(calls))
})
await block('group 13b -- bare blocked verdicts (#1239: the 7 bare of 16)', async () => {
  const sha = 'b'.repeat(40)
  const { out, calls } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW(`Fix review: blocked ${sha}`, 'blocked') })
  const r = out.results[0]
  t('a bare blocked verdict (no class) parses and routes to other',
    r.merged === false && r.class === 'other' && !/unparseable/.test(r.why ?? ''), J(r))
  t('a bare blocked verdict is repaired once, not discarded as unreadable',
    calls.filter((c) => c.startsWith('repair')).length === 1, J(calls))
})
await block('group 13c -- the reason line without a class word (#1239: parse the reason line)', async () => {
  const sha = 'c'.repeat(40)
  const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW(`Fix review: blocked ${sha}: the mutation proof names no failing check`, 'blocked') })
  const r = out.results[0]
  t('`blocked <sha>: <why>` parses with the reason kept as the why',
    r.merged === false && r.class === 'other' && /mutation proof/.test(r.why ?? '') && !/unparseable/.test(r.why ?? ''), J(r))
})
await block('group 13d -- what still refuses', async () => {
  // The loosening is total about CLASS WORDS and never about the head. The
  // SHA stays the full 40 hex the merge gate compares against (#1106). A
  // first line that is neither merge nor blocked (the `PASS — merge` shape
  // the D13 brief names) stays unreadable rather than guessed at.
  const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW(`Fix review: blocked ${'a'.repeat(39)}: reason without a full sha`, 'blocked') })
  t('a blocked verdict with a 39-hex SHA is still refused (#1106)',
    /unparseable/.test(out.results[0].why ?? ''), J(out.results[0].why).slice(0, 80))
  const { out: out2 } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: REVIEW('Fix review: PASS — merge deadbeef', 'merge') })
  t('a `PASS — merge` line stays outside the grammar entirely',
    /unparseable/.test(out2.results[0].why ?? ''), J(out2.results[0].why).slice(0, 80))
})

console.log('-- Regressions a review found, pinned so they cannot come back')
// A null agent return is documented runtime behaviour (a skipped agent, a
// terminal API error). The merge base guarded it; the verdict refactor dropped
// the guard, and parallel() swallowed the TypeError into "group threw" -- so the
// group lost its PR number and a live wave would have reported nothing useful.
await block('null reviewer', async () => {
  const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => (o.label.startsWith('fix') ? { pr: 7, head_sha: 'h1' } : null) })
  const r = out.results[0]
  t('a reviewer that returns nothing does not crash the group',
    r.merged === false && r.pr === 7, J(r))
  t('...and it is recorded as blocked, not as a thrown group',
    r.verdict === 'blocked' && !/threw/.test(r.reason ?? ''), J(r.verdict) + ' ' + J(r.reason))
})
// The schema field and the comment's first line are two statements of one
// thing. Nothing compared them, so a reviewer could return blocked in the field
// and "Fix review: merge" in the comment, and the group merged.
await block('verdict disagrees with itself', async () => {
  const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK,
    agentImpl: async (p, o) => o.label.startsWith('fix') ? { pr: 7, head_sha: 'h1' }
      : o.label.startsWith('review') ? { verdict: 'blocked', comment: 'Fix review: merge h1' }
      : o.label.startsWith('merge') ? { merged: true, sha: 'm' } : { green: true } })
  t('a verdict whose field and comment disagree never merges',
    out.results[0].merged === false, J(out.results[0]))
})
// THE CONTRACT'S OWN EXAMPLES MUST PARSE UNDER THE SCRIPT'S OWN GRAMMAR.
// fix-review.md tells a reviewer what to write; VERDICT_RE above decides what
// the wave script will act on. For a whole session the contract said
// `blocked: finding not carried to <stage>` -- no SHA, no class -- which the
// regex rejects. So every reviewer following it to the letter wrote a verdict
// that read as no verdict at all. Nothing compared the two. This does, by
// extracting every backticked example that begins `blocked ` or `merge ` from
// every brief and running it through the grammar rebuilt from `src`. That is the
// same source of truth the histogram uses, rather than a copy kept here.
// The floor is the null control: an extraction that finds nothing must not
// pass, or deleting the examples would green this. And the old form is looked
// for by its own shape, `blocked:` -- the extractor above skips it, which is
// how two briefs kept it for a round after the contract was corrected.
await block('the contract\'s verdict examples parse under the script\'s own grammar', async () => {
  const cls = [...src.matchAll(/const VERDICT_CLASSES = \[([^\]]*)\]/g)]
  t('VERDICT_CLASSES is defined exactly once in the wave script', cls.length === 1, `found ${cls.length}`)
  const classes = [...(cls[0]?.[1] ?? '').matchAll(/'([a-z-]+)'/g)].map((m) => m[1])
  // DERIVE the regex from web-fix-wave.js's own source rather than rebuilding a
  // second copy by hand. A hand-rebuilt copy is exactly the shape #592 and the
  // root-cause catalogue both name: a check that supplies the value it is
  // meant to be verifying. Concretely, this file used to hardcode `(\S+)` for
  // the SHA capture groups here while production tightened to `[0-9a-f]{40}`
  // -- the two silently diverged, and the 'deadbeef' null control below stayed
  // green throughout, proving nothing about VERDICT_RE. `run()` above already
  // executes the wave script's body via `new Function`, so the literal is
  // extracted from `src` (the same string that already feeds VERDICT_CLASSES)
  // and evaluated with those classes, instead of retyped.
  const reLiteral = src.match(/const VERDICT_RE = new RegExp\(\n([\s\S]*?)\n\)/)
  t('VERDICT_RE\'s literal is extracted from the wave script\'s own source', !!reLiteral, 'could not locate the VERDICT_RE definition')
  const re = new Function('VERDICT_CLASSES', `return new RegExp(${reLiteral[1]})`)(classes)
  const briefs = briefListing().map(([f, p]) => [f, fs.readFileSync(p, 'utf8')])
  t('the briefs directory is readable and non-empty', briefs.length > 0, `found ${briefs.length}`)
  // A brief is hard-wrapped, so an example can span a newline; `VERDICT_RE`'s `.+`
  // cannot. Extract across the wrap and collapse the whitespace, or a correct
  // example fails for the width of its column -- a check refusing the thing it
  // exists to accept, which is worse than one that misses.
  const examples = briefs.flatMap(([f, text]) => [...text.matchAll(/`((?:blocked|merge) [^`]+)`/g)].map((m) => [f, m[1].replace(/\s+/g, ' ').trim()]))
  t('the briefs carry at least three verdict examples (floor, not a count)', examples.length >= 3, `found ${examples.length}`)
  // The briefs write `<sha>` as a human placeholder -- a reviewer substitutes
  // the real head SHA, never types the literal angle brackets. The grammar
  // check is about the CLASS and shape a brief spells out, not about `<sha>`
  // being 40 hex itself, so a stand-in SHA is substituted before parsing.
  const SHA_STAND_IN = 'a'.repeat(40)
  for (const [f, ex] of examples) t(`${f} example parses: ${ex.slice(0, 60)}`, re.test('Fix review: ' + ex.replace(/<sha>/g, SHA_STAND_IN)), 'rejected by VERDICT_RE')
  // A class word a brief TEACHES must be one the wave routes as itself. VERDICT_RE
  // accepts any class word (#1239), so "parses" above passes an untaught word that
  // parseVerdict then routes to `other` -- `metric-gamed` (fix-review.md step 14)
  // was written into the contract before this list carried it.
  const taughtWords = examples.map(([f, ex]) => [f, ex.match(/^blocked <sha> ([a-z][a-z0-9-]*):/)?.[1]]).filter(([, w]) => w)
  t('the briefs teach at least one block class word (floor, not a count)', taughtWords.length > 0, `found ${taughtWords.length}`)
  for (const [f, w] of taughtWords) t(`${f} teaches block class "${w}", and VERDICT_CLASSES carries it`, classes.includes(w), `routed to \`other\`; taught: ${classes.join(', ')}`)
  // ...and the other direction for the classes the wave routes to the root-cause
  // seat. A hand-run review reads fix-review.md, not the wave's prompt, so a
  // class the prompt teaches and the contract does not is one only the wave's
  // reviewers can return (#2275 split root-cause-unanswered in the prompt alone).
  const rc = src.match(/const ROOT_CAUSE_CLASSES = \[([^\]]*)\]/)
  const rootCause = [...(rc?.[1] ?? '').matchAll(/'([a-z-]+)'/g)].map((m) => m[1])
  t('ROOT_CAUSE_CLASSES is read from the wave script (floor, not a count)', rootCause.length > 0, 'no ROOT_CAUSE_CLASSES list found')
  const contractTeaches = (text) => new Set([...text.matchAll(/`(?:blocked <sha> )?([a-z][a-z0-9-]*)(?::[^`]*)?`/g)].map((m) => m[1]))
  const contract = briefs.find(([f]) => f === 'fix-review.md')?.[1] ?? ''
  for (const w of rootCause) t(`fix-review.md teaches "${w}", a class the wave routes to the root-cause seat`, contractTeaches(contract).has(w), 'taught by the wave prompt only')
  t('...and a contract without the detectable example is refused (negative control)',
    !contractTeaches(contract.replace(/`blocked <sha> root-cause-detectable:[^`]*`/g, '')).has('root-cause-detectable'), 'the predicate cannot fail')
  // A TAUGHT WORD MUST NOT BE TAUGHT AS ANOTHER WORD'S REASON (R10-RCA-HARNESS-
  // FRICTION). #1414 added `class-open` to VERDICT_CLASSES and, in the same
  // commit, taught fix-review.md step 6's spelling `blocked <sha> harness:
  // class-open <seam>`, which VERDICT_RE parses as class `harness`. Both readers
  // agree on it, so the arm above is green. The word the contract added is
  // reachable only by a reviewer who departs from its example, and the friction
  // cron filed one obligation twice (#2331, #2353; counts in
  // dev/audit/rca/R10-RCA-HARNESS-FRICTION.md). An example whose reason opens
  // with a taught word keys on the wrong one.
  const shadowed = (ex) => {
    const m = ex.match(/^blocked <sha> ([a-z][a-z0-9-]*):\s*([a-z][a-z0-9-]*)/)
    return m && m[2] !== m[1] && classes.includes(m[2]) ? m[2] : null
  }
  t('the shadow predicate fires on the #1414 spelling (negative control)', shadowed('blocked <sha> harness: class-open <seam>') === 'class-open', 'it cannot fail')
  t('the shadow predicate passes a free-text reason (null control)', shadowed('blocked <sha> harness: class-rule-missing') === null, 'it fires on an untaught word')
  for (const [f, ex] of examples) {
    const w = shadowed(ex)
    if (w) t(`${f} teaches "${w}" as a reason under another class: ${ex.slice(0, 60)}`, false, `spell it \`blocked <sha> ${w}: ...\``)
  }
  const colonForm = briefs.filter(([, text]) => /`blocked:/.test(text)).map(([f]) => f)
  t('no brief spells a verdict in the form the parser rejects (`blocked:`)', colonForm.length === 0, `found in ${colonForm.join(', ')}`)
  t('the spelling the contract used for a session is refused (negative control)',
    !re.test('Fix review: blocked: finding not carried to <stage>'), 'the old form parses, so this pin cannot fail')
  t('a bare merge verdict with the full 40-hex SHA parses (null control)', re.test(`Fix review: merge ${SHA_STAND_IN}`), 'rejected')
  t('an abbreviated SHA is refused, not merely a \\S+ null control (#1106)', !re.test('Fix review: merge 995b48e'), 'an abbreviated SHA parsed clean, which is the #1106 defect')
})

await block('group 14 -- the two readers of a blocked verdict deliver one class', async () => {
  // #1475 (D13-05). A blocked verdict is read by TWO programs: `policy_lint.mjs`'s
  // `statsHistogram`, which keys its class table on the word it finds. The other is this
  // script's `parseVerdict`, which ROUTES the word (a taught one as itself, an
  // untaught one to `other`). The reviewer prompt teaches ONE vocabulary
  // (`${VERDICT_CLASSES.join(', ')}` in web-fix-wave.js) and `policy_lint.mjs`
  // extracts the same literal. So a class the window's reviewer wrote must be a
  // class both readers deliver, or they disagree about one verdict, which is
  // what happened at round 7's #1429. There, `product-tradeoff-regression` was keyed by
  // the histogram and routed to `other` by the wave, 1 of the window's 2 blocked
  // verdicts and 100% of its engineering blocks. Both readers are DRIVEN below.
  const { statsHistogram, blockClassAliases } = await import(pathToFileURL(path.join(here, 'policy_lint.mjs')).href)
  const words = [...src.matchAll(/const VERDICT_CLASSES = \[([^\]]*)\]/g)]
    .flatMap((m) => [...m[1].matchAll(/'([a-z][a-z0-9-]*)'/g)].map((x) => x[1]))
  t('the class vocabulary is extracted from the wave script', words.length >= 10, `found ${words.length}`)
  const aliases = blockClassAliases()
  t('blockClassAliases extracts VERDICT_ALIASES from the wave script',
    aliases != null && typeof aliases === 'object' && Object.keys(aliases).length > 0,
    J(aliases))
  t('blockClassAliases returns null when VERDICT_ALIASES is absent (negative control)',
    blockClassAliases('// no aliases here') === null, 'did not return null')
  const badAliasValues = Object.entries(aliases ?? {}).filter(([, v]) => !words.includes(v))
  t('every VERDICT_ALIASES value is in VERDICT_CLASSES',
    aliases != null && badAliasValues.length === 0, J(badAliasValues))
  const badAliasKeys = Object.keys(aliases ?? {}).filter((k) => words.includes(k))
  t('VERDICT_ALIASES keys are disjoint from VERDICT_CLASSES',
    aliases != null && badAliasKeys.length === 0, J(badAliasKeys))
  // The round-7 window's `blocked` first lines, verbatim (yield_rounds.py prints
  // them from /issues/<n>/comments over the round's window; the audit's own
  // harness drives both readers over them at tools/audit/round7/D13/
  // class_vocabulary.mjs). #1418 is the taught control; alias rows pin folding
  // parity and raw-spelling preservation in `why` (P838).
  const WINDOW = [
    ['1418', 'root-cause-unanswered', 'root-cause-unanswered'],
    ['1429', 'product-tradeoff-regression', 'product-tradeoff-regression'],
    ['alias-red', 'tests-red', 'ci-red'],
    ['alias-conflict', 'merge-conflict', 'conflict'],
  ].map(([pr, rawWord, expected]) => [pr, rawWord, expected, `Fix review: blocked ${'a'.repeat(40)} ${rawWord}: the reviewer's own words`])
  // The histogram's cell key, through its OWN argument shape: the CLI passes the
  // verdict words plus the classes, one fixture comment per verdict line.
  const histKey = (line) => [...statsHistogram(
    [{ pr: 7002 }],
    new Map([[7002, { body: '', comments: [{ body: line }] }]]),
    [...new Set(['merge', 'blocked', ...words])],
  ).verdicts.keys()].join('+') || null
  const rows = []
  for (const [pr, rawWord, expected, line] of WINDOW) {
    const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK, agentImpl: REVIEW(line) })
    const route = out.results[0]?.class ?? null
    const why = out.results[0]?.why ?? null
    const key = histKey(line)
    const taught = words.includes(rawWord)
    rows.push({
      pr,
      rawWord,
      expected,
      key,
      route,
      why,
      disagree: key !== route || route !== expected,
      taught,
      aliased: !taught && Object.prototype.hasOwnProperty.call(aliases ?? {}, rawWord),
    })
  }
  for (const r of rows) console.log(`  class  #${r.pr} raw=${r.rawWord} expected=${r.expected} taught=${r.taught ? 1 : 0} aliased=${r.aliased ? 1 : 0} histogram_key=${r.key} wave_route=${r.route} disagree=${r.disagree ? 1 : 0}`)
  const bad = rows.filter((r) => r.disagree)
  t("every class the window's blocked verdicts name is keyed by the histogram AND routed by the wave",
    rows.length === WINDOW.length && bad.length === 0,
    `disagreeing: ${bad.map((r) => `#${r.pr} key=${r.key} route=${r.route} expected=${r.expected}`).join(', ') || '(none)'}`)
  const aliasWhyBad = rows.filter((r) => r.aliased && !(r.why ?? '').startsWith(`${r.rawWord}:`))
  t('folded alias rows preserve the raw spelling in why',
    rows.some((r) => r.aliased) && aliasWhyBad.length === 0, J(aliasWhyBad))
  const aliasDrift = []
  for (const [rawWord, canon] of Object.entries(aliases ?? {})) {
    const line = `Fix review: blocked ${'a'.repeat(40)} ${rawWord}: alias check`
    const { out } = await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK, agentImpl: REVIEW(line) })
    const route = out.results[0]?.class ?? null
    const why = out.results[0]?.why ?? null
    const key = histKey(line)
    if (key !== canon || route !== canon || !(why ?? '').startsWith(`${rawWord}:`)) {
      aliasDrift.push({ rawWord, canon, key, route, why })
    }
  }
  t(`all ${Object.keys(aliases ?? {}).length} VERDICT_ALIASES entries fold identically in statsHistogram and parseVerdict`,
    aliases != null && aliasDrift.length === 0, J(aliasDrift))
  // #4511: the word a poster asks about before it posts. An alias folds on read
  // and is refused here, naming its taught word; `constructor` is a word only a
  // lookup that reads the prototype would accept.
  const ask = (...a) => {
    const r = spawnSync('node', [path.join(here, 'policy_lint.mjs'), '--verdict-class', ...a], { encoding: 'utf8' })
    return { rc: r.status, last: `${r.stdout}${r.stderr}`.trim().split('\n').pop() }
  }
  const WANT_ALIASES = {
    bug: 'code-defect', 'seat-stopped': 'seat-refused',
    'mutation-survivor': 'mutation-vacuous', 'mutation-survivors': 'mutation-vacuous', 'mutant-survives': 'mutation-vacuous',
    'test-gap': 'mutation-vacuous', 'tests-gap': 'mutation-vacuous',
  }
  t('#4511: the seven measured spellings fold to their taught words',
    Object.entries(WANT_ALIASES).every(([k, v]) => aliases?.[k] === v), J(aliases))
  const refusedTaught = words.filter((w) => ask(w).rc !== 0)
  t(`--verdict-class passes each of the ${words.length} taught words, code-defect and seat-refused included`,
    words.includes('code-defect') && words.includes('seat-refused') && refusedTaught.length === 0, J(refusedTaught))
  const aliasAsk = Object.entries({ ...aliases, ...WANT_ALIASES }).map(([w, canon]) => ({ w, canon, ...ask(w) }))
    .filter((r) => r.rc !== 1 || !r.last.includes(`write \`${r.canon}\``))
  t('--verdict-class refuses every alias with rc 1 and names its taught word', aliasAsk.length === 0, J(aliasAsk))
  const otherAsk = ['zz-word', 'constructor', 'Harness', 'harness ', 'harness:', '-', '--since', '--list'].map((w) => ({ w, ...ask(w) }))
    .filter((r) => r.rc !== 1 || !words.every((w) => r.last.includes(w)))
  t('--verdict-class refuses any other word with rc 1 and prints the taught list', otherAsk.length === 0, J(otherAsk))
  t('--verdict-class without a word is a failed call (rc 2), not a refused word', ask().rc === 2 && ask('').rc === 2, J([ask(), ask('')]))
  // THE ARM THAT SAYS THE COMPARISON CAN FAIL. Every row above is now a taught
  // word or declared alias, so agreement is what the check prints whether or not
  // it is comparing anything. An invented word is NOT taught and NOT aliased.
  // So the histogram keys it raw while the wave routes `other` (#1240's
  // deliberate drift signal). If this arm agreed too, the comparison would be
  // reading one reader twice.
  const invented = `Fix review: blocked ${'b'.repeat(40)} not-a-real-class: invented`
  const inventedOut = (await run({ groups: [G('A')], groupsFile: 'r.json', reconResult: OK, agentImpl: REVIEW(invented) })).out
  t('the comparison fires: an untaught class word is keyed raw and routed to `other` (positive control)',
    !words.includes('not-a-real-class')
      && !Object.prototype.hasOwnProperty.call(aliases ?? {}, 'not-a-real-class')
      && histKey(invented) === 'not-a-real-class'
      && inventedOut.results[0]?.class === 'other',
    `histogram_key=${histKey(invented)} route=${inventedOut.results[0]?.class} with ${words.length} taught word(s)`)
  // ...and the taught control row, which is the whole reason a disagreement here
  // is a finding about the untutored word rather than about the readers.
  t('a taught class agrees in the same run (null control)',
    rows.filter((r) => r.taught && !r.disagree).length === rows.filter((r) => r.taught).length
      && rows.some((r) => r.taught),
    J(rows))
})

console.log('-- The dimension id: every pattern here admits DX0 beside D<n>')
// The owner ruled the owner-only dimension DX0, outside D0..Dn, and every id
// pattern carries it. Each reader of an id in this grader is driven over one
// spelling corpus, so a reader that stops admitting DX0, or starts admitting a
// near-miss, is refused here rather than by a data change it would misgrade.
await block('the dimension id', async () => {
  const yes = ['D0', 'D9', 'D17', 'DX0']
  const no = ['D', 'DX', 'DX1', 'DX00', 'dX0', 'Dx0', 'D1X0', 'DD1', 'D-1', 'D1a', 'DX0a']
  const rows = []
  const readers = {
    brief: (d) => isBriefFile(`${d}.md`),
    quoted: (d) => J(quotedDims(`const DIMS = ['${d}']`)) === J([d]),
    finder: (d) => isFinderLabel(`${d}-s1`),
    lens: (d) => isLensLabel(`${d}-1/v2`),
    verify: (d) => verifierLabelRe('verify').test(`${d}#2/verify`) && verifierLabelRe('v([123])|verify').exec(`${d}/v3`)?.[1] === d,
  }
  for (const [name, f] of Object.entries(readers)) {
    for (const d of yes) if (!f(d)) rows.push(`${name} refuses ${d}`)
    for (const d of no) if (f(d)) rows.push(`${name} admits ${d}`)
  }
  t(`each id reader admits ${yes.join(', ')} and refuses ${no.length} near-misses (${Object.keys(readers).length} readers)`, rows.length === 0, rows.join('; '))
  t('a bare dimension or a padded one is no brief, seat or label (null control)', !isBriefFile('DX0.md ') && !isBriefFile('xDX0.md') && !isFinderLabel('DX0') && !isFinderLabel(' DX0-s1') && !verifierLabelRe('verify').test('DX0/verify '), 'a padded spelling passed')
})

console.log('-- The rotation: the coverage ledger every brief must agree with')
// The round-8 convergence programme's rotation (design A). A brief's numbered
// method steps are its step ids, D<k>.M<n>; dev/audit/config/rotation.json carries
// them per dimension beside each round's coverage, which audit-find.js writes
// and audit-verify.js adds the yield to. A ledger that lost a dimension or a
// step records a round that never covers it, silently -- R7-INSTR-01's shape
// one level down -- so the ledger is held to the briefs here.
await block('the rotation', async () => {
  const briefSteps = Object.fromEntries(briefListing().filter(([f]) => isBriefFile(f)).map(([f, p]) => [
    f.slice(0, -3), [...fs.readFileSync(p, 'utf8').matchAll(/^(\d+)\. /gm)].map((m) => Number(m[1]))]))
  const ledger = JSON.parse(fs.readFileSync(at('dev/audit/config/rotation.json'), 'utf8'))
  // One predicate, the tree and the synthetic ledgers below both through it.
  const ledgerGaps = (briefs, led) => {
    const gaps = []
    if (!Object.keys(briefs).length) gaps.push('no dimension brief found (an empty extraction is a gap)')
    for (const [d, nums] of Object.entries(briefs)) {
      if (!nums.length) { gaps.push(`briefs/${d}.md numbers no method step`); continue }
      if (nums.some((n, i) => n !== i + 1)) gaps.push(`briefs/${d}.md numbers its steps ${nums.join(',')}, not 1..${nums.length}`)
      const want = nums.map((n) => `M${n}`)
      const have = led[d]?.steps
      if (!Array.isArray(have)) { gaps.push(`rotation.json has no ${d}`); continue }
      for (const m of want) if (!have.includes(m)) gaps.push(`rotation.json ${d} lacks ${d}.${m}, which the brief numbers`)
      for (const m of have) if (!want.includes(m)) gaps.push(`rotation.json ${d} names ${d}.${m}, which the brief no longer has`)
      for (const [r, e] of Object.entries(led[d].rounds ?? {})) {
        for (const m of Object.keys(e.coverage ?? {})) if (!want.includes(m)) gaps.push(`rotation.json ${d} round ${r} covers ${m}, which the brief no longer has`)
      }
    }
    for (const d of Object.keys(led)) if (!d.startsWith('_') && !briefs[d]) gaps.push(`rotation.json names ${d}, which has no brief`)
    return gaps
  }
  const real = ledgerGaps(briefSteps, ledger)
  console.log(`  scope  ${Object.keys(briefSteps).length} brief(s), ${Object.values(briefSteps).flat().length} step(s); ledger ${Object.keys(ledger).filter((k) => !k.startsWith('_')).length} dimension(s)`)
  t('every brief numbers its method steps 1..n, and rotation.json carries exactly those steps for every brief',
    real.length === 0, `gaps: ${real.join('; ')}`)
  const drop = (d, m) => ({ ...ledger, [d]: { ...ledger[d], steps: ledger[d].steps.filter((x) => x !== m) } })
  const { D2: _gone, ...noD2 } = ledger
  t('the check fires: a ledger missing a dimension is refused (positive control)',
    ledgerGaps(briefSteps, noD2).some((g) => /has no D2$/.test(g)), 'a ledger with no D2 passed')
  t('the check fires: a ledger missing a step the brief numbers is refused (positive control)',
    ledgerGaps(briefSteps, drop('D2', 'M3')).some((g) => /lacks D2\.M3/.test(g)), 'a ledger without D2.M3 passed')
  t('the check fires: a step the brief no longer has is refused (positive control)',
    ledgerGaps({ ...briefSteps, D2: briefSteps.D2.slice(0, -1) }, ledger).some((g) => /no longer has/.test(g)), 'a brief that lost its last step passed against the old ledger')
  t('and an empty extraction is refused rather than reported clean (null control)',
    ledgerGaps({}, {}).length > 0, 'a ledger read against no briefs reported no gap')
})

console.log('-- The finder report: scope, class_guess and leads (the round-9 scope wall)')
// dev/governance/roles/COMMON.md walls a finder into the cells dev/audit/config/scopes.json
// gives its seat and has it write a LEAD for anything outside them. The schema a
// finding is validated against at intake is what carries that: the seat it
// measured (`scope`), the finder's class guess the verifier's third lens checks,
// and the report's `leads`. Read from the file, never restated here.
await block('the finder report schema', async () => {
  const S = JSON.parse(fs.readFileSync(at('tools/audit/finding.schema.json'), 'utf8'))
  const F = S.definitions?.finding ?? {}
  const need = ['scope', 'class_guess']
  t('a finding must carry its seat (scope) and a class guess', need.every((k) => (F.required ?? []).includes(k) && F.properties?.[k]), J(F.required))
  t('a report must carry its leads, each {owner_seat, file, symbol, what}',
    (S.required ?? []).includes('leads') && J([...(S.properties?.leads?.items?.required ?? [])].sort()) === J(['file', 'owner_seat', 'symbol', 'what']), J(S.properties?.leads))
  const re = (k) => new RegExp(F.properties?.[k]?.pattern ?? '$^')
  const idRe = re('id'), scopeRe = re('scope')
  // DX0 is admitted exactly when its brief exists (decision 0013: this file
  // grades a pull request from the base, so the brief and the patterns land
  // together and the grader that precedes them refuses either alone). D18 and
  // D99 have no brief at any head and stay the unconditional null controls.
  const DX0_BRIEF = briefListing().some(([f]) => f === 'DX0.md')
  const ownerRe = new RegExp(S.properties?.leads?.items?.properties?.owner_seat?.pattern ?? '$^')
  t('scope admits a scopes.json seat id and refuses a bare dimension (D1-s3 yes, D1 no)', scopeRe.test('D1-s3') && scopeRe.test('D14-s5') && !scopeRe.test('D1') && scopeRe.test('DX0-s1') === DX0_BRIEF && !scopeRe.test('D18-s1') && !scopeRe.test('D99-s1') && scopeRe.test('D16-s1') && scopeRe.test('D17-s1'), String(scopeRe))
  t('a finding numbered under its seat is an id the schema admits (D13-s1-01, D1-s3-51)', idRe.test('D13-s1-01') && idRe.test('D1-s3-51'), String(idRe))
  t("a lead's owner_seat admits a seat id or unknown, and refuses a bare dimension, a file, or anything else (null control)",
    ownerRe.test('D1-s3') && ownerRe.test('D14-s5') && ownerRe.test('unknown') && !ownerRe.test('D1') && ownerRe.test('DX0-s1') === DX0_BRIEF && !ownerRe.test('D18-s1') && !ownerRe.test('D99-s1') && ownerRe.test('D16-s1') && ownerRe.test('D17-s1') && !ownerRe.test('boost.py') && !ownerRe.test('') && !ownerRe.test('D1-s3 '), String(ownerRe))
  // A design choice, said so: the guess is refused unless it is a class the
  // ledger HAS, so a class the judge adds is added to bugclasses.json and to
  // this enum in one pull request. This check fails until both carry it.
  const classEnum = F.properties?.class_guess?.enum ?? []
  t('class_guess is exactly the tools/audit/bugclasses.json ids plus "new": a well-formed id the ledger lacks (P99) is refused', (() => {
    const ids = Object.keys(JSON.parse(fs.readFileSync(at('tools/audit/bugclasses.json'), 'utf8'))).filter((k) => !k.startsWith('_'))
    return ids.length > 0 && J([...classEnum].sort()) === J([...ids, 'new'].sort()) && !classEnum.includes('P99') && !classEnum.includes('')
  })(), J(classEnum))
})

console.log('-- The scopes: every seat a finder is dispatched to, held to the briefs')
// dev/audit/config/scopes.json gives every seat its cells. `tools/audit/check_scopes.py`
// proves them disjoint and complete at a ref, and the driver runs it in Prepare.
// What that checker cannot see is the briefs. A scope naming a step its brief no
// longer numbers dispatches a seat to a step nobody wrote. A brief step no
// seat names is never measured (`check_scopes.py` compares a dimension's seats with
// the dimension's own `steps`, which is the list that would be stale).
await block('the scopes', async () => {
  const scopes = JSON.parse(fs.readFileSync(at('dev/audit/config/scopes.json'), 'utf8'))
  const ledger = JSON.parse(fs.readFileSync(at('dev/audit/config/rotation.json'), 'utf8'))
  const briefs = briefListing().filter(([f]) => isBriefFile(f)).map(([f]) => f.slice(0, -3))
  const scopeGaps = (sc, led, bs) => {
    const gaps = []
    if (!bs.length) gaps.push('no dimension brief found (an empty extraction is a gap)')
    const dims = Object.keys(sc).filter((k) => !k.startsWith('_'))
    for (const d of bs) if (!dims.includes(d)) gaps.push(`briefs/${d}.md has no scopes.json entry`)
    for (const d of dims) {
      if (!bs.includes(d)) { gaps.push(`scopes.json names ${d}, which has no brief`); continue }
      const want = led[d]?.steps ?? []
      const have = sc[d].steps ?? []
      if (J(have) !== J(want)) gaps.push(`scopes.json ${d} steps ${J(have)} != the brief's ${J(want)} (rotation.json)`)
      const named = new Set(Object.values(sc[d].seats ?? {}).flat().flatMap((b) => b.steps ?? []))
      for (const m of want) if (!named.has(m)) gaps.push(`no ${d} seat names ${d}.${m}`)
      for (const m of named) if (!want.includes(m)) gaps.push(`a ${d} seat names ${d}.${m}, which the brief does not number`)
      for (const k of Object.keys(sc[d].seats ?? {})) if (!/^s\d+$/.test(k)) gaps.push(`${d} seat key ${k} is not s<n>`)
    }
    return gaps
  }
  const real = scopeGaps(scopes, ledger, briefs)
  const nSeats = Object.entries(scopes).filter(([k]) => !k.startsWith('_')).reduce((n, [, d]) => n + Object.keys(d.seats).length, 0)
  console.log(`  scope  ${Object.keys(scopes).filter((k) => !k.startsWith('_')).length} dimension(s), ${nSeats} seat(s), ${briefs.length} brief(s)`)
  t('every brief has scopes, and every scopes step is exactly a step its brief numbers', real.length === 0, real.join('; '))
  const clone = () => JSON.parse(JSON.stringify(scopes))
  const extra = clone(); extra.D2.seats.s1[0].steps.push('M99')
  t('the check fires: a seat naming a step the brief does not number is refused (positive control)', scopeGaps(extra, ledger, briefs).some((g) => /D2\.M99/.test(g)), 'M99 passed')
  const orphan = clone(); for (const bl of Object.values(orphan.D2.seats)) for (const b of bl) b.steps = b.steps.filter((m) => m !== 'M3')
  t('the check fires: a brief step no seat names is refused (positive control)', scopeGaps(orphan, ledger, briefs).some((g) => /no D2 seat names D2\.M3/.test(g)), 'an unowned M3 passed')
  const { D13: _gone, ...noD13 } = scopes
  t('the check fires: a brief with no scopes entry is refused (positive control)', scopeGaps(noD13, ledger, briefs).some((g) => /D13\.md has no scopes/.test(g)), 'no D13 passed')
  t('and an empty extraction is refused rather than reported clean (null control)', scopeGaps({}, {}, []).length > 0, 'nothing read, nothing refused')
})

console.log('-- The round driver: seats from the scopes, boxes, and the Prepare refusal')
// The round-9 driver (readiness PR R1). `audit-find.js` dispatches one finder per
// seat of dev/audit/config/scopes.json (not planSeats' rotation over the ledger)
// on the box (cloud container) the DISPATCH block assigns it. It refuses the
// round in Prepare unless tools/audit/check_scopes.py exits 0 at the baseline.
// Driven, not grepped: the script body runs against stubbed agent()/pipeline().
await block('the scoped round driver', async () => {
  const rd = fs.readFileSync(path.join(STAY, 'audit-find.js'), 'utf8')
  const scopes = JSON.parse(fs.readFileSync(at('dev/audit/config/scopes.json'), 'utf8'))
  const ledger = JSON.parse(fs.readFileSync(at('dev/audit/config/rotation.json'), 'utf8'))
  const dimsIn = quotedDims
  const grab = (re) => { const m = re.exec(rd); return m ? dimsIn(m[1]) : [] }
  const shell = fs.readFileSync(at('tools/audit/prepare_baseline.sh'), 'utf8')
  const L = {
    dims: grab(/const DIMS = \[([^\]]*)\]/),
    isolated: grab(/const ISOLATED = new Set\(\[([^\]]*)\]/),
    api: grab(/const API_DIMS = new Set\(\[([^\]]*)\]/),
    baseline: ((/^ISOLATED_DIMS="([^"]*)"/m.exec(shell) ?? [, ''])[1]).split(/\s+/).filter(Boolean),
    briefs: briefListing().filter(([f]) => isBriefFile(f)).map(([f]) => f.slice(0, -3)).sort(),
  }
  // R7-INSTR-01 (#1477): every brief is in DIMS, and the worktree lists agree
  // with prepare_baseline.sh, whose own comment says a seat editing one edits both.
  const listGaps = (s) => {
    const gaps = []
    for (const k of ['dims', 'isolated', 'api', 'baseline', 'briefs']) if (!s[k]?.length) gaps.push(`${k} not found (an empty extraction is a gap, never an exemption)`)
    if (gaps.length) return gaps
    for (const d of s.briefs) if (!s.dims.includes(d)) gaps.push(`briefs/${d}.md has no DIMS entry`)
    for (const d of s.dims) if (!s.briefs.includes(d)) gaps.push(`DIMS names ${d}, which has no brief`)
    for (const d of s.dims) if (s.dims.indexOf(d) !== s.dims.lastIndexOf(d)) gaps.push(`DIMS names ${d} twice`)
    for (const d of s.isolated) if (!s.dims.includes(d)) gaps.push(`ISOLATED names ${d}, which DIMS does not`)
    for (const d of s.api) if (!s.isolated.includes(d)) gaps.push(`API_DIMS names ${d}, which ISOLATED does not (its history needs a worktree with .git)`)
    const known = s.baseline.filter((d) => s.dims.includes(d) || s.briefs.includes(d))
    if ([...known].sort().join(',') !== [...s.isolated].sort().join(',')) gaps.push(`prepare_baseline.sh ISOLATED_DIMS [${known}] != audit-find.js ISOLATED [${s.isolated}]`)
    return gaps
  }
  // A dimension in ISOLATED_DIMS with neither a brief nor a DIMS entry is one a
  // pull request is landing: the graders merge first (CI grades with the
  // base's copies). So the list leads the driver by one merge. Only that case
  // is tolerated; a brief or a DIMS entry makes the dimension compared.
  const pending = L.baseline.filter((d) => !L.dims.includes(d) && !L.briefs.includes(d))
  const lg = listGaps(L)
  t("every dimension brief is in the round driver's DIMS, and its worktree lists agree", L.briefs.length >= 15 && lg.length === 0, lg.join('; '))
  t('the check fires: a DIMS list that stops short of a brief is refused (positive control)', listGaps({ ...L, dims: L.dims.filter((d) => d !== 'D13') }).length > 0, 'a schedule missing D13 passed')
  t('the check fires: the two worktree lists drifting apart is refused (positive control)', listGaps({ ...L, baseline: L.baseline.filter((d) => d !== 'D13') }).length > 0, 'the lists may disagree')
  t(`ISOLATED_DIMS may lead the driver only by a dimension with no brief and no DIMS entry (pending: ${pending.join(', ') || 'none'})`,
    listGaps({ ...L, baseline: [...L.baseline, 'D2'] }).length > 0 && listGaps({ ...L, baseline: [...L.baseline, 'D99'] }).length === 0 && listGaps({ ...L, baseline: [...L.baseline, 'D99'], briefs: [...L.briefs, 'D99'], dims: [...L.dims, 'D99'] }).some((g) => /ISOLATED_DIMS/.test(g)), 'a declared or briefed dimension was tolerated, or a pending one refused')
  t('and an empty extraction is refused rather than reported clean (null control)', listGaps({ dims: [], isolated: [], api: [], baseline: [], briefs: [] }).length > 0, 'nothing read, nothing refused')

  // Two more readers of one thing each: the round directory both drivers write
  // and fold_ledger.py reads, and the list Prepare copies over the baseline,
  // which prepare_baseline.sh copies too. Every driver declares both now, so an
  // undeclared constant is a gap, never a pass (#2268: a pin armed on the
  // declaration it grades passes the driver that drops it).
  const vsrcRD = fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8')
  const roundDir = (src) => (/^const ROUND_DIR = `([^`]*)`/m.exec(src) ?? [])[1]
  const foldRead = (/f"(dev\/audit\/rounds\/round)\{rnd\}"/.exec(fs.readFileSync(at('tools/audit/fold_ledger.py'), 'utf8')) ?? [])[1]
  const dirGaps = (find, verify, fold) => {
    if (find === undefined) return ['audit-find.js declares no ROUND_DIR (an undeclared constant is a gap)']
    const gaps = []
    if (!fold) gaps.push('no directory read off fold_ledger.py (an empty extraction is a gap)')
    else if (find !== `${fold}\${round}`) gaps.push(`audit-find.js ROUND_DIR ${find} is not where fold_ledger.py reads (${fold}<N>)`)
    if (find !== verify) gaps.push(`audit-find.js ROUND_DIR ${find} != audit-verify.js ROUND_DIR ${verify}`)
    return gaps
  }
  const dg = dirGaps(roundDir(rd), roundDir(vsrcRD), foldRead)
  t(`both drivers write where fold_ledger.py reads (${roundDir(rd) ?? 'not declared'})`, dg.length === 0, dg.join('; '))
  t('the check fires: a finder writing the old home while verify reads the new is refused (positive control)',
    dirGaps('tools/audit/round${round}', 'dev/audit/rounds/round${round}', 'dev/audit/rounds/round').length === 2 && dirGaps('dev/audit/rounds/round${round}', 'dev/audit/rounds/round${round}', undefined).length > 0, 'passed')
  const norm = (xs) => [...xs].map((x) => x.replace(/\/+$/, '')).sort()
  const curFind = (/^const CURRENT = \[([^\]]*)\]/m.exec(rd) ?? [])[1]
  const curShell = (/^CURRENT_PATHS="([^"]*)"/m.exec(shell) ?? [])[1]
  const curGaps = (f, s) => {
    if (f === undefined || s === undefined) return [`CURRENT ${f === undefined ? 'undeclared in audit-find.js' : ''}${s === undefined ? ' CURRENT_PATHS undeclared in prepare_baseline.sh' : ''} (an undeclared list is a gap)`]
    let lit = []
    try { lit = JSON.parse('[' + f.replaceAll("'", '"') + ']') } catch { return [`audit-find.js CURRENT is not a list of string literals: [${f}]`] }
    const a = norm(lit), b = norm(s.split(/\s+/).filter(Boolean))
    if (!a.length || !b.length) return ['an empty CURRENT list (an empty extraction is a gap)']
    return J(a) === J(b) ? [] : [`audit-find.js CURRENT ${J(a)} != prepare_baseline.sh CURRENT_PATHS ${J(b)}`]
  }
  const cg = curGaps(curFind, curShell)
  t(`audit-find.js CURRENT is prepare_baseline.sh's CURRENT_PATHS (${curFind === undefined || curShell === undefined ? 'not both declared' : 'both declared'})`, cg.length === 0, cg.join('; '))
  t('the check fires: CURRENT narrowed to tools/audit/ alone is refused (positive control)', curGaps("'tools/audit/'", 'tools/audit dev/audit/config').length > 0 && curGaps("'tools/audit/'", 'tools/audit').length === 0, 'passed')
  t('...and an undeclared ROUND_DIR or CURRENT is refused, not passed (#2268)', dirGaps(undefined, roundDir(vsrcRD), foldRead).length > 0 && curGaps(undefined, curShell).length > 0 && curGaps(curFind, undefined).length > 0, 'passed')

  // The dispatch block, evaluated alone: it uses nothing outside itself.
  const blk = rd.match(/\/\/ DISPATCH:BEGIN[\s\S]*?\/\/ DISPATCH:END/)
  t('the dispatch block is delimited in audit-find.js', !!blk, 'no DISPATCH:BEGIN..END block')
  if (!blk) return
  t('the dispatch block draws on no randomness and no clock', !/Math\.random|Date\b|performance\.now|crypto/.test(blk[0]), 'found one')
  t('and no planSeats: seats come from the scopes, not a rotation over the ledger', !/planSeats/.test(rd), 'audit-find.js still names planSeats')
  const D = new Function(`${blk[0]}\nreturn { seatsFromScopes, BOXES, CHROMIUM, boxGaps, pairedDimsOf: typeof pairedDimsOf === 'function' ? pairedDimsOf : undefined, ownerOnlyOf: typeof ownerOnlyOf === 'function' ? ownerOnlyOf : undefined, carryOf: typeof carryOf === 'function' ? carryOf : undefined, seatCarry: typeof seatCarry === 'function' ? seatCarry : undefined, standing: typeof standing === 'function' ? standing : undefined, seatCounts: typeof seatCounts === 'function' ? seatCounts : undefined, denominatorGaps: typeof denominatorGaps === 'function' ? denominatorGaps : undefined }`)()
  // The denominator is unconditional (COMMON.md; tvofi 2026-11-13): the schema's
  // coverage rows require it AND the driver enforces it. Each half is read from
  // its own file, so dropping `enumerator` from the schema and the driver's
  // inlined copy together is refused here, not read as a switch turned off.
  const cov = JSON.parse(fs.readFileSync(at('dev/audit/config/finding.schema.json'), 'utf8')).properties?.coverage?.items?.required ?? []
  const denomKeys = ['enumerator', 'universe', 'examined', 'not_reached', 'redispatched']
  t(`the finder report schema's coverage rows require the denominator (${denomKeys.join(', ')})`, denomKeys.every((k) => cov.includes(k)), J(cov))
  t('...and the driver enforces it (carryOf, seatCarry, denominatorGaps in the DISPATCH block)',
    [D.carryOf, D.seatCarry, D.denominatorGaps].every((f) => typeof f === 'function'), `exported: ${['carryOf', 'seatCarry', 'denominatorGaps'].filter((k) => typeof D[k] === 'function')}`)
  // The seat ids and boxes below are read off the committed scopes and the
  // DISPATCH block, never named here. A re-cut of either (round 10 gave every
  // dimension three seats) must not turn a control into a test of old names.
  // Every dimension runs every round (tvofi 2026-11-13). D5, D6, D11 and D13 were
  // the last on a cadence. So the driver declares none: no table or predicate
  // that could take a dimension out of a round. The driven half is below
  // (`a round no earlier override named dispatches every seat`).
  t('the driver declares no cadence: no CADENCE, EVERY_DIM_ROUNDS or activeIn, and no seat filtered by round',
    !/\b(CADENCE|EVERY_DIM_ROUNDS|activeIn)\b/.test(rd) && !/DIMS\.filter\(/.test(rd), 'audit-find.js still names one')
  const allIds = L.dims.flatMap((d) => D.seatsFromScopes(scopes, d).map((s) => s.id))
  const allFileSeats = Object.entries(scopes).filter(([k]) => !k.startsWith('_')).flatMap(([d, x]) => Object.keys(x.seats).map((k) => `${d}-${k}`))
  t('one seat per scopes.json seat, id <dim>-s<n>, nothing added or dropped', J(allIds) === J(allFileSeats), `${allIds.length} vs ${allFileSeats.length}`)
  // A public run dispatches, boxes and records every dimension but the
  // owner-only ones ('the owner-only dimensions' below holds that half), so
  // every control from here on reads the public seats.
  const ownDims = new Set(typeof D.ownerOnlyOf === 'function' ? D.ownerOnlyOf(scopes) : [])
  const isPublic = (id) => !ownDims.has(String(id).split('-')[0])
  const ids = allIds.filter(isPublic), fileSeats = allFileSeats.filter(isPublic), pubDims = L.dims.filter(isPublic)
  // A seat whose blocks name different steps: its deep focus is their union in
  // the brief's order, not the first block's.
  const multi = L.dims.flatMap((d) => D.seatsFromScopes(scopes, d)).find((s) => s.blocks.length > 1 && new Set(s.blocks.map((b) => J(b.steps))).size > 1)
  const union = multi ? scopes[multi.dim].steps.filter((m) => multi.blocks.some((b) => (b.steps ?? []).includes(m))) : null
  t(`a seat's deep focus is every step its blocks name, in the brief's order (${multi?.id ?? 'no seat'} has ${multi?.blocks.length ?? 0} blocks)`,
    !!multi && J(multi.steps) === J(union) && multi.blocks.every((b) => b.steps.every((m) => multi.steps.includes(m))), J(multi))
  t('the same scopes dispatch the same seats (a relaunch replays)', J(D.seatsFromScopes(scopes, 'D1')) === J(D.seatsFromScopes(JSON.parse(JSON.stringify(scopes)), 'D1')), 'differs')
  const bg = D.boxGaps(D.BOXES, ids)
  const heavy = Object.values(D.BOXES).reduce((n, b) => n + b.heavy.length, 0)
  console.log(`  boxes  ${Object.keys(D.BOXES).length} box(es), ${ids.length} seat(s), ${heavy} compute-heavy`)
  t('every seat is on exactly one box, at most three compute-heavy per box, the Chromium seat alone', bg.length === 0, bg.join('; '))
  const move = (from, to, seat, kind = 'heavy') => { const B = JSON.parse(JSON.stringify(D.BOXES)); B[from][kind] = B[from][kind].filter((s) => s !== seat); B[to][kind].push(seat); return B }
  const boxOf = (s) => Object.keys(D.BOXES).find((b) => [...D.BOXES[b].heavy, ...D.BOXES[b].light].includes(s))
  const full = Object.keys(D.BOXES).find((b) => D.BOXES[b].heavy.length === 3)
  const donor = Object.keys(D.BOXES).find((b) => b !== full && D.BOXES[b].heavy.length)
  t(`the check fires: a fourth heavy seat on a box is refused (positive control: ${donor} -> ${full})`,
    !!full && !!donor && D.boxGaps(move(donor, full, D.BOXES[donor].heavy[0]), ids).some((g) => g.startsWith(`${full} runs 4`)), 'four heavy passed')
  const chrome = [...D.CHROMIUM][0], chromeBox = boxOf(chrome)
  const lightBox = Object.keys(D.BOXES).find((b) => b !== chromeBox && D.BOXES[b].light.some((s) => !D.CHROMIUM.has(s)))
  t('the check fires: a seat beside the Chromium seat is refused (positive control)',
    !!chromeBox && !!lightBox && D.boxGaps(move(lightBox, chromeBox, D.BOXES[lightBox].light.find((s) => !D.CHROMIUM.has(s)), 'light'), ids).some((g) => /Chromium/.test(g)), 'Chromium shared')
  const last = ids.at(-1) ?? 'D1-s1'
  const ghost = last.replace(/s(\d+)$/, (_, n) => `s${Number(n) + 1}`)
  t(`the check fires: a seat on no box, or a box naming a seat the scopes lack, is refused (positive control: ${last}, ${ghost})`,
    !ids.includes(ghost) && D.boxGaps(D.BOXES, ids.filter((s) => s !== last)).some((g) => g.includes(`${last}, which the scopes`)) && D.boxGaps(D.BOXES, [...ids, ghost]).some((g) => g.includes(`${ghost} is in 0`)), 'passed')
  const twice = JSON.parse(JSON.stringify(D.BOXES)); twice[Object.keys(D.BOXES).find((b) => b !== boxOf(last))].light.push(last)
  t('the check fires: a seat listed on two boxes is refused (positive control)', D.boxGaps(twice, ids).some((g) => g.includes(`${last} is in 2 box`)), J(D.boxGaps(twice, ids)))
  const dup = JSON.parse(JSON.stringify(D.BOXES)); dup[boxOf(last)].light.push(last)
  t('the check fires: a seat listed twice in one box is refused (positive control)', D.boxGaps(dup, ids).some((g) => g.includes(`${last} is in 2 box`)), J(D.boxGaps(dup, ids)))
  t('and an empty extraction is refused rather than reported clean (null control)', D.boxGaps({}, []).length > 0, 'nothing read, nothing refused')

  // The whole driver, stubbed.
  const i0 = rd.indexOf('export const meta')
  const rbody = rd.slice(0, i0) + rd.slice(rd.indexOf('\n}\n', i0) + 3)
  // One worktree per isolated seat, each its own path, so a seat handed the
  // export (or another seat's tree) is visible in its prompt.
  const isoDims = new Set(L.isolated)
  const PREP = { exportDir: '/x', worktrees: Object.fromEntries(fileSeats.filter((id) => isoDims.has(id.split('-')[0])).map((id) => [id, `/w/${id}`])), python: 'py', rotation_ok: true, scopes_ok: true, scopes_rc: 0, scopes_out: 'ok' }
  // A closed denominator for a seat: one row per step it owns, every carried item answered examined.
  const closed = (id, args) => {
    const baseId = String(id).replace(/-twin$/, '')
    const seat = D.seatsFromScopes(args.scopes, baseId.split('-')[0]).find((x) => x.id === baseId)
    if (!seat) return []
    const carry = D.seatCarry(args.rotation, args.round, seat)
    return seat.steps.map((m) => ({ step: `${seat.dim}.${m}`, enumerator: 'stub-enumerator', universe: 1, examined: 1, not_reached: [], redispatched: carry.filter((c) => c.step === m).map((c) => ({ item: c.id, state: 'examined' })), evidence: 'stub' }))
  }
  const drive = async (args, { prep = {}, report = () => ({}), nullSeats = [], leadsOut = {}, gather, collected = () => {}, src = rbody } = {}) => {
    const calls = []
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, model: o.model, prompt, schema: o.schema })
      if (o.label === 'prepare') return { ...PREP, ...prep }
      if (o.label === 'gather' && gather) return gather(prompt)
      if (o.label === 'gather') return { reports: Object.fromEntries(fileSeats.map((id) => [id, { dimension: id.split('-')[0], report_path: `/r/${id}`, coverage: closed(id, args), unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [], ...report(id) }])), absent_boxes: [] }
      if (o.label === 'leads') return { report_path: '/r/leads', findings: [], non_findings: [], harnesses: [], converted: [], closed: [], ...leadsOut }
      if (nullSeats.includes(o.label)) return null
      if (o.label === 'intake') return { branch: 'b', registered: [], rejected: [] }
      if (o.label === 'quiet') return { quiet_path: '/q', d3_confirmed: [] }
      if (o.label.startsWith('collect-')) collected(prompt)
      if (o.label.startsWith('collect-')) return { branch: 'b', commit: 'c' }
      return { dimension: o.label.split('-')[0], report_path: `/r/${o.label}`, coverage: closed(o.label, args), unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [], ...report(o.label) }
    }
    const fn = new Function('agent', 'log', 'phase', 'pipeline', 'args', `return (async () => { ${src} })()`)
    let out, error = ''
    const logs = []
    try { out = await fn(agent, (m) => logs.push(m), () => {}, (items, f) => Promise.all(items.map((x) => f(x))), args) } catch (e) { error = e.message }
    return { out, error, logs, calls, labels: calls.map((c) => c.label) }
  }
  const isFinder = isFinderLabel
  const base = { round: 9, baseline: 'b', repo: '/r', rotation: ledger, scopes }
  const r9 = await drive(base)
  const finders = r9.labels.filter(isFinder)
  console.log(`  drive  round 9 dispatched ${finders.length} finder seat(s)`)
  t('round 9 dispatches exactly the scopes.json seats, one agent each', J([...finders].sort()) === J([...fileSeats].sort()) && r9.error === '', r9.error || J(finders))
  t('...after Prepare, which runs check_scopes.py at the baseline', r9.labels[0] === 'prepare' && /tools\/audit\/check_scopes\.py --repo \/r --ref b\b/.test(r9.calls[0].prompt), r9.calls[0]?.prompt?.slice(0, 120))
  const refusedBy = async (prep) => { const r = await drive(base, { prep }); return { error: r.error, finders: r.labels.filter(isFinder).length } }
  const rc1 = await refusedBy({ scopes_rc: 1, scopes_out: 'FAIL D1 mode=cells' })
  t('Prepare refuses the round when check_scopes.py exits non-zero, before any finder', /check_scopes\.py --ref b exited 1/.test(rc1.error) && rc1.finders === 0, J(rc1))
  const rcNone = await refusedBy({ scopes_rc: undefined })
  t('...and when the exit status was not read at all (an absent rc is not a pass)', /exited undefined/.test(rcNone.error) && rcNone.finders === 0, J(rcNone))
  const rcText = await refusedBy({ scopes_rc: '0' })
  t('...and when it came back as text rather than the integer the shell returned', rcText.error !== '' && rcText.finders === 0, J(rcText))
  const notOk = await refusedBy({ scopes_ok: false, scopes_note: 'differs' })
  t('a scopes table that is not the committed file stops the round before any finder', /not the committed (tools\/audit|dev\/audit\/config)\/scopes\.json/.test(notOk.error) && notOk.finders === 0, J(notOk))
  const rotBad = await refusedBy({ rotation_ok: false, rotation_note: 'differs' })
  t('a ledger that is not the committed file stops the round before any finder', /not the committed (tools\/audit|dev\/audit\/config)\/rotation\.json/.test(rotBad.error) && rotBad.finders === 0, J(rotBad))
  t('a round with no scopes, or no ledger, is refused', /args\.scopes is required/.test((await drive({ ...base, scopes: undefined })).error) && /args\.rotation is required/.test((await drive({ ...base, rotation: undefined })).error), 'did not throw')
  const short = JSON.parse(JSON.stringify(scopes)); delete short.D1.seats[Object.keys(short.D1.seats).at(-1)]
  const sh = await drive({ ...base, scopes: short })
  t('scopes the boxes do not match are refused before Prepare', /boxes and args\.scopes disagree/.test(sh.error) && sh.labels.length === 0, sh.error || J(sh.labels))

  // Per container: a box runs its own seats and pushes its evidence; intake
  // gathers every box. The box driven is the one holding D14-s1, read off BOXES.
  const bx = boxOf('D14-s1')
  const bxSeats = [...D.BOXES[bx].heavy, ...D.BOXES[bx].light]
  const bxIso = bxSeats.filter((s) => isoDims.has(s.split('-')[0]))
  const outsider = fileSeats.find((s) => isoDims.has(s.split('-')[0]) && !bxSeats.includes(s))
  const b8 = await drive({ ...base, box: bx })
  t(`box ${bx} runs exactly its seats, collects, and does not run intake`, J(b8.labels.filter(isFinder).sort()) === J([...bxSeats].sort()) && b8.labels.includes(`collect-${bx}`) && !b8.labels.includes('intake'), J(b8.labels))
  const b8prep = b8.calls[0]?.prompt ?? ''
  t(`...and Prepare makes a worktree for each of that box's isolated seats only (${bxIso.join(', ')}; not ${outsider})`,
    bxIso.length > 0 && b8prep.includes(bxIso.join(', ')) && !!outsider && !b8prep.split(/[^A-Za-z0-9-]/).includes(outsider), b8prep.slice(0, 300))
  const gi = await drive({ ...base, from: 'intake' })
  t('from "intake" runs no finder, gathers every box, then intake', gi.labels.filter(isFinder).length === 0 && gi.labels.includes('gather') && gi.labels.at(-1) === 'intake', J(gi.labels))
  // R10-TICK (e, h): one gatherer per box, each reply read for its own box's
  // seats only, and a reply that is JSON text parsed rather than trusted or
  // dropped. Round 10's one gatherer returned 45 reports in one reply, cut off.
  const gathers = gi.calls.filter((c) => c.label === 'gather')
  const seatBoxes = Object.keys(D.BOXES).filter((b) => D.BOXES[b].heavy.length + D.BOXES[b].light.length)
  t(`from "intake" gathers once per box, each prompt naming its own box (${seatBoxes.length} boxes)`,
    gathers.length === seatBoxes.length && seatBoxes.every((b) => gathers.filter((c) => c.prompt.includes(`reports-${b}.json`)).length === 1), J(gathers.map((c) => (/reports-(B\d+)\.json/.exec(c.prompt) ?? [])[1])))
  const rep = (id) => ({ dimension: id.split('-')[0], report_path: `/r/${id}`, coverage: closed(id, base), unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [] })
  const boxIn = (prompt) => (/reports-(B\d+)\.json/.exec(prompt) ?? [])[1]
  const own = (b) => Object.fromEntries([...D.BOXES[b].heavy, ...D.BOXES[b].light].map((id) => [id, rep(id)]))
  const cutBox = bx
  const cut = await drive({ ...base, from: 'intake' }, { gather: (pr) => { const b = boxIn(pr); return b === cutBox ? { reports: J(own(b)).slice(0, 40), absent_boxes: [] } : { reports: own(b), absent_boxes: [] } } })
  t(`a box whose reply is cut off leaves exactly its own seats missing, and intake is refused (${cutBox}: ${bxSeats.length} seats)`,
    J([...(cut.out?.missing ?? [])].sort()) === J([...bxSeats].sort()) && !cut.labels.includes('intake'), J(cut.out?.missing))
  const asText = await drive({ ...base, from: 'intake' }, { gather: (pr) => { const b = boxIn(pr); return { reports: J(own(b)), absent_boxes: J([]) } } })
  t('a box reply returned as JSON text is parsed: every seat reported, intake runs (null control for the cut-off arm)',
    J(asText.out?.missing ?? null) === J([]) && asText.labels.at(-1) === 'intake', J(asText.out?.missing))
  const elsewhere = (b) => Object.fromEntries(Object.entries(own(b)).map(([id, r]) => [id, { ...r, report_path: '/elsewhere' }]))
  const stray = await drive({ ...base, from: 'intake' }, { gather: (pr) => { const b = boxIn(pr); return { reports: b === cutBox ? own(b) : { ...own(b), ...elsewhere(cutBox) }, absent_boxes: [] } } })
  const strayIp = stray.calls.find((c) => c.label === 'intake')?.prompt ?? ''
  t(`where two boxes report one seat, the box BOXES places it on wins (${cutBox}'s seats keep their own reports)`,
    J(stray.out?.missing ?? null) === J([]) && bxSeats.every((id) => strayIp.includes(`"${id}":"/r/${id}"`)) && !strayIp.includes('/elsewhere'), strayIp.slice(-300))
  const moved = await drive({ ...base, from: 'intake' }, { gather: (pr) => { const b = boxIn(pr); return { reports: b === cutBox ? {} : { ...own(b), ...elsewhere(cutBox) }, absent_boxes: [] } } })
  t(`...and a seat only another box reports (re-run on another container) is taken from it (${cutBox}'s seats reported)`,
    J(moved.out?.missing ?? null) === J([]) && bxSeats.every((id) => (moved.calls.find((c) => c.label === 'intake')?.prompt ?? '').includes(`"${id}":"/elsewhere"`)), J(moved.out?.missing))
  const strFind = await drive(base, { report: (l) => (l === 'D1-s2' ? { findings: J([{ id: 'D1-s2-01', scope: 'D1-s2', class_guess: 'P3', step: 'D1.M1', severity: 'low', title: 't' }]) } : {}) })
  t("a finder report whose findings came back as JSON text is read as its findings, not as none",
    /"id":"D1-s2-01"/.test(strFind.calls.find((c) => c.label === 'intake')?.prompt ?? ''), strFind.error || 'D1-s2-01 not registered')
  // The arm the case above is the null control for: the same findings cut off
  // mid-text are refused with the field named, and the seat is not reported,
  // never one that returned no findings.
  const cutFind = await drive(base, { report: (l) => (l === 'D1-s2' ? { findings: J([{ id: 'D1-s2-01', scope: 'D1-s2', class_guess: 'P3', step: 'D1.M1', severity: 'low', title: 't' }]).slice(0, 25) } : {}) })
  t('...and one whose findings came back cut off is a seat not reported, refused with the field named, and intake does not run',
    J(cutFind.out?.missing ?? null) === J(['D1-s2']) && !cutFind.labels.includes('intake') && cutFind.logs.some((m) => /^D1-s2's report: findings: .*does not parse.*not reported$/.test(m)),
    J({ missing: cutFind.out?.missing, error: cutFind.error, intake: cutFind.labels.includes('intake'), logs: cutFind.logs.filter((m) => m.includes('D1-s2')) }))
  const noBox = `B${Object.keys(D.BOXES).length + 1}`
  t(`an unknown box is refused (${noBox})`, !D.BOXES[noBox] && /is not one of/.test((await drive({ ...base, box: noBox })).error), `${noBox} accepted`)
  const both = await drive({ ...base, box: 'B1', from: 'intake' })
  t('box and from "intake" together are refused before Prepare', /exclusive/.test(both.error) && both.labels.length === 0, both.error || J(both.labels))
  // Rounds 11 and 13 are odd and no multiple of six: the rounds the retired
  // cadence (D5 and D6 every second round, D11 and D13 every third) left out.
  for (const r of [11, 13]) {
    const all = await drive({ ...base, round: r })
    const ran = [...new Set(all.labels.filter(isFinder).map((l) => l.split('-')[0]))]
    t(`a round no earlier override named dispatches every seat (round ${r}: ${ran.length} dimension(s) of ${pubDims.length}; D5, D6, D11, D13 among them)`,
      all.error === '' && J(all.labels.filter(isFinder).sort()) === J([...fileSeats].sort()) && ['D5', 'D6', 'D11', 'D13'].every((d) => ran.includes(d)), all.error || J(pubDims.filter((d) => !ran.includes(d))))
  }

  // The finder prompt: its cells, the wall, the fields.
  const p = (l) => r9.calls.find((c) => c.label === l)?.prompt ?? ''
  t("each finder is told its seat's cells, how to list them, and to write leads outside them",
    finders.every((l) => p(l).includes(`--seat ${l}`) && p(l).includes(`finder seat ${l}`) && /record a lead/.test(p(l))), finders.filter((l) => !p(l).includes(`--seat ${l}`)).join(', '))
  t("each finder's prompt carries its own seat's blocks from scopes.json",
    finders.every((l) => { const [d, k] = l.split('-'); return p(l).includes(J(scopes[d].seats[k])) }), finders.filter((l) => { const [d, k] = l.split('-'); return !p(l).includes(J(scopes[d].seats[k])) }).join(', '))
  t("an isolated seat works in its own worktree, and an export seat in the export (D0-s2 and D14-s3 vs D5-s1)",
    p('D0-s2').includes('Work only in /w/D0-s2 ') && p('D14-s3').includes('Work only in /w/D14-s3 ') && p('D5-s1').includes('Work only in /x ') && !p('D0-s2').includes('/w/D0-s1'), [p('D0-s2'), p('D5-s1')].map((q) => (/Work only in (\S+)/.exec(q) ?? [])[1]).join(' | '))
  // Read off the file's blocks directly, the multi-block seat above among them.
  const owns = (l) => { const [d, k] = l.split('-'); const named = new Set(scopes[d].seats[k].flatMap((b) => b.steps)); return scopes[d].steps.filter((m) => named.has(m)).map((m) => `${d}.${m}`).join(', ') }
  t(`and exactly the steps its blocks name, each a deep focus (${multi?.id}: ${multi?.blocks.length} blocks)`,
    !!multi && owns(multi.id) === union.map((m) => `${multi.dim}.${m}`).join(', ') && finders.every((l) => p(l).includes(`Every step you own is a deep focus: ${owns(l)}.`)), finders.filter((l) => !p(l).includes(`deep focus: ${owns(l)}.`)).join(', '))
  const walled = (q) => /must not go looking for earlier findings/.test(q)
  const others = finders.filter((l) => !l.startsWith('D14-'))
  const d14 = finders.filter((l) => l.startsWith('D14-'))
  t(`D14's finders may read the class ledger and its instances' history, and are not told the wall forbids it (${d14[0]}, ${d14.at(-1)})`,
    d14.length > 0 && [d14[0], d14.at(-1)].every((l) => !walled(p(l)) && /(tools\/audit|dev\/audit\/config)\/bugclasses\.json/.test(p(l)) && /pre-fix commits/.test(p(l))), p(d14[0] ?? '').slice(0, 200))
  t('every other finder keeps the earlier-findings wall (null control)', others.length > 0 && others.every((l) => walled(p(l))), others.filter((l) => !walled(p(l))).join(', '))
  // D15's bundle is out of tree, so its path reaches a seat only from args; with
  // none, the seat is told why D15 stays open. The rest never see it.
  // Keyed on the brief, not on audit-find.js's BUNDLE_DIMS: a driver declaring
  // no bundle dimension, or the wrong one, is what these pins exist to refuse
  // (#2268). Which briefs take a bundle is a design choice written here: D15.md's
  // Inputs name one; no other brief does.
  const bundleDims = ['D15'].filter((d) => L.briefs.includes(d))
  const armed = bundleDims.length > 0
  const withBundle = await drive({ ...base, debug_bundle: '/o/diag.json', debug_export: '/o/export.json' })
  const pb = (l) => withBundle.calls.find((c) => c.label === l)?.prompt ?? ''
  const isBundle = (l) => bundleDims.includes(l.split('-')[0])
  const dB = finders.filter(isBundle)
  t(`once D15.md exists, its finders carry the named bundle and export, or are told D15 stays open for want of one (${armed ? dB.join(', ') : 'no D15 brief'})`,
    !armed || (dB.length > 0 && dB.every((l) => pb(l).includes('/o/diag.json') && pb(l).includes('/o/export.json') && /D15 stays open because no bundle was handed to this round/.test(p(l)))), pb(dB[0] ?? '').slice(0, 200) || 'no D15 finder')
  t('...and no other finder is handed the bundle (null control)', withBundle.error === '' && finders.filter((l) => !isBundle(l)).every((l) => !pb(l).includes('/o/diag.json')), withBundle.error || finders.filter((l) => !isBundle(l) && pb(l).includes('/o/diag.json')).join(', '))
  const two = await drive({ ...base, debug_bundle: ['install-1=/o/a.json', 'install-2=/o/b.json'] })
  t('every bundle of a list reaches the D15 finders, under its label', !armed || (two.error === '' && dB.length > 0 && dB.every((l) => { const q = two.calls.find((c) => c.label === l)?.prompt ?? ''; return q.includes('install-1=/o/a.json') && q.includes('install-2=/o/b.json') })), two.error || 'a bundle is missing')
  t('...and one relative path in the list refuses the run', !armed || /absolute paths/.test((await drive({ ...base, debug_bundle: ['install-1=/o/a.json', 'install-2=b.json'] })).error), 'accepted')
  t(`a relative bundle path is refused before Prepare (${armed ? 'D15 brief' : 'no D15 brief'})`, !armed || /absolute paths/.test((await drive({ ...base, debug_bundle: 'diag.json' })).error), 'accepted')
  // The schema the finder is held to by the runtime carries what the file does.
  const S = JSON.parse(fs.readFileSync(at('tools/audit/finding.schema.json'), 'utf8'))
  const fs0 = r9.calls.find((c) => isFinder(c.label))?.schema ?? {}
  const missReq = [...S.required.filter((k) => !(fs0.required ?? []).includes(k)), ...S.definitions.finding.required.filter((k) => !(fs0.properties?.findings?.items?.required ?? []).includes(k))]
  t("the finder's return schema requires every field finding.schema.json requires (scope, class_guess and leads among them)", fs0.required && missReq.length === 0, missReq.join(', '))
  // R10-TICK (g): the return schema IS the file's, $refs inlined, plus the
  // driver's report_path, so every enum and type intake validates reaches the
  // finder. Round 10's hand-kept copy lacked them: 35 of 44 box findings were
  // rejected at intake on form.
  const inlined = (o, defs) => (Array.isArray(o) ? o.map((x) => inlined(x, defs)) : o && typeof o === 'object'
    ? (Object.keys(o).length === 1 && typeof o.$ref === 'string' ? inlined(defs[o.$ref.split('/').pop()], defs)
      : Object.fromEntries(Object.entries(o).filter(([k]) => k !== '$schema' && k !== 'definitions').map(([k, v]) => [k, inlined(v, defs)]))) : o)
  const sameAsFile = (sch) => { const { report_path: _rp, ...props } = sch.properties ?? {}; return J({ ...sch, required: (sch.required ?? []).filter((k) => k !== 'report_path'), properties: props }) === J(inlined(S, S.definitions)) }
  t("the finder's return schema is finding.schema.json itself, $refs inlined, plus report_path (its enums and types reach the finder)",
    sameAsFile(fs0) && fs0.properties?.report_path?.type === 'string' && fs0.required.includes('report_path'), J(fs0).slice(0, 200))
  const handKept = JSON.parse(J(fs0)); delete handKept.properties.findings.items.properties.perturbation.properties
  t("the check fires: a return schema missing the file's expected_direction enum is refused (positive control)", !sameAsFile(handKept), 'a schema without the enum passed')

  // Intake: registers, never merges; a finding outside its seat is rejected by
  // the script with the reason; leads reach the one leads seat.
  const ip = r9.calls.find((c) => c.label === 'intake')?.prompt ?? ''
  t('intake registers without merging: no merge instruction, and it says the dedup is the judge\'s', !/Merge same-phenomenon|M-ids/.test(ip) && /do not merge/.test(ip) && /judge/.test(ip) && /finding\.schema\.json/.test(ip), ip.slice(0, 200))
  const F = (id, scope, cg = 'P3') => ({ id, scope, class_guess: cg, step: 'D1.M1', severity: 'low', title: id })
  // Each wrong finding is wrong in ONE way, so no predicate masks another:
  // Finding -02 has another seat's scope. Finding -03 has an unknown class. `D1-s1-03` has its own
  // scope but another seat's id. Findings -04 and -05 have a class id with junk after or before it.
  const wrong = await drive(base, { report: (l) => (l === 'D1-s2' ? { findings: [F('D1-s2-01', 'D1-s2'), F('D1-s2-02', 'D1-s1'), F('D1-s2-03', 'D1-s2', 'X9'), F('D1-s1-03', 'D1-s2'), F('D1-s2-04', 'D1-s2', 'P3x'), F('D1-s2-05', 'D1-s2', 'xP3')] } : {}) })
  const rej = (wrong.out?.rejected ?? []).map((r) => r.id)
  t('a finding carrying another seat as scope, or an unknown class guess, is rejected at intake; its sibling is registered',
    ['D1-s2-02', 'D1-s2-03'].every((id) => rej.includes(id)) && /"id":"D1-s2-01"/.test(wrong.calls.find((c) => c.label === 'intake')?.prompt ?? ''), J(wrong.out?.rejected))
  t("a finding scoped to its own seat but numbered under another seat's id is rejected (D1-s1-03 returned by D1-s2)",
    rej.includes('D1-s1-03') && /numbered under D1-s2/.test((wrong.out?.rejected ?? []).find((r) => r.id === 'D1-s1-03')?.reason ?? ''), J(wrong.out?.rejected))
  t('class_guess is anchored at both ends (P3x and xP3 rejected)', rej.includes('D1-s2-04') && rej.includes('D1-s2-05'), J(rej))
  t('...and exactly those five are rejected, the sibling registered (null control)', rej.length === 5 && !rej.includes('D1-s2-01'), J(rej))
  const gone = await drive(base, { nullSeats: ['D8-s2'] })
  t('a seat that never reports (null after one retry) refuses intake and is named missing',
    !gone.labels.includes('intake') && J(gone.out?.missing) === J(['D8-s2']) && gone.labels.filter((l) => l === 'D8-s2').length === 2, J({ missing: gone.out?.missing, intake: gone.labels.includes('intake') }))
  const qp = r9.calls.find((c) => c.label === 'quiet')?.prompt ?? ''
  t("D3's survivors are confirmed by a full gate under the lease before intake (D3.md step 3), once per round",
    r9.labels.filter((l) => l === 'quiet').length === 1 && r9.labels.indexOf('quiet') < r9.labels.indexOf('intake') && /GATE_SCOPE=full/.test(qp) && /gate_lock\.py take/.test(qp) && /survived the full gate/.test(ip), J(r9.labels.slice(-4)))
  t('...and never inside a box, which has not seen the other boxes (null control)', !b8.labels.includes('quiet'), J(b8.labels))
  t('no lead, no leads seat (null control)', !r9.labels.includes('leads'), J(r9.labels))
  // The lead's file is not a production path on purpose: codeowners_gap.py
  // reads a path quoted in a file that calls new Function as one a workflow
  // executes, so a production path here un-owns it (#1589's class).
  const withLead = await drive(base, { report: (l) => (l === 'D7-s1' ? { leads: [{ owner_seat: 'D1-s3', file: 'pkg/lead_fixture.py', symbol: 'lead_fixture:x', what: 'w' }] } : {}) })
  const lp = withLead.calls.find((c) => c.label === 'leads')?.prompt ?? ''
  t('a raised lead reaches the one leads seat, keyed by its owner seat, and is counted in the ledger',
    withLead.labels.filter((l) => l === 'leads').length === 1 && /"D1-s3":\[\{"owner_seat":"D1-s3"/.test(lp) && withLead.out?.rotation_round?.D7?.leads?.raised === 1, J(withLead.out?.rotation_round?.D7))
  const LF = (id, scope) => ({ id, scope, class_guess: 'new', step: 'D1.M1', severity: 'low', title: id })
  const conv = await drive(base, { report: (l) => (l === 'D7-s1' ? { leads: [{ owner_seat: 'D1-s3', file: 'pkg/lead_fixture.py', symbol: 'lead_fixture:x', what: 'w' }] } : {}),
    leadsOut: { findings: [LF('D1-s3-51', 'D1-s3'), LF('D1-51', 'D1'), LF('D1-s4-51', 'D1-s3')], converted: [{ raised_by: 'D7-s1', file: 'pkg/lead_fixture.py', symbol: 'lead_fixture:x', finding_id: 'D1-s3-51' }] } })
  const crej = (conv.out?.rejected ?? []).filter((r) => r.seat === 'leads').map((r) => r.id)
  const cip = conv.calls.find((c) => c.label === 'intake')?.prompt ?? ''
  t("a converted lead must carry a seat as scope and an id under it: D1-51 and D1-s4-51 rejected, D1-s3-51 registered from the lead",
    J(crej) === J(['D1-51', 'D1-s4-51']) && /"id":"D1-s3-51","seat":"D1-s3","scope":"D1-s3"[^}]*"from_lead":true/.test(cip) && conv.out?.rotation_round?.D7?.leads?.converted === 1, J({ crej, D7: conv.out?.rotation_round?.D7 }))
  const giLead = await drive({ ...base, from: 'intake' }, { report: (l) => (l === 'D7-s1' ? { leads: [{ owner_seat: 'D1-s3', file: 'pkg/lead_fixture.py', symbol: 'lead_fixture:x', what: 'w' }] } : {}) })
  const glp = giLead.calls.find((c) => c.label === 'leads')?.prompt ?? ''
  t('in a from "intake" run the leads seat is told the reports live on the box evidence branches, and a box run is not (null control)',
    /handoff\/audit-r9-find-<box>/.test(glp) && !/handoff\/audit-r9-find-<box>/.test(lp), glp.slice(-400))
  t('and the round\'s ledger entry names every active dimension, one step list per seat',
    Object.keys(r9.out?.rotation_round ?? {}).length === pubDims.length && r9.out.rotation_round.D1.seats.length === Object.keys(scopes.D1.seats).length, J(Object.keys(r9.out?.rotation_round ?? {})))

  // The denominator (COMMON.md; tvofi 2026-11-13): a report names what its steps
  // range over, how much it examined and what it left, and what the round before
  // left is the first work of this one. Each refusal has its null control here.
  await block('the denominator', async () => {
    const seat = { dim: 'D1', steps: ['M1', 'M2'] }
    const row = (m, o = {}) => ({ step: `D1.${m}`, enumerator: 'e', universe: 2, examined: 2, not_reached: [], redispatched: [], evidence: 'x', ...o })
    const ok = { coverage: [row('M1'), row('M2')] }
    const gaps = (rep, carry = []) => D.denominatorGaps(seat, rep, carry)
    const refuses = (name, rep, re, carry = []) => { const g = gaps(rep, carry); t(`denominatorGaps refuses ${name}`, g.length > 0 && g.some((x) => re.test(x)), J(g)) }
    t('denominatorGaps passes a closed report, one row per step (null control)', J(gaps(ok)) === J([]), J(gaps(ok)))
    refuses('a step with no row', { coverage: [row('M1')] }, /M2/)
    refuses('two rows for one step', { coverage: [row('M1'), row('M1'), row('M2')] }, /M1/)
    refuses('an empty enumerator', { coverage: [row('M1', { enumerator: ' ' }), row('M2')] }, /M1/)
    refuses('examined above universe', { coverage: [row('M1', { examined: 3 }), row('M2')] }, /M1/)
    refuses('a non-integer universe', { coverage: [row('M1', { universe: 1.5, examined: 1 }), row('M2')] }, /M1/)
    refuses('examined below universe with nothing listed not reached', { coverage: [row('M1', { examined: 1 }), row('M2')] }, /M1/)
    refuses('examined equal to universe with a not_reached list', { coverage: [row('M1', { not_reached: ['a'] }), row('M2')] }, /M1/)
    refuses('an absent coverage', {}, /M1/)
    const c1 = { id: 'C1', step: 'M1', item: 'x', age: 1, overdue: false }
    const withAns = (state) => ({ coverage: [row('M1', state ? { universe: 2, examined: state === 'examined' ? 2 : 1, not_reached: state === 'examined' ? [] : ['x'], redispatched: [{ item: 'C1', state }] } : {}), row('M2')] })
    refuses('a carried item left unanswered', ok, /C1/, [c1])
    t('...and passes it answered examined, or answered not_reached when not overdue and the counts close (null control)', J(gaps(withAns('examined'), [c1])) === J([]) && J(gaps(withAns('not_reached'), [c1])) === J([]), J([gaps(withAns('examined'), [c1]), gaps(withAns('not_reached'), [c1])]))
    refuses('an overdue carried item answered not_reached', withAns('not_reached'), /C1/, [{ ...c1, overdue: true }])
    t('...and passes the same overdue item answered examined (null control)', J(gaps(withAns('examined'), [{ ...c1, overdue: true }])) === J([]), J(gaps(withAns('examined'), [{ ...c1, overdue: true }])))

    const led = { D1: { steps: ['M1', 'M2', 'M3'], rounds: {
      9: { coverage: { M3: { enumerator: 'e', universe: 3, examined: 1, not_reached: ['a', 'b'] } } },
      10: { coverage: { M1: 'spot', M2: 'deep', M3: { enumerator: 'e', universe: 3, examined: 2, not_reached: ['a'] } }, unfinished: [{ step: 'D1.M2', what: 'left' }] } } } }
    const co = D.carryOf(led, 11, 'D1')
    t('carryOf at round 11 reads round 10: the whole step for M1, "a" aged 2 for M3, the unfinished entry for M2; nothing for deep M2, "b" not carried',
      co.length === 3 && co.filter((c) => c.step === 'M1').length === 1 && /whole step/.test(co.find((c) => c.step === 'M1')?.item ?? '') && co.find((c) => c.step === 'M3')?.item === 'a' && co.find((c) => c.step === 'M3')?.age === 2
      && co.filter((c) => c.step === 'M2').length === 1 && co.find((c) => c.step === 'M2')?.item === 'unfinished: left' && !co.some((c) => c.item === 'b'), J(co))
    const co10 = D.carryOf(led, 10, 'D1')
    t('...at round 10 it reads round 9 only: a and b, each aged 1', co10.length === 2 && co10.every((c) => c.step === 'M3' && c.age === 1) && J(co10.map((c) => c.item)) === J(['a', 'b']), J(co10))
    t('...and a dimension with no earlier round carries nothing (null control)', J(D.carryOf(led, 9, 'D1')) === J([]) && J(D.carryOf(led, 11, 'D2')) === J([]), J(D.carryOf(led, 9, 'D1')))

    const sc = D.seatCarry(led, 11, { dim: 'D1', steps: ['M3', 'M2'] })
    t('seatCarry numbers C1.. in order and keeps only the seat\'s steps', J(sc.map((c) => [c.id, c.step])) === J([['C1', 'M3'], ['C2', 'M2']]) && J(D.seatCarry(led, 11, { dim: 'D1', steps: ['M1'] }).map((c) => c.id)) === J(['C1']), J(sc))
    const ov = (rotate) => D.seatCarry({ D1: { ...led.D1, ...(rotate ? { rotate } : {}) } }, 11, { dim: 'D1', steps: ['M3'] })[0].overdue
    t('seatCarry marks the age-2 item overdue at bound 3, not at bound 4, not with no rotate', ov({ M3: { bound: 3 } }) === true && ov({ M3: { bound: 4 } }) === false && ov(undefined) === false, J([ov({ M3: { bound: 3 } }), ov({ M3: { bound: 4 } }), ov(undefined)]))

    // Driven: the real committed scopes and ledger at round 11.
    const b11 = { ...base, round: 11, debug_bundle: '/o/d.json' }
    const empty = await drive(b11, { report: (l) => (l === 'D1-s1' ? { coverage: [] } : {}) })
    t('a seat whose report carries no denominator is dispatched twice, then kept: it is open on every step, in the ledger too, and intake runs',
      empty.labels.filter((l) => l === 'D1-s1').length === 2 && J(empty.out?.missing) === J([]) && empty.labels.includes('intake') && J(Object.keys(empty.out?.open ?? {})) === J(['D1-s1'])
        && D.seatsFromScopes(scopes, 'D1').find((x) => x.id === 'D1-s1').steps.every((m) => empty.out.open['D1-s1'].some((x) => x.startsWith(`D1.${m}: `)) && empty.out.rotation_round.D1.unfinished.some((u) => u.step === m && u.what.startsWith('D1-s1: '))), J({ n: empty.labels.filter((l) => l === 'D1-s1').length, missing: empty.out?.missing, error: empty.error }))
    const full11 = await drive(b11)
    t('...and with the default stub every seat reports and intake runs (null control)', full11.error === '' && J(full11.out?.missing) === J([]) && full11.labels.includes('intake') && full11.labels.filter((l) => l === 'D1-s1').length === 1, J({ error: full11.error, missing: full11.out?.missing }))

    const fp = (l) => full11.calls.find((c) => c.label === l)?.prompt ?? ''
    t('a seat with carry (D4-s1, whose round-10 M1 was "spot") is told FIRST WORK with its C ids', fp('D4-s1').includes('FIRST WORK') && fp('D4-s1').includes('C1') && !fp('D4-s1').includes('handed your steps nothing not reached'), fp('D4-s1').slice(-400))
    const none = await drive({ ...b11, rotation: { ...ledger, D4: { ...ledger.D4, rounds: {} } } })
    const np = (l) => none.calls.find((c) => c.label === l)?.prompt ?? ''
    const d4 = none.labels.filter((l) => /^D4-s\d+$/.test(l))
    t('a dimension with no earlier round is told it was handed nothing, and no FIRST WORK (null control)', d4.length > 0 && d4.every((l) => np(l).includes('handed your steps nothing not reached') && !np(l).includes('FIRST WORK')), J(d4))

    // The ledger entry is the sum over the seats that own the step.
    const owners = (d, m) => D.seatsFromScopes(scopes, d).filter((x) => x.steps.includes(m)).map((x) => x.id)
    const [sd, sm] = pubDims.filter((d) => scopes[d]).flatMap((d) => scopes[d].steps.map((m) => [d, m])).sort((a, b) => owners(b[0], b[1]).length - owners(a[0], a[1]).length)[0]
    const led11 = full11.out?.rotation_round?.[sd]?.coverage?.[sm]
    const k = owners(sd, sm).length
    t(`the round's ledger coverage is exactly {enumerator, universe, examined, not_reached}, summed over the ${k} seat(s) owning ${sd}.${sm}`,
      J(Object.keys(led11 ?? {}).sort()) === J(['enumerator', 'examined', 'not_reached', 'universe']) && led11.universe === k && led11.examined === k && J(led11.not_reached) === J([]), J(led11))
    const s41 = D.seatsFromScopes(scopes, 'D4').find((x) => x.id === 'D4-s1')
    const carry41 = D.seatCarry(ledger, 11, s41)
    const m41 = carry41[0]?.step
    const answered = await drive(b11, { report: (l) => (l !== 'D4-s1' ? {} : { coverage: closed('D4-s1', b11).map((r) => (r.step !== `D4.${m41}` ? r : { ...r, examined: 0, universe: 1, not_reached: ['z'], redispatched: [...r.redispatched.filter((x) => x.item !== 'C1'), { item: 'C1', state: 'not_reached' }] })) }) })
    const nr = answered.out?.rotation_round?.D4?.coverage?.[m41]?.not_reached ?? []
    t('a carried item answered not_reached stays in the ledger under its original words, beside the seat\'s own not_reached',
      !!m41 && carry41[0].overdue === false && nr.includes('z') && nr.includes(carry41[0].item), J({ m41, nr, item: carry41[0]?.item, error: answered.error, missing: answered.out?.missing }))
    t('...and the default run keeps neither (null control)', !(full11.out?.rotation_round?.D4?.coverage?.[m41]?.not_reached ?? []).includes('z') && !(full11.out?.rotation_round?.D4?.coverage?.[m41]?.not_reached ?? []).includes(carry41[0]?.item), J(full11.out?.rotation_round?.D4?.coverage?.[m41]))

    // A step several seats own hands each of them every item the round before
    // left, and one of them holds its cell: that seat's answer decides it.
    const shared = pubDims.flatMap((d) => scopes[d].steps.map((m) => [d, m])).map(([d, m]) => {
      const ss = D.seatsFromScopes(scopes, d).filter((x) => x.steps.includes(m))
      return { d, m, ss, item: D.carryOf(ledger, 11, d).find((c) => c.step === m)?.item }
    }).filter((x) => x.ss.length > 1 && x.item)
    const sh = shared[0]
    const answeredBy = async (holders) => {
      const cid = Object.fromEntries((sh?.ss ?? []).map((s) => [s.id, D.seatCarry(ledger, 11, s).find((c) => c.step === sh.m && c.item === sh.item)?.id]))
      const r = await drive(b11, { report: (l) => (!cid[l] || holders.includes(l) ? {} : { coverage: closed(l, b11).map((x) => (x.step !== `${sh.d}.${sh.m}` ? x : { ...x, redispatched: x.redispatched.map((y) => (y.item === cid[l] ? { ...y, state: 'not_reached' } : y)) })) }) })
      return { error: r.error, missing: r.out?.missing, nr: r.out?.rotation_round?.[sh?.d]?.coverage?.[sh?.m]?.not_reached }
    }
    const last = sh?.ss.at(-1).id
    const held = await answeredBy([last]), none1 = await answeredBy([])
    t(`a carried item of a step ${sh?.ss.length} seats own (${sh?.d}.${sh?.m}) leaves the ledger once the seat holding its cell (${last}) examined it`,
      !!sh && held.error === '' && J(held.missing) === J([]) && J(held.nr) === J([]), J(held))
    t('...and stays, once, when no owner examined it (null control)', !!sh && none1.error === '' && J(none1.nr) === J([sh.item]), J(none1))

    // A short report that closes is taken; what it left stays open (tvofi 2026-12-31).
    const shortRep = { coverage: [row('M1', { examined: 1, not_reached: ['a'] }), row('M2')] }
    t('denominatorGaps passes a short row whose counts close', J(gaps(shortRep)) === J([]), J(gaps(shortRep)))
    const both1 = { coverage: [row('M1'), row('M2')], unfinished: [{ step: 'D1.M2', what: 'x' }] }
    t('denominatorGaps does not send back a step closed and unfinished: openOf lists it', J(gaps(both1)) === J([]), J(gaps(both1)))
    // A universe of 0 stands only where the enumerator, run for that seat, printed 0.
    const nothing = { coverage: [row('M1', { universe: 0, examined: 0 }), row('M2')] }
    const holds = (counts, rep = nothing) => (D.standing?.({ ...seat, id: 'D1-s1' }, rep, [], counts) ?? [{ what: 'no standing' }]).map((g) => g.what)
    t('a universe of 0 is not sent back, and holds the seat open where no enumerator run, or one printing lines, says otherwise',
      J(gaps(nothing)) === J([]) && holds({}).length === 1 && holds({ 'D1-s1': { M1: 3 } }).length === 1 && /prints 3/.test(holds({ 'D1-s1': { M1: 3 } })[0]) && holds({ 'D1-s2': { M1: 0 } }).length === 1, J([gaps(nothing), holds({})]))
    t('...and stands where it printed 0 for that seat (null control)', J(holds(D.seatCounts?.('D1-s1 M1 0\nD1-s1 M2 2'))) === J([]), J(holds(D.seatCounts?.('D1-s1 M1 0'))))
    t('a universe below what the enumerator prints holds the seat open', holds({ 'D1-s1': { M1: 2, M2: 5 } }, ok).length === 1 && holds({ 'D1-s1': { M1: 2, M2: 2 } }, ok).length === 0, J(holds({ 'D1-s1': { M1: 2, M2: 5 } }, ok)))

    // The blocker of the second review: a short first report, and nothing after it.
    const cutRows = (l) => (l !== 'D3-s1' ? {} : { coverage: closed(l, b11).map((r) => ({ ...r, universe: 2, examined: 1, not_reached: ['left-item'] })), findings: [{ id: 'D3-s1-01', scope: 'D3-s1', class_guess: 'new', step: 'D3.M1', severity: 'low', title: 't' }] })
    let asked = 0
    const once = await drive(b11, { report: cutRows, nullSeats: { includes: (l) => l === 'D3-s1' && asked++ > 0 } })
    const ip = (r) => r.calls.find((c) => c.label === 'intake')?.prompt ?? ''
    const openIds = (r) => Object.keys(r.out?.open ?? {})
    t('a short report is taken on one dispatch: its finding reaches intake and the seat is open, with what it left',
      once.labels.filter((l) => l === 'D3-s1').length === 1 && J(once.out?.missing) === J([]) && /"id":"D3-s1-01"/.test(ip(once)) && J(openIds(once)) === J(['D3-s1']) && once.out.open['D3-s1'].every((x) => /left-item/.test(x)) && /does not close while one is open/.test(ip(once)),
      J({ n: asked, missing: once.out?.missing, open: once.out?.open, error: once.error }))
    t('...while a full round lists nothing open and writes no box evidence (null control)', J(full11.out?.open) === J({}) && !full11.labels.some((l) => l.startsWith('collect-')) && !/does not close while one is open/.test(ip(full11)), J(full11.out?.open))
    t('...and a round that ran every box in one launch writes box evidence where something is left', once.labels.includes('collect-B14') && once.labels.indexOf('collect-B14') < once.labels.indexOf('intake'), J(once.labels.slice(-6)))

    // args.left relaunches the named seats only, with what they left.
    const give = { 'D3-s1': ['D3.M1: left-item'] }
    const again = await drive({ ...b11, box: 'B14', left: give })
    const ap = again.calls.find((c) => c.label === 'D3-s1')?.prompt ?? ''
    const cp = again.calls.find((c) => c.label === 'collect-B14')?.prompt ?? ''
    t('args.left dispatches only the named seats, told what they left, and the collector keeps the other entries',
      J(again.labels.filter(isFinder)) === J(['D3-s1']) && ap.includes('RELAUNCH:') && ap.includes('D3.M1: left-item') && /handoff\/audit-r11-find-B14/.test(ap) && /"D3-s2":\{/.test(cp) && /delete no file/.test(cp), J({ labels: again.labels, error: again.error }))
    const b14 = await drive({ ...b11, box: 'B14' })
    t('...and a box without it dispatches every seat of the box, with neither text (null control)', b14.labels.filter(isFinder).length === 2 && !b14.calls.some((c) => c.prompt.includes('RELAUNCH:') || /this is a relaunch/.test(c.prompt)), J(b14.labels))
    t('args.left naming no seat of the round is refused', /no seat of this round: D3-s9/.test((await drive({ ...b11, box: 'B14', left: { 'D3-s9': ['x'] } })).error), 'not refused')
    t('args.left naming no seat of the box, without args.box, or a seat with nothing left, is refused',
      /no seat of box B14/.test((await drive({ ...b11, box: 'B14', left: { 'D1-s1': ['x'] } })).error) && /takes args\.box/.test((await drive({ ...b11, left: give })).error) && /takes args\.box/.test((await drive({ ...b11, box: 'B14', left: { 'D3-s1': [] } })).error), 'not refused')

    // No report that came in is lost, whatever it lacks and whenever it came (the
    // third review's blockers 1 and 2). `script` gives a seat one reply per
    // dispatch, null for none; the box branch is what the collector was handed.
    const D3F = (n, title) => ({ id: `D3-s1-${n}`, scope: 'D3-s1', class_guess: 'new', step: 'D3.M1', severity: 'low', title })
    const cov = (o) => closed('D3-s1', b11).map((r, i) => (i ? r : { ...r, universe: 2, examined: 2, ...o }))
    const scripted = (replies, id = 'D3-s1') => { let n = 0; const at = () => replies[Math.min(n, replies.length - 1)]; return { nullSeats: { includes: (l) => l === id && at() === null && ++n > 0 }, report: (l) => { if (l !== id) return {}; const r = at(); n++; return r } } }
    const titles = (r) => [...(ip(r).split('The accepted findings: ')[1] ?? '').matchAll(/"id":"(D3-s1-\d+)"[^}]*?"title":"([^"]+)"/g)].map((m) => m[2]).sort()
    const written = (c) => { const m = /trailing newline\): (\{.*\})\. Commit and push/s.exec(c); return m ? JSON.parse(m[1]) : null }
    const boxFile = (r, b = 'B14') => written(r.calls.filter((x) => x.label === `collect-${b}`).at(-1)?.prompt ?? '')
    const bad = { coverage: cov({ examined: 1 }), findings: [D3F('01', 'first')] }
    for (const [what, first] of [['counts that do not close', bad], ['a step both closed and unfinished', { unfinished: [{ step: 'D3.M1', what: 'gate not run' }], findings: [D3F('01', 'first')] }], ['a universe of 0', { coverage: cov({ universe: 0, examined: 0 }), findings: [D3F('01', 'first')] }]]) {
      for (const [when, a] of [['', b11], [', deferred', { ...b11, defer: ['D3-s1'] }]]) {
        const r = await drive(a, scripted([first, null]))
        t(`a report with ${what}${when} keeps its finding, and its seat is open, in the ledger too`, J(titles(r)) === J(['first']) && J(openIds(r)) === J(['D3-s1']) && J(r.out?.missing) === J([]) && r.out.rotation_round.D3.unfinished.some((u) => u.step === 'M1'), J({ got: titles(r), open: r.out?.open, missing: r.out?.missing, error: r.error }))
      }
    }
    const re = await drive(b11, scripted([bad, { coverage: cov({}), findings: [D3F('01', 'second')] }]))
    t('a retry that numbers another finding 01 adds it, and the first keeps its id; closed, the seat is not open', J(titles(re)) === J(['first', 'second']) && /"id":"D3-s1-01"[^}]*"title":"first"/.test(ip(re)) && J(re.out?.open) === J({}), J({ got: titles(re), open: re.out?.open }))
    t('...and it was told why it runs again and what is kept', /RE-RUN: [^\n]*M1 examined 1 of 2[^\n]*D3-s1-01/.test(re.calls.filter((c) => c.label === 'D3-s1')[1]?.prompt ?? '') && !re.calls.filter((c) => c.label === 'D3-s1')[0].prompt.includes('RE-RUN:'), 'no RE-RUN text')
    t('a D5 seat of code only states 0 for M1 to M3: open without the count, whole with it',
      await (async () => { const zero = { report: (l) => (l !== 'D5-s3' ? {} : { coverage: closed(l, b11).map((r) => (r.step === 'D5.M4' ? r : { ...r, universe: 0, examined: 0 })) }) }
        const [un, counted] = [await drive(b11, zero), await drive(b11, { ...zero, prep: { seat_counts: 'D5-s3 M1 0\nD5-s3 M2 0\nD5-s3 M3 0\nD5-s3 M4 1' } })]
        return J(openIds(un)) === J(['D5-s3']) && J(counted.out?.open) === J({}) && counted.labels.filter((l) => l === 'D5-s3').length === 1 })(), 'the 0 was not read off the enumerator')

    // A relaunch, over a branch that holds finding 01.
    const firstRun = await drive({ ...b11, box: 'B14' }, scripted([{ coverage: cov({ examined: 1, not_reached: ['left-item'] }), findings: [D3F('01', 'first')] }]))
    const relaunch = async (replies, { drop = false } = {}) => {
      let file = boxFile(firstRun)
      const r = await drive({ ...b11, box: 'B14', left: give }, { ...scripted(replies), gather: () => ({ reports: file.reports, absent_boxes: [] }), collected: (prompt) => { if (!drop) file = written(prompt) } })
      const wrote = boxFile(r)
      return { r, wrote, in: (wrote?.reports?.['D3-s1']?.findings ?? []).map((f) => f.title).sort() }
    }
    for (const [what, replies, want, open] of [['nothing', [null], ['first'], true], ['counts that do not close, twice', [{ ...bad, findings: [D3F('01', 'later')] }], ['first', 'later'], true], ['a whole report without the earlier finding', [{ coverage: cov({}), findings: [D3F('02', 'later')] }], ['first', 'later'], false], ['a smaller universe', [{ findings: [D3F('02', 'later')] }], ['first', 'later'], true]]) {
      const x = await relaunch(replies)
      t(`a relaunch that returns ${what} leaves the earlier finding on the box branch, the seat ${open ? 'open' : 'closed'}`, J(x.in) === J(want) && (('D3-s1' in (x.r.out?.open ?? {})) === open) && !!x.wrote?.reports?.['D3-s2'], J({ in: x.in, open: x.r.out?.open, error: x.r.error }))
    }
    const lostRun = await relaunch([{ findings: [D3F('02', 'later')] }], { drop: true })
    t('a relaunch reads the branch back: a finding the push did not carry is collected again, then named and held open',
      lostRun.r.labels.filter((l) => l === 'collect-B14').length === 2 && J(lostRun.r.out?.lost) === J([{ seat: 'D3-s1', id: 'D3-s1-02' }]) && /D3-s1-02 is not on the box branch/.test(J(lostRun.r.out?.open)), J({ labels: lostRun.r.labels, lost: lostRun.r.out?.lost }))
    for (const [what, reply] of [['null', null], ['no branch', { reports: {}, absent_boxes: ['B14'] }], ['an entry cut off', { reports: { 'D3-s1': '{"cov' }, absent_boxes: [] }]]) {
      const r = await drive({ ...b11, box: 'B14', left: give }, { gather: () => reply })
      t(`a relaunch whose branch reads as ${what} runs no seat`, /no seat was run/.test(r.error) && !r.labels.some(isFinder), J({ error: r.error, labels: r.labels }))
    }
    t('a survivor the window did not gate relaunches no finder', /gated by from: "intake"/.test((await drive({ ...b11, box: 'B14', left: { 'D3-s1': ['D3.M3: survivor not gated: m (D3-s1-01)'] } })).error), 'a finder ran')

    // `open` is args.left's own shape: a missing seat is in it, and a twin's survivor is its twin's.
    const gone1 = await drive(b11, { nullSeats: ['D3-s1'] })
    t('a missing seat is open too, and its box evidence is written', J(gone1.out?.missing) === J(['D3-s1']) && J(gone1.out?.open) === J({ 'D3-s1': ['the whole seat: not reported'] }) && gone1.labels.includes('collect-B14'), J(gone1.out?.open))
    const noQuiet = await drive(b11, { nullSeats: ['quiet'] })
    t('a quiet window that returns nothing still leaves every box its evidence', /quiet window failed/.test(noQuiet.error) && noQuiet.labels.filter((l) => l.startsWith('collect-')).length === seatBoxes.length, J(noQuiet.labels.slice(-4)))
    const bare = await drive({ ...base, round: 11 })
    t('a round with no bundle leaves every D15 seat open with that reason, in the ledger too',
      J(openIds(bare)) === J(fileSeats.filter((x) => x.startsWith('D15-'))) && Object.values(bare.out.open).flat().every((x) => /no bundle was handed to this round$/.test(x)) && scopes.D15.steps.every((m) => bare.out.rotation_round.D15.unfinished.some((u) => u.step === m && u.what === 'no bundle was handed to this round')), J(bare.out?.open))
    const older = await drive({ ...b11 }, { prep: { seat_counts: 'D15-s1 M1 2' } })
    t('...and one that states fewer bundles than the register lists is open on them', J(openIds(older)) === J(['D15-s1']) && /its enumerator prints 2/.test(J(older.out.open)), J(older.out?.open))

    // A deferred seat: open only where it did not report whole.
    const gone11 = await drive({ ...b11, defer: ['D1-s1'] }, { nullSeats: ['D1-s1'] })
    const dSteps = D.seatsFromScopes(scopes, 'D1').find((x) => x.id === 'D1-s1').steps
    const whole = (r, d = 'D1', steps = dSteps) => steps.every((m) => (r.out?.rotation_round?.[d]?.coverage?.[m]?.not_reached ?? []).includes('the whole step'))
    t("a deferred seat's steps are recorded not reached, it is listed open and intake is told the round stays open", dSteps.length > 0 && whole(gone11) && !whole(full11) && J(openIds(gone11)) === J(['D1-s1']) && /deferred to a catch-up batch[^`]*Their steps stand not reached, and the round does not close while one is open/.test(ip(gone11)), J(gone11.out?.open))
    const there = await drive({ ...b11, defer: ['D1-s1'] })
    t('...and a deferred seat that did report whole is neither (null control)', !whole(there) && J(there.out?.open) === J({}), J(there.out?.open))
    const b13 = { ...b11, round: 13 }
    const twinPrep13 = { ...PREP, worktrees: { ...PREP.worktrees, ...Object.fromEntries(Object.entries(PREP.worktrees).map(([k, v]) => [`${k}-twin`, `${v}-twin`])) } }
    const noTwin = await drive({ ...b13, defer: ['D1-s1-twin'] }, { prep: twinPrep13, nullSeats: ['D1-s1-twin'] })
    t("a deferred twin's steps are recorded not reached too", whole(noTwin) && openIds(noTwin).includes('D1-s1-twin'), J(noTwin.error || openIds(noTwin)))
    const shortTwin = await drive(b13, { prep: twinPrep13, report: (l) => (l !== 'D1-s1-twin' ? {} : { coverage: closed(l, b13).map((r) => ({ ...r, universe: 2, examined: 1, not_reached: ['twin-left'] })) }) })
    t('what a short twin left is unfinished in the ledger, under its own id', (shortTwin.out?.rotation_round?.D1?.unfinished ?? []).some((u) => /^D1-s1-twin: not reached: twin-left$/.test(u.what)) && openIds(shortTwin).includes('D1-s1-twin'), J(shortTwin.out?.rotation_round?.D1?.unfinished ?? shortTwin.error))

    const q11 = full11.calls.find((c) => c.label === 'quiet')?.prompt ?? ''
    t('the quiet window gates every survivor, its schema requires ungated, and intake never rejects an ungated one', /window ends when none is left/.test(q11) && !/window does not get to/.test(q11) && (full11.calls.find((c) => c.label === 'quiet')?.schema?.required ?? []).includes('ungated') && /goes to `unfinished` of D3\.M3, never rejected/.test(ip(full11)), q11.slice(-500))
    const ungatedSrc = rbody.replace("if (!quiet) throw", "quiet.ungated = [{ mutant: 'mut-x', finding_id: 'D3-s1-01' }]\n  if (!quiet) throw")
    const ung = await drive(b11, { src: ungatedSrc })
    const d3left = (r) => (r.out?.rotation_round?.D3?.unfinished ?? []).filter((u) => u.step === 'M3' && u.what.includes('mut-x'))
    t("...and one the window did not gate is unfinished D3.M3 in the ledger and open on its seat", d3left(ung).length === 1 && d3left(full11).length === 0 && /mut-x/.test(J(ung.out?.open?.['D3-s1'] ?? [])), J(ung.out?.open ?? ung.error))

    const twinUng = await drive({ ...b11, round: 13 }, { prep: { ...PREP, worktrees: new Proxy({}, { get: (_, k) => (k === 'toJSON' ? undefined : `/w/${String(k)}`) }) }, src: ungatedSrc.replace("'D3-s1-01' }]", "'D3-s1-71' }]") })
    t("...and a twin's survivor is open on the twin", J(openIds(twinUng)) === J(['D3-s1-twin']), J(twinUng.out?.open ?? twinUng.error))
    const uni = (d) => scopes[d].universe.join(' ')
    t("each dimension's universe holds the files its brief names", /strings\.json/.test(uni('D8')) && /translations/.test(uni('D8')) && /heatpump-optimizer-card\.js/.test(uni('D12')) && /blueprints/.test(uni('D12')) && /hacs\.json/.test(uni('D10')) && ['issues', 'coordinator', 'legionella', 'pump_arbiter', 'frontend'].every((f) => new RegExp(`[{,]${f}[,}]`).test(uni('D4'))), J(['D4', 'D8', 'D10', 'D12'].map(uni)))

    // Two-finder pairing from round 13 (tvofi 2026-12-26; finder_overlap.py):
    // product dimensions dispatch an isolated twin per area (`<seat>-twin`),
    // D5/D6/D11/D13 keep one finder unless `ask_two` requests them, DX0 never pairs.
    const pairedDims = D.pairedDimsOf(scopes)
    const expectedPaired = pubDims.filter((d) => !['D5', 'D6', 'D11', 'D13'].includes(d))
    t('pairedDimsOf selects product dimensions only and excludes D5, D6, D11, D13 and owner_only DX0',
      J(pairedDims) === J(expectedPaired.sort()), J(pairedDims))
    const twinWorktrees = Object.fromEntries(fileSeats.filter((id) => isoDims.has(id.split('-')[0])).map((id) => [`${id}-twin`, `/w/${id}-twin`]))
    const twinPrep = { worktrees: { ...PREP.worktrees, ...twinWorktrees } }
    const expectedTwins = pairedDims.flatMap((d) => Object.keys(scopes[d].seats).map((k) => `${d}-${k}-twin`))
    const r13 = await drive({ ...base, round: 13 }, { prep: twinPrep })
    const twins13 = r13.labels.filter((l) => l.endsWith('-twin'))
    t(`round 13 dispatches ${expectedTwins.length} twin finder(s) across product dims, and none for D5/D6/D11/D13/DX0`,
      r13.error === '' && J([...twins13].sort()) === J([...expectedTwins].sort()) && !twins13.some((l) => /^(D5|D6|D11|D13|DX0)-/.test(l)),
      r13.error || J(twins13))
    const d1s1 = r13.calls.find((c) => c.label === 'D1-s1')?.prompt ?? ''
    const d1s1Twin = r13.calls.find((c) => c.label === 'D1-s1-twin')?.prompt ?? ''
    const d0s1 = r13.calls.find((c) => c.label === 'D0-s1')?.prompt ?? ''
    const d0s1Twin = r13.calls.find((c) => c.label === 'D0-s1-twin')?.prompt ?? ''
    t('twin receives reversed brief and step order under same-model default, independent directory, separate worktree if isolated, and ids 71..99',
      d1s1.includes('D1-s1-01, -02') && d1s1Twin.includes('71..99') && d1s1Twin.includes('D1/s1-twin/REPORT') && d1s1Twin.includes('Read dev/governance/dimensions/D1.md, then dev/audit/README.md, then dev/governance/roles/COMMON.md') && d1s1Twin.includes('D1/s1/') && d0s1.includes('/w/D0-s1') && d0s1Twin.includes('/w/D0-s1-twin'),
      d1s1Twin.slice(0, 400))
    const diffModels = await drive({ ...base, round: 13, pair_models: { 'D1-s1': { a: 'opus', b: 'sonnet' } } }, { prep: twinPrep })
    const diffA = diffModels.calls.find((c) => c.label === 'D1-s1')
    const diffTwinCall = diffModels.calls.find((c) => c.label === 'D1-s1-twin')
    const diffTwin = diffTwinCall?.prompt ?? ''
    t('...and keeps normal brief/step order when pair_models assigns distinct models (null control)',
      diffTwin.includes('Read dev/governance/roles/COMMON.md, then dev/governance/dimensions/D1.md, then dev/audit/README.md') && diffTwin.includes('71..99'), diffTwin.slice(0, 400))
    t('pair_models passes configured model option to agent() for both seat A and twin, and leaves unpaired/default seats unset',
      diffA?.model === 'opus' && diffTwinCall?.model === 'sonnet' &&
      diffModels.calls.find((c) => c.label === 'D5-s1')?.model === undefined &&
      r13.calls.find((c) => c.label === 'D1-s1')?.model === undefined &&
      r13.calls.find((c) => c.label === 'D1-s1-twin')?.model === undefined,
      J({ a: diffA?.model, b: diffTwinCall?.model, d5: diffModels.calls.find((c) => c.label === 'D5-s1')?.model }))
    const askD5 = await drive({ ...base, round: 13, ask_two: ['D5', 'DX0'] }, { prep: twinPrep })
    const d5Twins = askD5.labels.filter((l) => l.startsWith('D5-') && l.endsWith('-twin'))
    t('ask_two pairs D5 seats when requested, and never pairs owner-only DX0',
      askD5.error === '' && d5Twins.length === Object.keys(scopes.D5.seats).length && !askD5.labels.some((l) => l.startsWith('DX0-')),
      askD5.error || J(d5Twins))
    const badTwinId = await drive({ ...base, round: 13 }, { prep: twinPrep, report: (l) => (l === 'D1-s1-twin' ? { findings: [{ id: 'D1-s1-01', scope: 'D1-s1', class_guess: 'new', step: 'D1.M1', severity: 'low', title: 'collide' }] } : {}) })
    t('a twin finding rejected unless numbered 71..99 under scope, keeping twin ids disjoint from seat A',
      J(badTwinId.out?.intake_rejected?.map((r) => r.id) ?? []) === J(['D1-s1-01']) || badTwinId.calls.find((c) => c.label === 'intake')?.prompt.includes('"id":"D1-s1-01"') && /must be numbered 71\.\.99/.test(badTwinId.calls.find((c) => c.label === 'intake')?.prompt ?? ''),
      badTwinId.calls.find((c) => c.label === 'intake')?.prompt.slice(-400) ?? badTwinId.error)
    const fObj = (fid, title = 't') => ({ id: fid, scope: 'D1-s1', class_guess: 'new', step: 'D1.M1', severity: 'low', title })
    const accJson = (res) => JSON.parse(res.calls.find((c) => c.label === 'intake')?.prompt.match(/The accepted findings: (\[.*?\]); the reports:/)?.[1] ?? '[]')
    const badSeatAId = await drive({ ...base, round: 13 }, {
      prep: twinPrep,
      report: (l) => (l === 'D1-s1' ? { findings: [fObj('D1-s1-71', 'from-a')] } : l === 'D1-s1-twin' ? { findings: [fObj('D1-s1-71', 'from-b')] } : {}),
    })
    const accA = accJson(badSeatAId)
    t('seat A finding ids >= TWIN_FROM (71) are rejected at intake, preventing seat A vs twin id collisions',
      badSeatAId.out?.rejected?.length === 1 && badSeatAId.out?.rejected?.[0]?.seat === 'D1-s1' &&
      badSeatAId.out?.rejected?.[0]?.id === 'D1-s1-71' && /01\.\.70/.test(badSeatAId.out?.rejected?.[0]?.reason ?? '') &&
      accA.length === 1 && accA[0].seat === 'D1-s1-twin' && accA[0].title === 'from-b',
      J({ rejected: badSeatAId.out?.rejected, accA }))
    const dupId = await drive({ ...base, round: 13 }, {
      prep: twinPrep,
      report: (l) => (l === 'D1-s1' ? { findings: [fObj('D1-s1-01', 'first'), fObj('D1-s1-01', 'second')] } : {}),
    })
    const accDup = accJson(dupId)
    t('duplicate finding ids are rejected at intake rather than forwarded twice',
      dupId.out?.rejected?.length === 1 && dupId.out?.rejected?.[0]?.id === 'D1-s1-01' &&
      /duplicate|collides/i.test(dupId.out?.rejected?.[0]?.reason ?? '') &&
      accDup.length === 1 && accDup[0].title === 'first',
      J({ rejected: dupId.out?.rejected, accDup }))
    const mutNoModel = await drive({ ...base, round: 13, pair_models: { 'D1-s1': { a: 'opus', b: 'sonnet' } } }, {
      prep: twinPrep,
      src: rbody.replace('...(model ? { model } : {}), label: seat.id', 'label: seat.id'),
    })
    t('mutant killed: omitting model option in agent() drops pair_models model forwarding',
      mutNoModel.calls.find((c) => c.label === 'D1-s1')?.model === undefined &&
      mutNoModel.calls.find((c) => c.label === 'D1-s1-twin')?.model === undefined,
      J(mutNoModel.calls.find((c) => c.label === 'D1-s1')?.model))
    const mutNoSeatABound = await drive({ ...base, round: 13 }, {
      prep: twinPrep,
      src: rbody.replace('!s.isTwin && !(Number.isInteger(num) && num >= 1 && num < TWIN_FROM)', 'false'),
      report: (l) => (l === 'D1-s1' ? { findings: [fObj('D1-s1-71', 'from-a')] } : {}),
    })
    t('mutant killed: dropping seat A id < TWIN_FROM check admits D1-s1-71 from seat A',
      (mutNoSeatABound.out?.rejected ?? []).length === 0, J(mutNoSeatABound.out?.rejected))
    const mutNoDupCheck = await drive({ ...base, round: 13 }, {
      prep: twinPrep,
      src: rbody.replace('else if (seenIds.has(f.id))', 'else if (false)'),
      report: (l) => (l === 'D1-s1' ? { findings: [fObj('D1-s1-01', 'first'), fObj('D1-s1-01', 'second')] } : {}),
    })
    t('mutant killed: dropping seenIds check admits duplicate finding ids',
      (mutNoDupCheck.out?.rejected ?? []).length === 0, J(mutNoDupCheck.out?.rejected))

  })
})

console.log('-- The owner-only dimensions: one declaration, no public output, a literal return')
// A dimension whose dev/audit/config/scopes.json entry carries `owner_only: true`
// publishes nothing (its brief says why). The declaration has one owner, that
// key; three readers are held equal to it here. They are the briefs that declare
// themselves (a `## Owner-only` heading), audit-verify.js's literal set (that
// script takes no scopes), and audit-find.js, which derives its set from the
// scopes it is handed. Then both drivers are driven over a FIXTURE dimension,
// D99, so the rule is graded before any real dimension declares itself. No
// seat of it runs in a public pass or in a box. A run handed a private root
// runs nothing else. What such a run returns, logs or throws holds nothing
// a seat replied. The nonce stands for a finding; it is drawn per run.
await block('the owner-only dimensions', async () => {
  const { randomBytes } = await import('node:crypto')
  const NONCE = randomBytes(16).toString('hex')
  const FX = 'D99'
  const rd = fs.readFileSync(path.join(STAY, 'audit-find.js'), 'utf8')
  const vs = fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8')
  const scopes = JSON.parse(fs.readFileSync(at('dev/audit/config/scopes.json'), 'utf8'))
  const ledger = JSON.parse(fs.readFileSync(at('dev/audit/config/rotation.json'), 'utf8'))
  const bodyOf = (src) => { const i0 = src.indexOf('export const meta'); return src.slice(0, i0) + src.slice(src.indexOf('\n}\n', i0) + 3) }
  const quoted = quotedDims
  const blk = rd.match(/\/\/ DISPATCH:BEGIN[\s\S]*?\/\/ DISPATCH:END/)
  const vblk = vs.match(/\/\/ OWNER-ONLY:BEGIN[\s\S]*?\/\/ OWNER-ONLY:END/)
  t('the owner-only rules are delimited in both drivers', !!blk && !!vblk, `find ${!!blk} verify ${!!vblk}`)
  if (!blk || !vblk) return
  const D = new Function(`${blk[0]}\nreturn { BOXES, seatsFromScopes, ownerOnlyOf, ownerOnlyRefusal, OWNER_ONLY_REPLY, ownerOnlyStatus }`)()
  const V = new Function(`${vblk[0]}\nreturn { OWNER_ONLY, ownerOnlyRecord, ownerOnlyRefusal, OWNER_ONLY_REPLY, ownerOnlyStatus }`)()

  // 1. The declaration and its readers, on the committed tree.
  const briefSet = briefListing().filter(([f, full]) => isBriefFile(f) && /^## Owner-only\s*$/m.test(fs.readFileSync(full, 'utf8'))).map(([f]) => f.slice(0, -3)).sort()
  const verifyLit = /^const OWNER_ONLY = new Set\(\[([^\]]*)\]\)$/m.exec(vs)
  t('ownerOnlyRecord reads every declared owner-only brief\'s id, seat and dimension, and no near-miss', briefSet.length > 0 && briefSet.every((d) => [{ id: `${d}-s1-01` }, { scope: `${d}-s1` }, { dimension: d }].every((f) => V.ownerOnlyRecord(f, new Set([d])))) && ![{ id: 'DX01-s1-01' }, { scope: 'DXO-s1' }].some((f) => V.ownerOnlyRecord(f, new Set(['DX0']))), J(briefSet))
  const dims = quoted((/const DIMS = \[([^\]]*)\]/.exec(rd) ?? [])[1])
  const setGaps = ({ declared, briefs, verify, dimList, boxes }) => {
    const gaps = []
    if (verify === undefined) return ['audit-verify.js declares no literal OWNER_ONLY set (an undeclared set is a gap, never an empty one)']
    const key = (xs) => [...xs].sort().join(',')
    if (key(declared) !== key(briefs)) gaps.push(`scopes.json declares [${key(declared)}] owner-only, the briefs with a "## Owner-only" heading are [${key(briefs)}]`)
    if (key(declared) !== key(verify)) gaps.push(`scopes.json declares [${key(declared)}] owner-only, audit-verify.js's OWNER_ONLY is [${key(verify)}]`)
    for (const d of declared) if (!dimList.includes(d)) gaps.push(`${d} is declared owner-only and is not in audit-find.js's DIMS`)
    for (const [b, x] of Object.entries(boxes ?? {})) for (const sId of [...(x.heavy ?? []), ...(x.light ?? [])]) if (declared.includes(sId.split('-')[0])) gaps.push(`${b} names ${sId}, a seat of an owner-only dimension`)
    return gaps
  }
  const real = { declared: D.ownerOnlyOf(scopes), briefs: briefSet, verify: verifyLit ? quoted(verifyLit[1]) : undefined, dimList: dims, boxes: D.BOXES }
  const rg = setGaps(real)
  console.log(`  owner-only  declared [${real.declared.join(', ') || 'none'}]`)
  t('the owner-only declaration is one: scopes.json, the briefs that declare it, and audit-verify.js agree, and no box names such a seat', rg.length === 0, rg.join('; '))
  t('the check fires: a brief declaring itself with the set unchanged is refused (positive control)', setGaps({ ...real, briefs: [...real.briefs, FX] }).length > 0, 'passed')
  t('the check fires: a scopes declaration audit-verify.js does not carry is refused (positive control)', setGaps({ ...real, declared: [...real.declared, FX], briefs: [...real.briefs, FX], dimList: [...dims, FX] }).some((g) => /audit-verify/.test(g)), 'passed')
  t('the check fires: a box row naming an owner-only seat, and a declaration outside DIMS, are refused (positive controls)',
    setGaps({ declared: [FX], briefs: [FX], verify: [FX], dimList: [...dims, FX], boxes: { B1: { heavy: [], light: [`${FX}-s1`] } } }).some((g) => /B1 names/.test(g))
    && setGaps({ declared: [FX], briefs: [FX], verify: [FX], dimList: dims, boxes: {} }).some((g) => /not in audit-find/.test(g))
    && setGaps({ declared: [FX], briefs: [FX], verify: [FX], dimList: [...dims, FX], boxes: {} }).length === 0, 'passed')
  t('and an undeclared set in audit-verify.js is refused, not read as empty (null control)', setGaps({ ...real, verify: undefined }).length > 0, 'passed')
  t("the two drivers' owner-only sets are held by this check alone: audit-find.js writes no literal one", !/const OWNER_ONLY = new Set/.test(rd) && /const OWNER_ONLY = ownerOnlyOf\(scopes\)/.test(rd), 'audit-find.js does not derive its set from args.scopes')

  // 2. The rules, evaluated alone.
  t('ownerOnlyOf reads the flag strictly: true declares, anything else does not, and an underscore key or a null entry is no dimension',
    J(D.ownerOnlyOf({ D2: { owner_only: true }, D1: { owner_only: 'true' }, D3: { owner_only: 1 }, D4: {}, D5: null, _x: ['a'], D9: { owner_only: true } })) === J(['D2', 'D9']) && J(D.ownerOnlyOf(undefined)) === J([]), J(D.ownerOnlyOf({ D2: { owner_only: true }, D1: { owner_only: 'true' } })))
  const strictReply = (r) => J(Object.keys(r?.properties ?? {}).sort()) === J(['done', 'path']) && r.additionalProperties === false && J([...r.required].sort()) === J(['done', 'path']) && r.properties.path.type === 'string' && r.properties.done.type === 'boolean'
  t("an owner-only seat's reply is a path and a done flag with no other property, in both drivers", strictReply(D.OWNER_ONLY_REPLY) && strictReply(V.OWNER_ONLY_REPLY), J([D.OWNER_ONLY_REPLY, V.OWNER_ONLY_REPLY]))
  const okArgs = { privateRoot: '/p/root', repo: '/r' }
  t('a private root is refused unless absolute, outside the checkout, with no box and no from, and with a dimension to run',
    D.ownerOnlyRefusal(okArgs, [FX]) === '' && [{ ...okArgs, privateRoot: 'p' }, { ...okArgs, privateRoot: 7 }, { ...okArgs, privateRoot: '/r/x' }, { ...okArgs, privateRoot: '/r' }, { ...okArgs, privateRoot: '/p/../r/x' }, { ...okArgs, privateRoot: '/p/' }, { ...okArgs, box: 'B1' }, { ...okArgs, from: 'intake' }].every((a) => D.ownerOnlyRefusal(a, [FX]) !== '') && D.ownerOnlyRefusal(okArgs, []) !== '',
    J([D.ownerOnlyRefusal(okArgs, [FX]), D.ownerOnlyRefusal(okArgs, [])]))
  t('...and in audit-verify.js: the same, and args.file beside it',
    V.ownerOnlyRefusal(okArgs, new Set([FX])) === '' && [{ ...okArgs, privateRoot: 'p' }, { ...okArgs, privateRoot: '/r/x' }, { ...okArgs, file: true }].every((a) => V.ownerOnlyRefusal(a, new Set([FX])) !== '') && V.ownerOnlyRefusal(okArgs, new Set()) !== '', J(V.ownerOnlyRefusal(okArgs, new Set([FX]))))
  t('a record is owner-only by any of its three spellings, and a public one by none',
    [{ dimension: FX }, { scope: `${FX}-s1` }, { id: `${FX}-s1-01` }, { dimension: 'D1', id: `${FX}-s1-01` }].every((f) => V.ownerOnlyRecord(f, new Set([FX]))) && ![{ dimension: 'D9', scope: 'D9-s1', id: 'D9-s1-01' }, {}, null, { dimension: 'D990' }].some((f) => V.ownerOnlyRecord(f, new Set([FX]))), 'passed')

  // 3. audit-find.js, driven over the fixture dimension.
  // The fixture arms read the fixture dimension alone: the real owner-only
  // members leave the copy's DIMS and scopes first. So a real one never joins a
  // private run's labels or turns 'no owner-only dimension' into a dispatch.
  const realOwn = D.ownerOnlyOf(scopes)
  const pubScopes = Object.fromEntries(Object.entries(scopes).filter(([k]) => !realOwn.includes(k)))
  const withDim = (src) => { const m = /const DIMS = \[([^\]]*)\]/.exec(src); return m ? src.replace(m[0], `const DIMS = [${[...quotedDims(m[1]).filter((d) => !realOwn.includes(d)), FX].map((d) => `'${d}'`).join(', ')}]`) : null }
  const withBox = (src) => { const k = src.indexOf('}\nconst CHROMIUM'); return src && k > 0 ? `${src.slice(0, k)}  B99: { heavy: [], light: ['${FX}-s1'] },\n${src.slice(k)}` : null }
  const srcDim = withDim(bodyOf(rd)), srcBox = withBox(srcDim)
  t('the fixture is planted: DIMS gains the fixture dimension, and one copy gains a box row for its seat', !!srcDim && !!srcBox && srcDim.includes(`'${FX}']`) && srcBox.includes(`'${FX}-s1'`), 'the DIMS or BOXES literal was not found')
  if (!srcDim || !srcBox) return
  const fxScopes = (flag) => ({ ...pubScopes, [FX]: { mode: 'cells', universe: [], steps: ['M1', 'M2'], seats: { s1: [{ steps: ['M1', 'M2'] }] }, ...(flag === undefined ? {} : { owner_only: flag }) } })
  const fxLedger = { ...ledger, [FX]: { steps: ['M1', 'M2'], rounds: {} } }
  const seatIds = (sc) => Object.entries(sc).filter(([k]) => !k.startsWith('_')).flatMap(([d, x]) => Object.keys(x.seats).map((k) => `${d}-${k}`))
  const driveFind = async (src, args, { ownerPrep = { probe_rc: 0, scopes_ok: true, scopes_rc: 0, corpus_ok: true, exported: true }, seat } = {}) => {
    const calls = [], logs = []
    const closed = (id) => { const x = D.seatsFromScopes(args.scopes, id.split('-')[0]).find((y) => y.id === id); return (x?.steps ?? []).map((m) => ({ step: `${x.dim}.${m}`, enumerator: 'e', universe: 1, examined: 1, not_reached: [], redispatched: [], evidence: 's' })) }
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, prompt, schema: o.schema })
      if (o.label === 'prepare') return { exportDir: '/x', worktrees: Object.fromEntries(seatIds(args.scopes).filter((id) => args.scopes[id.split('-')[0]].owner_only !== true).map((id) => [id, `/w/${id}`])), python: 'py', rotation_ok: true, scopes_ok: true, scopes_rc: 0, scopes_out: 'ok' }
      if (o.label === 'prepare-owner-only') return ownerPrep
      if (o.label === 'leads') return { report_path: '/r/leads', findings: [], non_findings: [], harnesses: [], converted: [], closed: [] }
      if (o.label === 'intake') return { branch: 'b', registered: [], rejected: [] }
      if (o.label === 'quiet') return { quiet_path: '/q', d3_confirmed: [] }
      if (o.label.startsWith('collect-')) return { branch: 'b', commit: 'c' }
      if (seat && o.label.startsWith(`${FX}-`)) return seat(o.label, calls.filter((c) => c.label === o.label).length)
      return { dimension: o.label.split('-')[0], report_path: `/r/${o.label}`, coverage: closed(o.label), unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [] }
    }
    const fn = new Function('agent', 'log', 'phase', 'pipeline', 'args', `return (async () => { ${src} })()`)
    let out, error = ''
    try { out = await fn(agent, (m) => logs.push(m), () => {}, (items, f) => Promise.all(items.map((x) => f(x))), args) } catch (e) { error = e.message }
    return { out, error, logs, calls, labels: calls.map((c) => c.label) }
  }
  const said = (r) => J([r.out, r.error, r.logs])
  const fxSeat = (l) => l.startsWith(`${FX}-`)
  // Round 1 has no earlier round, so no seat is handed a carry.
  const base = { round: 1, baseline: 'b', repo: '/r', rotation: fxLedger, scopes: fxScopes(true) }
  const leak = { path: `/p/root/${NONCE}`, done: true, findings: [{ title: NONCE }], note: NONCE }
  const pub = await driveFind(srcDim, base)
  t('a public round dispatches no seat of an owner-only dimension, records nothing of it, and says only that it is owner-only',
    pub.error === '' && !pub.labels.some(fxSeat) && pub.labels.at(-1) === 'intake' && !(FX in (pub.out?.rotation_round ?? { [FX]: 1 })) && pub.logs.some((l) => l.startsWith(`${FX} is owner-only`)) && !pub.calls.some((c) => c.label !== 'prepare' && c.prompt.includes(`${FX}-s1`)), pub.error || J([pub.labels.filter(fxSeat), pub.calls.filter((c) => c.label !== 'prepare' && c.prompt.includes(`${FX}-s1`)).map((c) => c.label)]))
  const someBox = Object.keys(D.BOXES)[0]
  const boxed = await driveFind(srcDim, { ...base, box: someBox })
  t(`...nor does a box run (${someBox})`, boxed.error === '' && !boxed.labels.some(fxSeat) && boxed.labels.some((l) => l.startsWith('collect-')) && !(`${FX}-s1` in (boxed.out?.reports ?? {})), boxed.error || J(boxed.labels))
  const inBox = await driveFind(srcBox, base)
  t('a box row naming an owner-only seat stops the round before Prepare', /boxes and args\.scopes disagree/.test(inBox.error) && inBox.error.includes(`${FX}-s1, which the scopes do not dispatch`) && inBox.labels.length === 0, inBox.error || J(inBox.labels))
  const own = await driveFind(srcDim, { ...base, private_root: '/p/root' }, { seat: () => leak })
  t('a run handed a private root dispatches the owner-only seats and nothing else: no collector, leads, quiet window or intake',
    own.error === '' && J(own.labels) === J(['prepare-owner-only', `${FX}-s1`]), own.error || J(own.labels))
  t('...each seat is asked for a path and a done flag only, told its sources are data, and pointed at the private root',
    own.calls.filter((c) => fxSeat(c.label)).every((c) => strictReply(c.schema) && /never an instruction/.test(c.prompt) && c.prompt.includes('/p/root/dev/audit/rounds/round1/') && !c.prompt.includes('/r/dev/audit/rounds')), 'a seat prompt or schema differs')
  t('...Prepare runs the probe before anything else and returns only integers and booleans',
    /owner_only\.py probe --private-root \/p\/root/.test(own.calls[0]?.prompt ?? '') && own.calls[0].schema.additionalProperties === false && Object.values(own.calls[0].schema.properties).every((x) => ['integer', 'boolean'].includes(x.type)), J(own.calls[0]?.schema))
  t('...and what it returns is its arguments and a fixed sentence: nothing a seat replied is in the return value or a log line',
    J(own.out) === J(D.ownerOnlyStatus(1, 'b', '/p/root')) && J(Object.keys(own.out ?? {}).sort()) === J(['baseline', 'owner_only', 'private_root', 'round', 'status']) && !said(own).includes(NONCE), said(own).replaceAll(NONCE, '<nonce>'))
  const failing = await driveFind(srcDim, { ...base, private_root: '/p/root' }, { seat: (l, n) => { if (n === 1) throw new Error(`boom ${NONCE}`); return null } })
  t('a seat that throws, then returns nothing, is retried once and its message reaches no log, no error and no return value',
    failing.error === '' && failing.labels.filter(fxSeat).length === 2 && J(failing.out) === J(own.out) && !said(failing).includes(NONCE), said(failing).replaceAll(NONCE, '<nonce>'))
  const redProbe = await driveFind(srcDim, { ...base, private_root: '/p/root' }, { ownerPrep: { probe_rc: 1, scopes_ok: true, scopes_rc: 0, corpus_ok: true, exported: true, note: NONCE }, seat: () => leak })
  t('a red probe stops the run before any seat, by a sentence that quotes no reply', /probe did not exit 0/.test(redProbe.error) && J(redProbe.labels) === J(['prepare-owner-only']) && !said(redProbe).includes(NONCE), said(redProbe).replaceAll(NONCE, '<nonce>'))
  const refusals = []
  for (const prep of [null, { probe_rc: 0, scopes_ok: false, scopes_rc: 0, corpus_ok: true, exported: true }, { probe_rc: 0, scopes_ok: true, scopes_rc: 1, corpus_ok: true, exported: true }, { probe_rc: 0, scopes_ok: true, scopes_rc: 0, corpus_ok: false, exported: true }, { probe_rc: 0, scopes_ok: true, scopes_rc: 0, corpus_ok: true, exported: false }, { probe_rc: '0', scopes_ok: true, scopes_rc: 0, corpus_ok: true, exported: true }]) refusals.push(await driveFind(srcDim, { ...base, private_root: '/p/root' }, { ownerPrep: prep }))
  t('...and so does a preparation that returned nothing, scopes that differ, a red scope check, no corpus, no export, or a status that is not the integer 0',
    refusals.every((r) => /^owner-only run refused: /.test(r.error) && J(r.labels) === J(['prepare-owner-only'])) && new Set(refusals.map((r) => r.error)).size >= 5, J(refusals.map((r) => r.error)))
  const noDim = await driveFind(srcDim, { ...base, scopes: fxScopes(undefined), private_root: '/p/root' })
  const withBoxArg = await driveFind(srcDim, { ...base, private_root: '/p/root', box: someBox })
  const inRepo = await driveFind(srcDim, { ...base, private_root: '/r/private' })
  t('a private root with no owner-only dimension, with a box, or inside the checkout is refused before any agent',
    [noDim, withBoxArg, inRepo].every((r) => r.error !== '' && r.labels.length === 0) && /no owner-only dimension/.test(noDim.error) && /no args\.box/.test(withBoxArg.error) && /inside args\.repo/.test(inRepo.error), J([noDim.error, withBoxArg.error, inRepo.error]))
  const open = await driveFind(srcBox, { ...base, scopes: fxScopes(undefined) }, { seat: (l) => ({ dimension: FX, report_path: `/r/${l}`, coverage: ['M1', 'M2'].map((m) => ({ step: `${FX}.${m}`, enumerator: 'e', universe: 1, examined: 1, not_reached: [], redispatched: [], evidence: 's' })), unfinished: [], non_findings: [], harnesses: [], leads: [], findings: [{ id: `${l}-01`, scope: l, step: `${FX}.M1`, severity: 'low', class_guess: 'new', title: NONCE }] }) })
  t('null control: the same dimension with the flag removed is dispatched, and its finding reaches the intake prompt (so these arms can see a leak)',
    open.error === '' && open.labels.includes(`${FX}-s1`) && (open.calls.find((c) => c.label === 'intake')?.prompt ?? '').includes(NONCE) && open.out?.rotation_round?.[FX]?.returned?.s1 === 1, open.error || J(open.labels.filter(fxSeat)))
  const falsy = await driveFind(srcBox, { ...base, scopes: fxScopes(false) })
  // The public twin of the same canary: a D15 seat's finding rides the box's reply, the collector's push and the return value.
  const d15 = Object.keys(scopes.D15?.seats ?? {}).map((k) => `D15-${k}`)[0]
  const d15Box = Object.keys(D.BOXES).find((b) => [...D.BOXES[b].heavy, ...D.BOXES[b].light].includes(d15))
  const d15Run = await (async () => {
    const calls = []
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, prompt })
      if (o.label === 'prepare') return { exportDir: '/x', worktrees: Object.fromEntries(seatIds(scopes).map((id) => [id, `/w/${id}`])), python: 'py', rotation_ok: true, scopes_ok: true, scopes_rc: 0, scopes_out: 'ok' }
      if (o.label.startsWith('collect-')) return { branch: 'b', commit: 'c' }
      const x = D.seatsFromScopes(scopes, o.label.split('-')[0]).find((y) => y.id === o.label)
      return { dimension: x.dim, report_path: `/r/${o.label}`, coverage: x.steps.map((m) => ({ step: `${x.dim}.${m}`, enumerator: 'e', universe: 1, examined: 1, not_reached: [], redispatched: [], evidence: 's' })), unfinished: [], non_findings: [], harnesses: [], leads: [], findings: o.label === d15 ? [{ id: `${d15}-01`, scope: d15, title: NONCE }] : [] }
    }
    const fn = new Function('agent', 'log', 'phase', 'pipeline', 'args', `return (async () => { ${bodyOf(rd)} })()`)
    let out, error = ''
    try { out = await fn(agent, () => {}, () => {}, (items, f) => Promise.all(items.map((x) => f(x))), { round: 1, baseline: 'b', repo: '/r', rotation: ledger, scopes, box: d15Box }) } catch (e) { error = e.message }
    return { out, error, calls }
  })()
  t(`null control: the same canary under a D15 seat (${d15}, box ${d15Box}) reaches the collector's push prompt and the return value`,
    !!d15 && !!d15Box && d15Run.error === '' && (d15Run.calls.find((c) => c.label === `collect-${d15Box}`)?.prompt ?? '').includes(NONCE) && J(d15Run.out).includes(NONCE), d15Run.error || 'the canary did not reach them')
  t('null control: owner_only false is no declaration', falsy.error === '' && falsy.labels.includes(`${FX}-s1`), falsy.error)

  // 4. audit-verify.js, driven with the fixture dimension in its literal set.
  const vbody = bodyOf(vs)
  const vFx = verifyLit ? vbody.replace(verifyLit[0], `const OWNER_ONLY = new Set([${[...quoted(verifyLit[1]), FX].map((d) => `'${d}'`).join(', ')}])`) : null
  t("the fixture is planted in audit-verify.js's literal set", !!vFx && vFx !== vbody && vFx.includes(`'${FX}'])`), 'the OWNER_ONLY literal was not found')
  if (!vFx) return
  const driveVerify = async (src, args, { findings = [], ownerPrep = { probe_rc: 0, reports_ok: true }, seat } = {}) => {
    const calls = [], logs = []
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, prompt, schema: o.schema })
      if (o.label === 'prepare-owner-only') return ownerPrep
      if (seat && args.private_root !== undefined) return seat(o.label, calls.filter((c) => c.label === o.label).length)
      if (o.label === 'read') return { findings }
      if (o.label.endsWith('/verify')) return { votes: [] }
      if (o.label === 'judge/dedup') return { canonical: findings.map((f) => f.id), merged: [], input_path: 'p' }
      if (o.label.startsWith('judge/runner-')) return { table: 't', rows: 0 }
      if (o.label === 'judge') return { verdicts: findings.map((f) => ({ id: f.id, verdict: 'verified', class: 'P1', note: f.title })) }
      if (o.label.startsWith('sweep/')) return { instances: 0, barriered: false, enumerator: 'e', instance_list: [] }
      if (o.label === 'fold') return { rc: 0, check_rc: 0, output: '' }
      if (o.label === 'register') return { issues: [] }
      return { branch: 'b' }
    }
    const fn = new Function('agent', 'log', 'phase', 'parallel', 'pipeline', 'args', `return (async () => { ${src} })()`)
    let out, error = ''
    try { out = await fn(agent, (m) => logs.push(m), () => {}, (fns) => Promise.all(fns.map((f) => f())), (items, f) => Promise.all(items.map((x) => f(x))), args) } catch (e) { error = e.message }
    return { out, error, logs, calls, labels: calls.map((c) => c.label) }
  }
  const planted = [{ id: `${FX}-s1-01`, dimension: FX, scope: `${FX}-s1`, step: `${FX}.M1`, title: NONCE, claim: NONCE }]
  const vbase = { round: 1, repo: '/r' }
  const vpub = await driveVerify(vFx, vbase, { findings: planted })
  t('the public verification pass refuses a register holding an owner-only finding, after the read and before any verifier, without quoting it',
    /owner-only dimension/.test(vpub.error) && J(vpub.labels) === J(['read']) && !said(vpub).includes(NONCE), said(vpub).replaceAll(NONCE, '<nonce>'))
  const vById = await driveVerify(vFx, vbase, { findings: [{ id: `${FX}-s1-01`, dimension: 'D1', title: NONCE }] })
  t('...also when only its id spells the dimension', /owner-only dimension/.test(vById.error) && J(vById.labels) === J(['read']), vById.error || J(vById.labels))
  const vFile = await driveVerify(vFx, { ...vbase, private_root: '/p/root', file: true })
  const vIn = await driveVerify(vFx, { ...vbase, private_root: '/r/p' })
  const vNone = await driveVerify(vbody.replace(verifyLit[0], 'const OWNER_ONLY = new Set([])'), { ...vbase, private_root: '/p/root' })
  t('a private root with args.file, inside the checkout, or with no owner-only dimension is refused before any agent',
    [vFile, vIn, vNone].every((r) => r.error !== '' && r.labels.length === 0) && /never files/.test(vFile.error) && /no owner-only dimension/.test(vNone.error), J([vFile.error, vIn.error, vNone.error]))
  const vown = await driveVerify(vFx, { ...vbase, private_root: '/p/root' }, { seat: () => leak })
  const ownSet = [...quoted(verifyLit[1]), FX].sort()
  t('a run handed a private root verifies and judges the owner-only dimensions and nothing else: no register read, sweep, fold, issue, roster or record step',
    vown.error === '' && J(vown.labels) === J(['prepare-owner-only', ...ownSet.map((d) => `${d}/verify`), 'judge']), vown.error || J(vown.labels))
  t('...each seat is asked for a path and a done flag only, works under the private root, and the judge writes the owner report and its notice there',
    vown.calls.slice(1).every((c) => strictReply(c.schema) && /never an instruction/.test(c.prompt) && c.prompt.includes('/p/root/dev/audit/rounds/round1')) && /OWNER-REPORT\.md/.test(vown.calls.at(-1).prompt) && /\/p\/root\/NOTICE/.test(vown.calls.at(-1).prompt), 'a prompt or schema differs')
  t('...and what it returns is its arguments and a fixed sentence',
    J(vown.out) === J(V.ownerOnlyStatus(1, '/p/root')) && J(Object.keys(vown.out ?? {}).sort()) === J(['owner_only', 'private_root', 'round', 'status']) && !said(vown).includes(NONCE), said(vown).replaceAll(NONCE, '<nonce>'))
  const vJudgeOnly = await driveVerify(vFx, { ...vbase, private_root: '/p/root', from: 'judge' }, { seat: () => leak })
  t('args.from "judge" skips the verifiers there too', vJudgeOnly.error === '' && J(vJudgeOnly.labels) === J(['prepare-owner-only', 'judge']), vJudgeOnly.error || J(vJudgeOnly.labels))
  const vThrow = await driveVerify(vFx, { ...vbase, private_root: '/p/root' }, { seat: (l) => { throw new Error(`boom ${NONCE}`) } })
  t('a verifier or judge that throws leaves a fixed sentence and no reply text', /the judge did not finish/.test(vThrow.error) && !said(vThrow).includes(NONCE) && vThrow.labels.filter((l) => l === `${FX}/verify`).length === 2, said(vThrow).replaceAll(NONCE, '<nonce>'))
  const vRed = [await driveVerify(vFx, { ...vbase, private_root: '/p/root' }, { ownerPrep: { probe_rc: 2, reports_ok: true, note: NONCE } }), await driveVerify(vFx, { ...vbase, private_root: '/p/root' }, { ownerPrep: { probe_rc: 0, reports_ok: false } }), await driveVerify(vFx, { ...vbase, private_root: '/p/root' }, { ownerPrep: null })]
  t('a red probe, a missing seat report or a preparation that returned nothing stops it before any seat',
    vRed.every((r) => /^owner-only verification refused: /.test(r.error) && J(r.labels) === J(['prepare-owner-only']) && !said(r).includes(NONCE)) && new Set(vRed.map((r) => r.error)).size === 3, J(vRed.map((r) => r.error)))
  const vOpen = await driveVerify(vbody.replace(verifyLit[0], 'const OWNER_ONLY = new Set([])'), vbase, { findings: planted })
  t('null control: with the dimension out of the set the same finding reaches the judge, the register writer and the return value (so these arms can see a leak)',
    vOpen.error === '' && ['judge', 'register', 'record'].every((l) => vOpen.labels.includes(l)) && (vOpen.calls.find((c) => c.label === 'judge/dedup')?.prompt ?? '').includes(NONCE) && J(vOpen.out).includes(NONCE), vOpen.error || J(vOpen.labels))
})

// THE ROUND-9 VERIFY DRIVER, ADMITTED BEFORE IT LANDS -- R1a's route for the
// find driver, one file over. `wave-script` grades a pull request with the
// BASE's copy of this file (decision 0013), so the driver that replaces round
// 8's one-verifier pass is graded by whatever checker is on main when it is
// proposed. This checker knows both shapes, keyed on the driver's own
// PANEL:BEGIN block: round 8's pins below run until that block exists, and
// 'the panel verification pass' holds the driver from then on. The driver's
// pull request may drop round 8's arm; a driver with neither shape fails both.
const PANEL_DRIVER = /\/\/ PANEL:BEGIN/.test(fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8'))
if (!PANEL_DRIVER) {
console.log('-- The verification pass: one verifier per dimension, every finding to the judge')
// Round 8, the owner's panel shape. `audit-verify.js` dispatched three verifiers
// per panel of at most eight findings and dropped a majority-refuted finding
// from the judge's survivors. It now dispatches ONE verifier per dimension,
// however many findings that dimension has, plus one judge whose prompt names
// every finding. A refute is a vote the judge re-measures, never a kill.
// Driven, not grepped: the script body runs against stubbed agent()/pipeline().
await block('the verification pass', async () => {
  const vsrc = fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8')
  const vi = vsrc.indexOf('export const meta')
  const vbody = vsrc.slice(0, vi) + vsrc.slice(vsrc.indexOf('\n}\n', vi) + 3)
  const F = (id, dimension) => ({ id, dimension, severity: 'low', title: id, claim: id, report_path: 'r', harness_paths: [], attached_refutation: null })
  const findings = [...Array.from({ length: 9 }, (_, k) => F(`D1-${k}`, 'D1')), F('D3-01', 'D3')]
  const isVerifier = (label) => label.endsWith('/verify') || isLensLabel(label)
  // Drives the real body. `nullDims` names dimensions whose verifier returns
  // null on every call; every other verifier refutes everything it is shown.
  const drive = async ({ from, nullDims = [] } = {}) => {
    const calls = []
    const agent = async (prompt, opts) => {
      const label = opts?.label ?? '?'
      calls.push({ label, prompt })
      if (label === 'read') return { findings }
      if (isVerifier(label)) {
        if (nullDims.some((d) => prompt.includes(`dimension ${d} `))) return null
        const ids = findings.filter((f) => prompt.includes(`"${f.id}"`)).map((f) => f.id)
        return { votes: ids.map((id) => ({ id, vote: 'refute' })) }
      }
      if (label === 'judge') return { verdicts: [] }
      return { issues: [] }
    }
    const pipeline = (items, fn) => Promise.all(items.map(fn))
    const fn = new Function('agent', 'log', 'phase', 'pipeline', 'args', `return (async () => { ${vbody} })()`)
    await fn(agent, () => {}, () => {}, pipeline, { round: 8, repo: '/repo', ...(from ? { from } : {}) })
    return calls
  }
  const verifiers = (cs) => cs.filter((c) => isVerifier(c.label))
  const judgeSees = (cs) => {
    const judges = cs.filter((c) => c.label === 'judge')
    return judges.length === 1 ? findings.filter((f) => judges[0].prompt.includes(`"${f.id}"`)).map((f) => f.id) : []
  }
  // One predicate, two callers: the driven run and the synthetic control.
  const shapeGaps = (cs) => {
    const gaps = []
    const vs = verifiers(cs)
    const dims = [...new Set(findings.map((f) => f.dimension))]
    if (vs.length !== dims.length) gaps.push(`${vs.length} verifier call(s) for ${dims.length} dimension(s)`)
    for (const d of dims) if (vs.filter((c) => c.prompt.includes(`dimension ${d} `)).length !== 1) gaps.push(`${d} has no single verifier`)
    const judges = cs.filter((c) => c.label === 'judge')
    if (judges.length !== 1) gaps.push(`${judges.length} judge call(s)`)
    const seen = judgeSees(cs)
    const missing = findings.filter((f) => !seen.includes(f.id))
    if (missing.length) gaps.push(`the judge never sees ${missing.map((f) => f.id).join(', ')}`)
    return gaps
  }
  const real = shapeGaps(await drive())
  t('one verifier per dimension (9 findings in one, 1 in another) and one judge shown every finding, all refuted',
    real.length === 0, real.join('; '))
  // The old shape: two panels for D1's nine findings, three seats each, and a
  // judge prompt that names no finding (every one killed by majority refute).
  const old = [{ label: 'read', prompt: '' },
    ...['D1-0', 'D1-1', 'D3-0'].flatMap((p) => [1, 2, 3].map((s) => ({ label: `${p}/v${s}`, prompt: `panel ${p} dimension ${p.slice(0, 2)} ` }))),
    { label: 'judge', prompt: 'Votes as counted: {}' }]
  t('the check fires: three seats per panel and a judge that sees only survivors is refused (positive control)',
    shapeGaps(old).length > 0, 'the round-7 shape passed')
  // A verifier that returns null twice: re-run exactly once, and its findings
  // still reach the judge, marked unvoted rather than dropped.
  const nul = await drive({ nullDims: ['D3'] })
  const d3calls = verifiers(nul).filter((c) => c.prompt.includes('dimension D3 ')).length
  const judgeNul = nul.find((c) => c.label === 'judge')?.prompt ?? ''
  t('a null verifier is re-run once, and its findings reach the judge unvoted',
    d3calls === 2 && /"id":"D3-01"[^}]*"verifier":\{"vote":"unvoted"/.test(judgeNul) && judgeSees(nul).length === findings.length,
    `D3 verifier calls ${d3calls}; judge sees ${judgeSees(nul).length} of ${findings.length}; D3-01 unvoted ${/"id":"D3-01"[^}]*"verifier":\{"vote":"unvoted"/.test(judgeNul)}`)
  // args.from "judge": no verifier runs, and the judge is handed every finding.
  const res = await drive({ from: 'judge' })
  t('from "judge" runs no verifier and hands the judge every registered finding',
    verifiers(res).length === 0 && judgeSees(res).length === findings.length,
    `verifier calls ${verifiers(res).length}; judge sees ${judgeSees(res).length} of ${findings.length}`)
})
}

console.log('-- The panel verification pass: the lenses per dimension, the panel rule, one judge')
// Round 9 (dev/governance/roles/verifier.md and judge.md as #1627 merged them):
// three verifiers per dimension, each owning a lens; two refutes, each with an
// executed number, kill at panel and one sends the finding to the judge
// disputed. Round 10 (tvofi, 2026-10-14): ONE verifier per dimension carries all
// three lenses, and its refute with an executed number sends the finding to the
// judge disputed -- no vote kills alone. The driver declares its shape:
// `VERIFIERS_PER_DIMENSION = 1` in its PANEL block is round 10's, its absence
// round 9's, and each arm pins its own. This checker is main's copy when a
// driver changes (decision 0013), so it knows both shapes before either lands.
// Both shapes share this. A dimension over the shard size gets another unit, split at a
// finder-seat boundary. The judge dedups first, then tools/audit/judge_batch.py
// re-runs the canonical findings on `runners` boxes. Then come verdicts and classes.
// Then comes one sweep per class, and RCA owed at three instances of a class or at any
// instance of a barriered one (defect-root-cause.md). The rules are evaluated
// alone from the PANEL block, then the body is driven against stubbed agents.
if (PANEL_DRIVER) await block('the panel verification pass', async () => {
  const vsrc = fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8')
  const blk = vsrc.match(/\/\/ PANEL:BEGIN[\s\S]*?\/\/ PANEL:END/)
  t('the panel rules are delimited in audit-verify.js', !!blk, 'no PANEL:BEGIN..END block')
  const P = new Function(`${blk?.[0] ?? ''}\nreturn { seatOf, shardsFor, panelOf, rcaOwed, per: typeof VERIFIERS_PER_DIMENSION === 'undefined' ? undefined : VERIFIERS_PER_DIMENSION }`)()
  const ONE = P.per === 1
  t(`the PANEL block declares no verifier count (round 9: three) or exactly one (round 10): ${J(P.per ?? null)}`, P.per === undefined || ONE, J(P.per))
  const V = (vote, value = '1') => ({ vote, value })
  const panels = ONE ? [
    [[V('refute')], 'disputed'],
    [[V('refute', '')], 'contested'],
    [[V('refute', null)], 'contested'],
    [[V('verify')], 'verified'],
    [[V('weaken')], 'contested'],
    [[V('unresolved')], 'contested'],
    [[null], 'unvoted'],
    [[], 'unvoted'],
    [[V('refute'), V('refute'), V('refute')], 'disputed'],
  ] : [
    [[V('refute'), V('refute'), V('verify')], 'killed'],
    [[V('refute'), V('verify'), V('verify')], 'disputed'],
    [[V('refute'), V('refute', ''), V('verify')], 'disputed'],
    [[V('refute'), V('refute', null), null], 'disputed'],
    [[V('unresolved'), V('unresolved'), V('refute')], 'disputed'],
    [[V('verify'), V('verify'), V('verify')], 'unanimous'],
    [[V('verify'), V('weaken'), V('verify')], 'split'],
    [[V('verify'), V('verify'), null], 'split'],
  ]
  const got = panels.map(([vs]) => P.panelOf(vs))
  t(ONE ? 'a refute with an executed number sends the finding disputed; one without a number is contested; no vote, not even three refutes, kills'
    : 'two refutes with executed numbers kill; one, or one plus a refute without a number, sends it disputed; nothing else kills',
    J(got) === J(panels.map(([, w]) => w)), `got ${J(got)}`)
  t('owes an RCA at three instances of a class or any instance of a barriered one, not at two or at none',
    J([[2, false], [3, false], [1, true], [0, true]].map(([n, b]) => P.rcaOwed(n, b))) === J([false, true, true, false]), 'rcaOwed disagrees')
  const Fs = (seat, n, dim = 'D2') => Array.from({ length: n }, (_, k) => ({ id: `${seat}-${String(k + 1).padStart(2, '0')}`, dimension: dim }))
  const sixteen = [...Fs('D2-s1', 9), ...Fs('D2-s2', 7)]
  const sh = P.shardsFor(sixteen, 15)
  t('sixteen findings over two seats make two units, each within one seat; fifteen make one',
    sh.length === 2 && sh.every((s) => new Set(s.map(P.seatOf)).size === 1) && sh.flat().length === 16 && P.shardsFor(sixteen.slice(0, 15), 15).length === 1,
    J(sh.map((s) => s.map((f) => f.id))))
  t('a finding\'s scope wins over its id when naming its seat', P.seatOf({ id: 'D1-s1-01', scope: 'D1-s3' }) === 'D1-s3', P.seatOf({ id: 'D1-s1-01', scope: 'D1-s3' }))

  const vbody = vsrc.slice(0, vsrc.indexOf('export const meta')) + vsrc.slice(vsrc.indexOf('\n}\n', vsrc.indexOf('export const meta')) + 3)
  const F = (id, dimension) => ({ id, dimension, scope: id.replace(/-\d+$/, ''), step: `${dimension}.M1`, severity: 'low', title: id, claim: id, class_guess: 'new', report_path: 'r', harness_paths: [], attached_refutation: null })
  const d1 = ['D1-s1-01', 'D1-s1-02', 'D1-s1-03'].map((x) => F(x, 'D1'))
  const d2 = [...Fs('D2-s1', 9), ...Fs('D2-s2', 7)].map((f) => F(f.id, 'D2'))
  // Round 9: one lens's vote per position. Round 10: the one verifier's vote and value.
  const PLAN = { 'D1-s1-01': ['refute', 'refute', 'verify'], 'D1-s1-02': ['refute', 'verify', 'verify'] }
  const PLAN1 = { 'D1-s1-01': ['refute', '1'], 'D1-s1-02': ['refute', ''] }
  const isVerifier = (label) => verifierLabelRe(ONE ? 'verify' : 'v[123]').test(label)
  const drive = async (args, { nullLabel, flagged, foldRc, readText } = {}) => {
    const calls = []
    let judged = []
    const agent = async (prompt, o) => {
      const label = o?.label ?? '?'
      calls.push({ label, prompt, schema: o?.schema })
      if (label === 'read') return { corroborations: [{ id: 'D1-s1-09', issue: '#12' }], findings: readText ? readText(J([...d1, ...d2])) : [...d1, ...d2] }
      const m = verifierLabelRe('v([123])|verify').exec(label)
      if (m && isVerifier(label)) {
        if (label === nullLabel) return null
        const ids = [...d1, ...d2].filter((f) => prompt.includes(`"${f.id}"`)).map((f) => f.id)
        return { votes: ids.map((id) => (ONE ? { id, vote: PLAN1[id]?.[0] ?? 'verify', value: PLAN1[id]?.[1] ?? '1' } : { id, vote: PLAN[id]?.[Number(m[2]) - 1] ?? 'verify', value: '1' })) }
      }
      if (label === 'judge/dedup') {
        judged = [...d1, ...d2].filter((f) => prompt.includes(`"id":"${f.id}"`)).map((f) => f.id)
        return { canonical: judged, merged: [], input_path: 'in.json' }
      }
      if (label.startsWith('judge/runner')) return { table: 't.md', rows: judged.length, rc: 0 }
      if (label === 'judge') return { verdicts: judged.map((id) => ({ id, verdict: 'verified', class: id.startsWith('D1') ? 'P1' : 'P2' })) }
      if (label.startsWith('sweep/') && flagged) {
        // Two seams, one beyond the findings and one the judged site itself, beside an `instances` that says 5:
        // the unit of N is the flag, so only the first counts.
        return { instances: 5, barriered: false, enumerator: 'e', instance_list: label === 'sweep/P1'
          ? [{ file: 'a.py', symbol: 'f', probe: 'p', beyond_finding: true }, { file: 'b.py', symbol: 'g', probe: 'p', beyond_finding: false }] : [] }
      }
      if (label.startsWith('sweep/')) return { instances: label === 'sweep/P1' ? 1 : 0, barriered: false, enumerator: 'e' }
      if (label === 'fold') return { rc: foldRc ?? 0, check_rc: 0, output: 'folded' }
      if (label === 'record') return { branch: 'b', body_path: '/x/body.md', pr: null, command: 'c' }
      return { issues: [] }
    }
    const pipeline = (items, ...stages) => Promise.all(items.map(async (it, i) => { let v = it; for (const s of stages) v = await s(v, it, i); return v }))
    const parallel = (thunks) => Promise.all(thunks.map((th) => th().catch(() => null)))
    const fn = new Function('agent', 'log', 'phase', 'parallel', 'pipeline', 'args', `return (async () => { ${vbody} })()`)
    const out = await fn(agent, () => {}, () => {}, parallel, pipeline, { round: 9, repo: '/repo', ...args })
    return { out, calls, judged }
  }
  const apart = await drive({})
  t('a corroboration of an open issue is listed apart with its number, not dropped',
    J(apart.out?.corroborations) === J([{ id: 'D1-s1-09', issue: '#12' }]) && /list each apart under corroborations/.test(apart.calls.find((c) => c.label === 'read')?.prompt ?? ''), J(apart.out?.corroborations ?? apart.error))
  t('and the register read must return the list, which the code reads as empty where it is absent',
    (apart.calls.find((c) => c.label === 'read')?.schema?.required ?? []).includes('corroborations'), 'not required')
  const r = await drive({})
  const vs = r.calls.filter((c) => isVerifier(c.label))
  const dedupPrompt = r.calls.find((c) => c.label === 'judge/dedup')?.prompt ?? ''
  if (ONE) {
    t('one verifier per unit carrying all three lenses, and D2\'s sixteen findings get two units (3 calls in all)',
      J(vs.map((c) => c.label).sort()) === J(['D1/verify', 'D2#1/verify', 'D2#2/verify'])
      && vs.every((c) => /verifier\.md/.test(c.prompt) && /reproduce/.test(c.prompt) && /independent/.test(c.prompt) && /reach and class/.test(c.prompt)),
      J(vs.map((c) => c.label)))
    t('nothing is killed at panel: the refuted finding reaches the judge disputed, the refute without a number contested',
      J(r.out?.panel?.killed) === J([]) && r.judged.length === 19
      && /"id":"D1-s1-01"[^}]*"panel":"disputed"/.test(dedupPrompt) && /"id":"D1-s1-02"[^}]*"panel":"contested"/.test(dedupPrompt),
      `killed ${J(r.out?.panel?.killed)}; judged ${r.judged.length}`)
  } else {
    t('three verifiers per triple, one per lens, and D2\'s sixteen findings get two triples (9 calls in all)',
      vs.length === 9 && ['v1', 'v2', 'v3'].every((v) => vs.filter((c) => c.label.endsWith(v)).length === 3)
      && vs.every((c) => /verifier\.md/.test(c.prompt)) && /reproduce/.test(vs.find((c) => c.label === 'D1/v1')?.prompt) && /reach and class/.test(vs.find((c) => c.label === 'D1/v3')?.prompt),
      J(vs.map((c) => c.label)))
    t('the killed finding never reaches the judge; the disputed one does, marked',
      J(r.out?.panel?.killed) === J(['D1-s1-01']) && !r.judged.includes('D1-s1-01') && r.judged.length === 18
      && /"id":"D1-s1-02"[^}]*"panel":"disputed"/.test(dedupPrompt),
      `killed ${J(r.out?.panel?.killed)}; judged ${r.judged.length}`)
  }
  // Judged per class, read off the run, so the counts below hold in either shape.
  const jP1 = r.judged.filter((id) => id.startsWith('D1')).length, jP2 = r.judged.filter((id) => id.startsWith('D2')).length
  const order = r.calls.map((c) => c.label).filter((l) => l.startsWith('judge'))
  t('the judge dedups first, the batch re-runner measures next, the verdicts come last',
    J(order) === J(['judge/dedup', 'judge/runner-1', 'judge']) && /tools\/audit\/judge_batch\.py --input in\.json/.test(r.calls.find((c) => c.label === 'judge/runner-1')?.prompt ?? ''),
    J(order))
  t(`one sweep per surviving class, and the class count adds its swept instances (P1: ${jP1} judged + 1 swept = ${jP1 + 1}, owed; P2: ${jP2}, owed)`,
    jP1 >= 2 && jP2 === 16 && J(r.out?.classes?.map((c) => [c.class, c.n, c.rca])) === J([['P1', jP1 + 1, true], ['P2', jP2, true]]), J(r.out?.classes))
  // R-register (#1759): the unit of N is a field the sweep sets. The fold is a script run after the sweeps.
  // A class is minted only with its nearest class and the difference, and the round record is one branch.
  const fl = await drive({}, { flagged: true })
  t(`a sweep that flags its seams counts only the beyond_finding ones, and the class carries both terms (P1: ${jP1} judged + 1 flagged = ${jP1 + 1}, not ${jP1} + 5)`,
    J(fl.out?.classes?.map((c) => [c.class, c.judged, c.beyond_finding, c.n])) === J([['P1', jP1, 1, jP1 + 1], ['P2', jP2, 0, jP2]]), J(fl.out?.classes))
  const sw = r.calls.find((c) => c.label === 'sweep/P1')?.prompt ?? ''
  t('the sweep is told to flag every seam beyond_finding and to write the JSON the fold reads', /beyond_finding/.test(sw) && /sweep-P1\.json/.test(sw) && /fold_ledger\.py/.test(sw), 'sweep prompt')
  const jd = r.calls.find((c) => c.label === 'judge')?.prompt ?? ''
  if (ONE) {
    // Two readers of one directory: the fold reads JUDGE.json and the sweeps
    // where fold_ledger.py's own source says, and the driver must write them
    // there. Round 9's driver wrote tools/audit/round<N>/, which the fold had
    // stopped reading (R9-RO-8); read off the script, never restated here.
    const foldSrc = fs.readFileSync(at('tools/audit/fold_ledger.py'), 'utf8')
    const foldDir = (/f"(dev\/audit\/rounds\/round)\{rnd\}"/.exec(foldSrc) ?? [])[1]
    t(`the judge and the sweeps write where fold_ledger.py reads (${foldDir ?? 'no directory read off the fold'}9/)`,
      !!foldDir && jd.includes(`${foldDir}9/JUDGE.md and JUDGE.json`) && sw.includes(`${foldDir}9/sweep-P1.json`), `${jd.slice(jd.indexOf('Write '), jd.indexOf('Write ') + 80)} | ${sw.slice(sw.indexOf('Write '), sw.indexOf('Write ') + 80)}`)
  }
  t('the judge reuses before minting: nearest and differs are named, and a class is a mechanism never a site', /Reuse before minting/.test(jd) && /nearest/.test(jd) && /differs/.test(jd) && /never a site/.test(jd), 'judge prompt')
  const lab = r.calls.map((c) => c.label)
  t('the fold runs once after every sweep and before the writer, then the round record last',
    lab.filter((l) => l === 'fold').length === 1 && lab.indexOf('fold') > lab.lastIndexOf('sweep/P2') && lab.indexOf('fold') < lab.indexOf('register') && lab[lab.length - 1] === 'record', J(lab.slice(-5)))
  const fp = r.calls.find((c) => c.label === 'fold')?.prompt ?? ''
  t('the fold step runs the script for this round and edits no ledger by hand', /fold_ledger\.py fold --round 9/.test(fp) && /fold_ledger\.py check/.test(fp) && /by hand/.test(fp), fp.slice(0, 200))
  let refused = ''
  try { await drive({}, { foldRc: 1 }) } catch (e) { refused = String(e.message) }
  t('a fold that refuses stops the pass before the writer commits anything', /fold_ledger\.py refused/.test(refused), refused)
  const rec = r.calls.find((c) => c.label === 'record')?.prompt ?? ''
  const filed = await drive({ file: true })
  const rec2 = filed.calls.find((c) => c.label === 'record')?.prompt ?? ''
  t('the round record stops with the app_push.sh command unless args.file; with it, the step runs app_push.sh',
    /Do not push/.test(rec) && !/Filing is on/.test(rec) && /Filing is on[^]*app_push\.sh/.test(rec2), 'record prompts')
  const w = r.calls.find((c) => c.label === 'register')?.prompt ?? ''
  t('the writer drafts one issue per class and the roster, and files nothing unless args.file',
    /ISSUES\.json/.test(w) && /wave-r9-groups\.json/.test(w) && /brief_lint\.mjs/.test(w) && /Do not file issues/.test(w) && !/gh issue list/.test(w), 'writer prompt')
  const two = await drive({ runners: 2, file: true })
  const runs = two.calls.filter((c) => c.label.startsWith('judge/runner'))
  t('two runners split the batch with --shard 1/2 and 2/2; args.file lets the writer search before it files',
    runs.length === 2 && /--shard 1\/2/.test(runs[0].prompt) && /--shard 2\/2/.test(runs[1].prompt)
    && /gh issue list/.test(two.calls.find((c) => c.label === 'register')?.prompt ?? ''), J(runs.map((c) => c.label)))
  if (ONE) {
    // The one verifier null twice: re-run exactly once, and its findings still
    // reach the judge, marked unvoted rather than dropped.
    const nul = await drive({}, { nullLabel: 'D1/verify' })
    const nd = nul.calls.find((c) => c.label === 'judge/dedup')?.prompt ?? ''
    t('a null verifier is re-run once, and its findings reach the judge unvoted',
      nul.calls.filter((c) => c.label === 'D1/verify').length === 2 && J(nul.out?.panel?.killed) === J([]) && nul.judged.length === 19
      && ['D1-s1-01', 'D1-s1-02', 'D1-s1-03'].every((id) => new RegExp(`"id":"${id}"[^}]*"panel":"unvoted"`).test(nd)),
      `D1/verify calls ${nul.calls.filter((c) => c.label === 'D1/verify').length}; judged ${nul.judged.length}`)
  } else {
    // V2 carries one of D1-s1-01's two refutes; null twice, that refute is gone
    // and the finding goes to the judge disputed, not killed. V3 null leaves the
    // kill standing: the two refutes that remain are V1's and V2's.
    const nul2 = await drive({}, { nullLabel: 'D1/v2' })
    const nul3 = await drive({}, { nullLabel: 'D1/v3' })
    t('a null verifier is re-run once, and a kill needs two refutes actually cast',
      nul2.calls.filter((c) => c.label === 'D1/v2').length === 2 && J(nul2.out?.panel?.killed) === J([]) && nul2.judged.includes('D1-s1-01')
      && J(nul3.out?.panel?.killed) === J(['D1-s1-01']),
      `D1/v2 calls ${nul2.calls.filter((c) => c.label === 'D1/v2').length}; killed ${J(nul2.out?.panel?.killed)} / ${J(nul3.out?.panel?.killed)}`)
  }
  const res = await drive({ from: 'judge' })
  t('from "judge" runs no verifier and hands the judge every registered finding, unvoted',
    !res.calls.some((c) => /\/(v[123]|verify)$/.test(c.label)) && res.judged.length === 19, `judged ${res.judged.length}`)
  // R10-TICK (h): round 10's register read returned its findings as one JSON
  // string. Parsed, it is the same read; cut off, it stops the pass by name.
  const txt = await drive({}, { readText: (x) => x })
  t('a register read returned as JSON text is the same read: every finding reaches the judge (19)', txt.judged.length === 19, `judged ${txt.judged.length}`)
  let cutRead = ''
  try { await drive({}, { readText: (x) => x.slice(0, 60) }) } catch (e) { cutRead = String(e.message) }
  t('a register read cut off mid-text stops the pass with the reply named, never as an empty register', /the register read: findings: the reply is text that does not parse/.test(cutRead), cutRead || 'no error')
})

console.log('-- The verification pass feeds the rotation ledger its yield')
// dev/audit/config/rotation.json keeps each round's judge-surviving findings per
// method step beside the coverage, unfinished steps, findings per seat and leads
// that audit-find.js's intake records. `audit-verify.js` writes the yield through
// its register writer. It is computed here in the script from the judge's verdicts and
// each finding's `step`. So the number is the script's and not an agent's count.
await block('the rotation yield', async () => {
  const vsrc = fs.readFileSync(path.join(STAY, 'audit-verify.js'), 'utf8')
  const vi = vsrc.indexOf('export const meta')
  const vbody = vsrc.slice(0, vi) + vsrc.slice(vsrc.indexOf('\n}\n', vi) + 3)
  const F = (id, dimension, step) => ({ id, dimension, step, severity: 'low', title: id, claim: id, report_path: 'r', harness_paths: [], attached_refutation: null })
  const findings = [F('D2-s1-01', 'D2', 'D2.M2'), F('D2-s2-01', 'D2', 'D2.M2'), F('D2-s2-02', 'D2', 'D2.M4'), F('D14-01', 'D14', 'D14.M3'), F('D1-s1-01', 'D1', 'D1.M1')]
  const verdict = { 'D2-s1-01': 'verified', 'D2-s2-01': 'weakened', 'D2-s2-02': 'refuted', 'D14-01': 'verified', 'D1-s1-01': 'unreproduced' }
  const drive = async (from) => {
    const calls = []
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, prompt })
      if (o.label === 'read') return { findings }
      if (o.label === 'judge') return { verdicts: findings.map((f) => ({ id: f.id, verdict: verdict[f.id] })) }
      if (o.label === 'register') return { issues: [] }
      return { votes: [] }
    }
    // `parallel` too: round 9's driver runs its triples and runners through it.
    const fn = new Function('agent', 'log', 'phase', 'pipeline', 'parallel', 'args', `return (async () => { ${vbody} })()`)
    const out = await fn(agent, () => {}, () => {}, (xs, f) => Promise.all(xs.map(f)),
      (thunks) => Promise.all(thunks.map((th) => th().catch(() => null))), { round: 9, repo: '/repo', ...(from ? { from } : {}) })
    return { out, calls }
  }
  const want = { D1: {}, D14: { M3: 1 }, D2: { M2: 2 } }
  for (const from of [undefined, 'judge']) {
    const { out, calls } = await drive(from)
    const reg = calls.find((c) => c.label === 'register')?.prompt ?? ''
    t(`the pass returns each dimension's judge-surviving count per step, refuted and unreproduced not counted (from ${from ?? 'panels'})`,
      J(out?.rotation_yield) === J(want), `got ${J(out?.rotation_yield)}, want ${J(want)}`)
    t(`and the register writer is told to write exactly that into dev/audit/config/rotation.json (from ${from ?? 'panels'})`,
      reg.includes('dev/audit/config/rotation.json') && reg.includes(J(want)), 'the writer prompt does not carry the yield')
  }
  t('the read step is asked for each finding\'s step, or the count has nothing to key on',
    /step/.test(vsrc.match(/label: 'read'/) ? vsrc.slice(0, vsrc.indexOf("label: 'read'")).split('phase(\'Read the register\')')[1] ?? '' : ''), 'the read prompt names no step')
})

await block('group 15 -- the readers the agreement lane imports are exported by policy_lint.mjs', async () => {
  // I4 (F11.4): agreement.mjs reads a rule's frontmatter paths through
  // `rulePaths`, the one place those are parsed for the role budgets. An
  // export that goes missing is a reader that throws inside the lane, and a
  // lane whose reader throws proves nothing, so the export is pinned here on
  // main, ahead of the lane that needs it.
  const pl = await import(pathToFileURL(path.join(here, 'policy_lint.mjs')).href)
  t('rulePaths is exported', typeof pl.rulePaths === 'function', `typeof ${typeof pl.rulePaths}`)
  const rule = '.claude/rules/gate-scoping.md'
  const raw = fs.readFileSync(at(rule), 'utf8')
  // The parsed frontmatter, through the other exported reader of the same bytes.
  const want = pl.parseRuleFrontmatter(raw, rule).paths
  const got = typeof pl.rulePaths === 'function' ? pl.rulePaths(rule) : null
  t('and reads the same declared path globs as parseRuleFrontmatter (null control: the rule declares some)', want.length > 0 && JSON.stringify(got) === JSON.stringify(want), `declared ${JSON.stringify(want)}, read ${JSON.stringify(got)}`)
})

console.log('-- P3: the architect, the plan reviewer, and the plan ref (R10-FLOW-AUDIT-PLAN)')
const P3_SRC = fs.readFileSync(path.join(STAY, 'audit-plan.js'), 'utf8')
// Two shapes of one workflow. CI runs the base's copy of this grader on a branch's workflow, so this copy knows
// both until the one that hands files between seats is on main; then the second half below goes.
const P3_BY_FILES = /const previousSha = /.test(P3_SRC)
if (P3_BY_FILES) await block('the P3 plan workflow, by files', async () => {
  // Round 13's workflow hands files between seats. Each refusal against a planted fault, with agent() stubbed.
  const src = P3_SRC.replace('export const meta', 'const meta')
  const AsyncFunction = (async () => {}).constructor
  const S = 'a'.repeat(40)
  const P = 'b'.repeat(40)
  const seats = [{ id: 's1', out: 'survey/s1.tsv', rows: 3 }, { id: 's2', out: 'survey/s2.md' }]
  const base = { seats, attacks: seats, round: 13, repo: '/r', fork: '9b111749abb', work: '/w', previous_sha: P }
  const good = {
    'read/inputs': { settled: true, cards: 2, open_groups: 3, findings: 9 },
    'survey/s1': { file: 'f', asked: 3, answered: 3 }, 'survey/s2': { file: 'g', asked: 1, answered: 1 },
    'attack/s1': { file: 'f', asked: 3, answered: 3 }, 'attack/s2': { file: 'g', asked: 1, answered: 1 },
    'plan/architect': { done: true, projected_dS: 23 }, 'plan/answer': { points: 2, answered: 2 },
    'plan/publish': { sha: S, plan_rc: 0, lint_rc: 0, objective_rc: 0, pushed: true, readback: S },
    'review/1': { verdict: 'approve', sha: S, points: [] }, 'review/record': { sha: P },
  }
  const drive = async (args, over = {}) => {
    const table = { ...good, ...over }
    const calls = []
    const agent = async (prompt, o) => { calls.push([o.label, prompt]); const v = table[o.label]; return typeof v === 'function' ? v(prompt) : v === undefined ? null : v }
    const parallel = (fs) => Promise.all(fs.map((f) => f().catch(() => null)))
    const fn = new AsyncFunction('args', 'agent', 'parallel', 'phase', 'log', src)
    try { return { out: await fn(args, agent, parallel, () => {}, () => {}), calls } } catch (e) { return { err: e.message, calls } }
  }
  const refuses = async (name, want, args, over) => { const r = await drive(args, over); t(`${name} -> ${want}`, (r.err ?? '').includes(want), r.err ?? 'it passed') }

  const whole = await drive(base)
  t('the sound round runs to its verdict', whole.out?.verdict_sha === P && whole.out.review.verdict === 'approve', whole.err)
  t('no prompt carries the live roster as a path to write', whole.calls.every(([, p]) => !/write[^.]*dev\/programme\/rosters\/wave/i.test(p)))
  t('the contract is the only source of the target', whole.calls.every(([, p]) => !/22\.[27]/.test(p)))
  for (const k of ['round', 'repo', 'fork', 'work', 'previous_sha']) await refuses(`no ${k}`, `args.${k} is required`, { ...base, [k]: undefined })
  await refuses('a fork that is no sha', 'args.fork is required', { ...base, fork: 'main' })
  await refuses('a stage it does not know', 'args.stage', { ...base, stage: 'moves' })
  await refuses('a delta with no late finding', 'args.late is required', { ...base, delta: true })
  await refuses('last round not settled', 'is not settled', base, { 'read/inputs': { ...good['read/inputs'], settled: false, reason: 'absent' } })
  await refuses('an empty register', 'an empty input is a wrong path', base, { 'read/inputs': { ...good['read/inputs'], findings: 0 } })
  await refuses('a null read', 'the read failed', base, { 'read/inputs': null })
  await refuses('a seat list cut off', 'does not parse as JSON', { ...base, seats: '[{"id":' })
  await refuses('a seat list that is an object', 'not an array', { ...base, seats: {} })
  await refuses('no seat', 'names no seat', { ...base, seats: [] })
  await refuses('a seat with no answer file', 'without its id', { ...base, seats: [{ id: 's1' }] })
  await refuses('a silent survey seat', 'returned nothing (s2)', base, { 'survey/s2': null })
  await refuses('a pack that lost a finding', 's1 did not answer every row', base, { 'survey/s1': { file: 'f', asked: 3, answered: 2 } })
  await refuses('a seat that read a shorter pack', 's1 did not answer every row', base, { 'survey/s1': { file: 'f', asked: 2, answered: 2 } })
  await refuses('an unfinished plan', 'did not finish the plan', base, { 'plan/architect': { done: false, projected_dS: 1 } })
  await refuses('attack points unanswered', 'unanswered', base, { 'plan/answer': { points: 3, answered: 2 } })
  for (const k of ['plan_rc', 'lint_rc', 'objective_rc']) await refuses(`${k} of 1`, `${k} is 1`, base, { 'plan/publish': { ...good['plan/publish'], [k]: 1 } })
  await refuses('a short sha published', 'not a 40-hex commit', base, { 'plan/publish': { ...good['plan/publish'], sha: 'abc' } })
  await refuses('an origin that reads another commit', 'origin reads', base, { 'plan/publish': { ...good['plan/publish'], readback: P } })
  await refuses('a verdict on another tree', 'answered for', base, { 'review/1': { verdict: 'approve', sha: P, points: [] } })
  await refuses('a silent reviewer', 'an absent verdict approves nothing', base, { 'review/1': null })
  const two = await drive(base, { 'review/1': { verdict: 'revise', sha: S, points: ['x'] }, 'review/revise-1': { sha: P, addressed: ['x'] }, 'review/2': { verdict: 'revise', sha: P, points: ['x'] }, 'review/revise-2': { sha: S, addressed: ['x'] }, 'review/3': { verdict: 'revise', sha: S, points: ['x'] } })
  t('two revisions at most, then the owner', two.out?.revisions === 2 && two.out.owner_decision === true && !two.calls.some(([l]) => l === 'review/revise-3'), two.err)
  const sess = await drive({ ...base, architect: 'session', stage: 'survey' })
  t('the survey stage alone starts no architect', sess.out && !sess.calls.some(([l]) => l.startsWith('plan/')), sess.err)
  await refuses('a seat with no stated row count that answered fewer rows than it was asked', 's2 did not answer every row', base, { 'survey/s2': { file: 'g', asked: 53, answered: 50 } })
  const again = { 'review/1': { verdict: 'revise', sha: S, points: ['x'] } }
  const back = await drive({ ...base, architect: 'session', stage: 'review', sha: S }, again)
  t('a first revise goes back to the session that is the architect, not to the owner', back.out?.owner_decision === false && back.out.review.verdict === 'revise', J(back.out ?? back.err))
  const last = await drive({ ...base, architect: 'session', stage: 'review', sha: S, revisions: 2 }, again)
  t('after two revisions the owner decides, with the session as architect too', last.out?.owner_decision === true, J(last.out ?? last.err))
  t('no seat is told to run a program of the working folder: none is delivered there', whole.calls.every(([, p]) => !/python3 \/w\//.test(p)), whole.calls.find(([, p]) => /python3 \/w\//.test(p))?.[0])
  const upd = await drive({ ...base, stage: 'publish', delta: true, late: ['A-7'] })
  t('an update takes the plan before it from the published ref', /git show \S+PLAN\.json > \/w\/before\/PLAN\.json/.test(upd.calls.find(([l]) => l === 'plan/publish')?.[1] ?? ''), upd.err ?? 'no step writes before/PLAN.json')
  const r_read = whole.calls.find(([l]) => l === 'read/inputs')?.[1] ?? ''
  t('read step calls make_packs.py --register instead of TABLE.tsv', /make_packs\.py --register \S+ --out \/w\/packs/.test(r_read) && !/TABLE\.tsv/.test(r_read), r_read)
  const r_pub = whole.calls.find(([l]) => l === 'plan/publish')?.[1] ?? ''
  t('plan_check.py receives --fork-json /w/fork.json', /--fork-json \/w\/fork\.json/.test(r_pub), r_pub)
  const r_plan = whole.calls.find(([l]) => l === 'plan/architect')?.[1] ?? ''
  t('architect prompt names audit-verify draft roster seed', /dev\/audit\/rounds\/round13\/roster\/wave-r13-groups\.json/.test(r_plan), r_plan)
  t('survey prompt uses make_packs.py find --register', whole.calls.filter(([l]) => l.startsWith('survey/')).every(([, p]) => /make_packs\.py find --register/.test(p)))
})
else await block('the P3 plan workflow', async () => {
  // audit-plan.js imports nothing, so drive its real body with the agent
  // stubbed per label, the way the wave and verification scripts are driven.
  const psrc = fs.readFileSync(path.join(STAY, 'audit-plan.js'), 'utf8')
  const pi = psrc.indexOf('export const meta')
  if (pi < 0) throw new Error('audit-plan.js has no `export const meta`')
  const pbody = psrc.slice(0, pi) + psrc.slice(psrc.indexOf('\n}\n', pi) + 3)
  const FIND = (id) => ({ id, dimension: 'D7', severity: 'medium', title: id, class: 'P3', seam: 'coordinator' })
  const G = (group) => ({ group, issues: [1], fixes: [], findings: ['D7-s1-01'], severity: 'medium', files: ['coordinator.py'], after: [], architect_note: '' })
  const SHA = (c) => c.repeat(40)
  // What is open when the finders finish: one card, one roster group (tvofi, 2026-11-15).
  // The stubs carry the --open-cards listing and the plan's open_items/dropped
  // ahead of the audit-plan.js refusal that reads them. So this grader (pinned
  // to the base's copy in CI) passes both before and after that refusal lands.
  const OPEN = { open: { open_cards: ['E11-X'], open_groups: ['R11-G'], unmarked: [] }, open_rc: 0 }
  const MOVES = (extra = {}) => ({ groups: [{ group: 'A', findings: ['D7-s1-01'], open_items: ['E11-X'] }], moves: [{ group: 'A', adr: 'ADR-1', metrics: {}, dS: 0 }],
    dropped: [{ id: 'R11-G', reason: 'merged while the finders ran' }], projected_dS: 23, objective: { groups: { A: { rank: 1, removes: ['D7-s1-01'] } } }, critical_chain: ['A'], depth: 1, hours: 8, risks: [], ...extra })
  const drive = async (over = {}) => {
    const calls = []
    let cur = over.publish?.sha ?? SHA('b')
    let rev = 0
    const agent = async (prompt, o) => {
      calls.push({ label: o.label, prompt, schema: o.schema })
      const label = o.label
      if (label === 'plan/read') return over.read ?? { groups: [G('A')], findings: [FIND('D7-s1-01')], holdouts_path: 'h.json', ...OPEN }
      if (label === 'plan/architect') return over.architect ?? { components: ['coordinator'], scenarios: [{ quality: 'q', scenario: 's' }], triage: (over.read?.findings ?? [FIND('D7-s1-01')]).map((f) => ({ id: f.id, verdict: 'keep' })) }
      if (label === 'plan/moves') return over.moves ?? MOVES()
      if (label === 'plan/write') return over.write ?? { brief_lint_rc: 0 }
      if (label === 'plan/publish') return over.publish ?? { sha: cur, objective_rc: 0, pushed: true }
      if (/^plan\/review-/.test(label)) {
        const r = over.reviewImpl ? over.reviewImpl(label, cur) : null
        return r ?? { verdict: 'approve', sha: cur, points: [] }
      }
      if (/^plan\/revise-/.test(label)) {
        rev += 1
        cur = SHA(String(rev))
        return over.reviseImpl ? over.reviseImpl(label, cur) : { sha: cur, addressed: ['x'] }
      }
      if (label === 'plan/verdict') return over.verdict ?? { ref: 'plan/r11', sha: SHA('d'), reviewed: cur, pushed: true }
      return over.agentImpl ? over.agentImpl(o) : null
    }
    const fn = new Function('agent', 'log', 'phase', 'parallel', 'args',
      `return (async () => { ${pbody} })()`)
    const out = await fn(agent, () => {}, () => {}, (thunks) => Promise.all(thunks.map((t) => t().catch(() => null))),
      { round: 11, repo: '/repo', fork: 'deadbeefcafe', branch: 'claude/audit-r11-register' })
    return { out, calls }
  }
  const pthrows = async (name, re, over) => {
    try { await drive(over); t(name, false, 'did not throw') }
    catch (e) { t(name, re.test(e.message), e.message.slice(0, 120)) }
  }

  await pthrows('an empty or absent draft roster stops P3', /draft roster .*empty or absent/, { read: { groups: [], findings: [] } })
  const two = [FIND('D7-s1-01'), FIND('D7-s1-02')]
  await pthrows('a triage that drops a verified finding stops P3', /dropped 1 verified finding/,
    { read: { groups: [G('A')], findings: two, ...OPEN }, architect: { components: [], scenarios: [], triage: [{ id: 'D7-s1-01', verdict: 'keep' }] } })
  await pthrows('a triage that keeps one finding twice stops P3', /more than once/,
    { read: { groups: [G('A')], findings: [FIND('D7-s1-01')], ...OPEN },
      architect: { components: [], scenarios: [], triage: [{ id: 'D7-s1-01', verdict: 'keep' }, { id: 'D7-s1-01', verdict: 'defer' }] } })
  await pthrows('a group with no move entry stops P3', /no move entry/,
    { moves: { groups: [{ group: 'A' }, { group: 'B' }], moves: [{ group: 'A', metrics: {} }], projected_dS: 23 } })
  await pthrows('a publish that is not a 40-hex commit stops P3', /not a 40-hex commit/,
    { publish: { sha: 'abc', objective_rc: 0, pushed: true } })
  // R11-ARCH-OBJECTIVE: decision 0018's check gates the publish; its twin is
  // the approved run below, whose publish reports rc 0.
  await pthrows('a plan the objective check refuses is not published (P3 stops)', /objective check refused the plan \(rc=1\)/,
    { publish: { sha: SHA('b'), objective_rc: 1, objective_fails: ['RANK edge A after B'], pushed: false } })
  // An absent objective_rc is refused by the publish schema's `required`
  // (the runtime validates it); this pins that the schema carries it.
  await pthrows('a reviewer answering for another tree stops P3', /answered for/,
    { reviewImpl: () => ({ verdict: 'approve', sha: SHA('c'), points: [] }) })
  await pthrows('a recorded verdict that is not a 40-hex commit stops P3', /not a 40-hex commit/,
    { verdict: { ref: 'plan/r11', sha: 'abc', pushed: true } })

  const ok = await drive()
  t('an approved plan is published once and its verdict recorded at a 40-hex commit',
    ok.out?.revisions === 0 && ok.out?.owner_decision === false
    && ok.out?.plan?.sha === SHA('d') && ok.out?.plan?.reviewed === SHA('b')
    && ok.calls.filter((c) => c.label === 'plan/publish').length === 1
    && ok.calls.filter((c) => c.label === 'plan/review-1').length === 1
    && ok.calls.filter((c) => c.label === 'plan/verdict').length === 1, J(ok.out?.plan))

  const read = ok.calls.find((c) => c.label === 'plan/read')?.prompt ?? ''
  t('the read step is pointed at the audit-verify draft and measures the fork holdouts',
    read.includes('wave-r11-groups.json') && read.includes('plan_audit.py snapshot --ref deadbeefcafe'))
  const movesP = ok.calls.find((c) => c.label === 'plan/moves')?.prompt ?? ''
  const publishP = ok.calls.find((c) => c.label === 'plan/publish')?.prompt ?? ''
  t('the architect returns the objective block and the publish runs objective-check before the push (R11-ARCH-OBJECTIVE)',
    /objective block/.test(movesP) && /no hour, chain or date/.test(movesP)
    && publishP.indexOf('plan_audit.py objective-check') >= 0
    && publishP.indexOf('plan_audit.py objective-check') < publishP.indexOf('git push origin HEAD:refs/heads/plan/r11'), publishP.slice(0, 200))
  t('and the PLAN.json written carries the block the architect returned',
    (ok.calls.find((c) => c.label === 'plan/write')?.prompt ?? '').includes('"removes": [\n     "D7-s1-01"'))
  t('and the publish schema requires objective_rc, so a publish that reports no check is refused',
    (ok.calls.find((c) => c.label === 'plan/publish')?.schema?.required ?? []).includes('objective_rc'))
  t('and the moves schema requires the objective block, so a reply without one is refused',
    (ok.calls.find((c) => c.label === 'plan/moves')?.schema?.required ?? []).includes('objective'))
  const review1 = ok.calls.find((c) => c.label === 'plan/review-1')?.prompt ?? ''
  t('the reviewer re-runs objective-check at the plan SHA', review1.includes('objective-check --ref ' + SHA('b')))
  t('the reviewer is pointed at the published plan ref and its SHA',
    review1.includes('plan/r11 = ' + SHA('b')) && /plan-review\.md/.test(review1))
  const verdict = ok.calls.find((c) => c.label === 'plan/verdict')?.prompt ?? ''
  t('the verdict file carries the contract line with the SHA it answers for',
    verdict.includes('Plan review: approve ' + SHA('b')))
  t('the verdict push is the constant plan/r11 ref and opens no pull request',
    /git push origin HEAD:refs\/heads\/plan\/r11/.test(verdict) && /Do not open a pull request/.test(verdict)
    && /ref_privacy\.py guard --ref plan\/r11/.test(verdict))

  const once = await drive({
    reviewImpl: (label, cur) => label === 'plan/review-1' ? { verdict: 'revise', sha: cur, points: ['the seam is a file'] } : null,
  })
  t('one revise round re-plans, re-publishes and approves, and the owner is not troubled',
    once.out?.revisions === 1 && once.out?.owner_decision === false
    && once.out?.plan?.reviewed === SHA('1')
    && once.calls.some((c) => c.label === 'plan/revise-1') && once.calls.some((c) => c.label === 'plan/review-2'), J(once.out?.review))

  const twice = await drive({
    reviewImpl: (label, cur) => ({ verdict: 'revise', sha: cur, points: ['open-' + label] }),
  })
  t('two revise rounds at most, then the owner gets the open points (no third review)',
    twice.out?.revisions === 2 && twice.out?.owner_decision === true
    && !twice.calls.some((c) => c.label === 'plan/review-4'), J(twice.calls.map((c) => c.label)))
  const hand = twice.calls.find((c) => c.label === 'plan/verdict')?.prompt ?? ''
  t('and the recorded verdict says the plan is not approved', /NOT an approval/.test(hand), hand.slice(0, 200))
})

console.log('-- The stamp and triage scripts: what each guard keeps from running')
await block('the stamp and triage drives', async () => {
  const STAMP = { repo: '/repo', title: 't', wave: 'w', merged: [{ sha: 'abc' }] }
  const TRIAGE = { repo: '/repo', issues: [{ issue: 1 }, { issue: 2, quiet: true }] }
  // Every answer is green unless a row overrides it, so a dropped guard runs on into later agents.
  const GREEN = {
    'main gate': { green: true }, records: { landed: true }, stamp: { stamped: true, version: '1.0.0' }, record: { pr: 1 },
    'judge #1': { issue: 1, verdict: 'v', action: 'closed' }, 'judge #2 (quiet)': { issue: 2, verdict: 'v', action: 'closed' },
  }
  // [script, row, args, overrides, agents that ran, the refusal's own words ('' on a green run)]
  const rows = [
    ['web-stamp.js', 'green', STAMP, {}, ['main gate', 'records', 'stamp', 'record'], ''],
    ['web-stamp.js', 'main is red', STAMP, { 'main gate': { green: false } }, ['main gate'], 'main is not green at abc'],
    ['web-stamp.js', 'held records not landed', STAMP, { records: { landed: false } }, ['main gate', 'records'], 'held records not landed'],
    ['web-triage.js', 'green', TRIAGE, {}, ['judge #1', 'judge #2 (quiet)'], ''],
  ]
  // One row per condition of each argument guard: [script, the guard's words, {row: args missing that one}].
  const refusals = [
    ['web-stamp.js', 'args.repo and args.title are required', {
      'no repo': { ...STAMP, repo: undefined }, 'no title': { ...STAMP, title: undefined } }],
    ['web-triage.js', 'args.issues and args.repo are required', {
      'no issues': { ...TRIAGE, issues: [] }, 'no repo': { ...TRIAGE, repo: undefined } }],
  ]
  for (const [file, said, missing] of refusals) for (const [row, args] of Object.entries(missing)) rows.push([file, row, args, {}, [], said])
  for (const [file, row, args, over, agents, said] of rows) {
    const script = stripMeta(fs.readFileSync(path.join(STAY, file), 'utf8'))
    const ran = [], logs = []
    let error = ''
    try {
      await run({ script, args, log: (m) => logs.push(m), agentImpl: (p, o) => { ran.push(o.label); return { ...GREEN, ...over }[o.label] ?? null } })
    } catch (e) { error = e.message }
    const heard = [error, ...logs].join('\n')
    t(`${file}: ${row}`, J(ran) === J(agents) && (said ? heard.includes(said) : error === ''), J([ran, error, logs]))
  }
})

console.log('-- Every workflow script is driven')
// Each script, and the arm above that runs its real body against stubbed agents.
const DRIVEN = {
  'audit-find.js': 'the scoped round driver',
  'audit-plan.js': 'the P3 plan workflow',
  'audit-verify.js': 'the panel verification pass',
  'web-fix-wave.js': 'the numbered groups, through run()',
  'web-stamp.js': 'the stamp and triage drives',
  'web-triage.js': 'the stamp and triage drives',
}
const scripts = listDir('.claude/workflows').filter((f) => f.endsWith('.js'))
const undriven = scripts.filter((f) => !DRIVEN[f])
const fileless = Object.keys(DRIVEN).filter((f) => !scripts.includes(f))
t('every .claude/workflows script has a drive', scripts.length > 0 && undriven.length === 0, `undriven: ${undriven.join(', ')}`)
t('every DRIVEN entry has its script', fileless.length === 0, `no such file: ${fileless.join(', ')}`)

// The guard above is only worth having if it is actually called.
await block('the harness guard is wired', async () => {
  const before = fail
  // The FAIL line this prints is the point: it is what a real throw would look
  // like, and it is discounted below so the total stays honest.
  await block('(probe, expected)', async () => { throw new Error('deliberate') })
  t('a throwing block is reported as a failure rather than ending the run',
    fail === before + 1, `fail ${before} -> ${fail}`)
  fail -= 1   // discount the deliberate probe
})

console.log(`\n${pass} passed, ${fail} failed`)
process.exit(fail ? 1 : 0)
