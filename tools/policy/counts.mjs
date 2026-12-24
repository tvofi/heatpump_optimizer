// Derived counts, shared by the two linters that check a stated figure against
// the artefact that answers it (issue #581).
//
// WHY ITS OWN FILE. policy_lint.mjs already imports resolvers from
// brief_lint.mjs, so brief_lint cannot import back from policy_lint without a
// cycle -- and in a cycle the importer evaluates against bindings that are
// still in their temporal dead zone, so `COUNT_RULES.filter(...)` at module
// scope throws. A third module both import is the shape that has no cycle to
// get wrong. It deliberately depends on neither linter: the six lines of `read`
// and `git` below are its own so that the dependency arrow never turns around.
//
// One enumeration, two callers, each with its own genre guard. COUNT_RULES is
// calibrated for POLICY prose; brief_lint takes a measured subset of it,
// because a roster brief uses some of the same words for a subset rather than
// for the tree -- see BRIEF_COUNT_KEYS there for the measurement.

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')

// The reorganisation's move map (lane RO, R9-RO-2): `tests/layout.json`'s
// `retired` and `lifted` entries. A grader CI restores from the base reads
// the pull request's data, which a move pull request has put at its new path.
// So a data read finds a FILE at its old path first and only then at its new
// one (`locate`): new-first would let an unowned copy at a new path shadow the
// file the harness loads, and grade that instead (#1886 review, round 1). A
// DIRECTORY moves whole, and the restore leaves the base's code in the old
// one, so a directory resolves new-first. A path a listing returns is spelt
// old (`canon`) before it meets this tree's literals. Code still runs code by
// the path the base holds: the restore puts it there. R9-RO-9 removes both.
let _moves = null
export function moves() {
  if (_moves) return _moves
  let m = {}
  try { m = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests', 'layout.json'), 'utf8')) } catch {}
  _moves = [...(m.retired ?? []), ...(m.lifted ?? [])]
    .filter((e) => typeof e?.old === 'string' && typeof e?.new === 'string').map((e) => [e.old, e.new])
  return _moves
}
function swap(p, from, to) {
  if (!from.endsWith('/')) return p === from ? to : null
  if (p.startsWith(from)) return to + p.slice(from.length)
  return p === from.slice(0, -1) ? to.slice(0, -1) : null
}
const firstSwap = (p, dir) => moves().reduce((q, [o, n]) => q ?? (dir ? swap(p, o, n) : swap(p, n, o)), null)
export const canon = (p) => firstSwap(p, false) ?? p
const stat = (p) => fs.statSync(path.join(ROOT, p), { throwIfNoEntry: false })
export function locate(rel, at = stat) {
  if (at(rel)?.isFile()) return rel
  const to = firstSwap(rel, true)
  return to != null && at(to) ? to : rel
}
// A directory's entries at both locations, and those of each file moved out
// of it on its own (`tools/audit/briefs/` splits in two), by their old names.
export function listDir(rel) {
  const names = new Set()
  for (const d of new Set([locate(rel), rel])) {
    try { for (const n of fs.readdirSync(path.join(ROOT, d))) names.add(n) } catch {}
  }
  for (const [o, n] of moves()) {
    if (!o.endsWith('/') && path.posix.dirname(o) === rel && fs.existsSync(path.join(ROOT, n))) names.add(path.posix.basename(o))
  }
  return [...names].sort()
}
export const canonList = (list) => [...new Set(list.map(canon))].sort()
// An exclusion pathspec (`:!dir`) widened to wherever what it excluded now lives.
export function excludeMoved(specs) {
  const out = [...specs]
  for (const s of specs) {
    const dir = /^:!(.+?)\/?$/.exec(s)?.[1]
    for (const [o, n] of dir ? moves() : []) if (o === dir || o.startsWith(`${dir}/`)) out.push(`:!${n.replace(/\/$/, '')}`)
  }
  return [...new Set(out)]
}
export const at = (rel) => path.join(ROOT, locate(rel))
let _tracked = null
// `git ls-files <spec>` (git's glob: `*` crosses `/`), wherever the files now live, spelt old.
export function lsFiles(spec) {
  _tracked ??= canonList(git(['ls-files']).split('\n').filter(Boolean))
  const re = new RegExp(`^${spec.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\?/g, '.')}$`)
  return _tracked.filter((f) => re.test(f))
}

function read(rel) {
  try {
    return fs.readFileSync(at(rel), 'utf8')
  } catch {
    return null
  }
}

// Every git read that can return a tree-sized listing goes through here: Node's
// default execFileSync maxBuffer (1 MiB) is below the repository's own
// `git ls-files` output, and over it the call dies with ENOBUFS.
export const GIT_MAX_BUFFER = 64 * 1024 * 1024
export function gitRead(args, opts = {}) {
  return execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: GIT_MAX_BUFFER, ...opts })
}
const git = (args) => gitRead(args)

// ---------------------------------------------------------------------------
// Derivations. Every count a policy file is allowed to state is computed here
// from the artefact itself, never carried. CLAUDE.md's own rule: "derive the
// count, do not carry one".

function jsonKeys(rel, key) {
  const raw = read(rel)
  if (!raw) return null
  const d = JSON.parse(raw)
  return key ? Object.keys(d[key]).length : Object.keys(d).length
}

function countMatches(rel, re) {
  const raw = read(rel)
  if (!raw) return null
  return (raw.match(re) || []).length
}

export function derivations() {
  const d = {}
  const b = read('tests/structure_budgets.json')
  if (b) d.budgets = Object.keys(JSON.parse(b)).filter((k) => k !== 'recorded_at').length
  d.scripts = jsonKeys('tests/closures.json', 'closures')
  d.rules = git(['ls-files', '.cursor/rules/*.mdc']).trim().split('\n').filter(Boolean).length
  // `ls-files` of a missing glob was 0. `readdir` of a directory the
  // `--corpus-filter` and `--pr-body` fixtures do not have throws, and `main`
  // calls this before either mode returns, so those fixtures never reach the
  // filter. A missing directory is zero briefs; any other error still throws.
  let dimNames
  try {
    dimNames = fs.readdirSync(at('dev/governance/dimensions'))
  } catch (err) {
    if (err?.code !== 'ENOENT') throw err
    dimNames = []
  }
  d.briefs = dimNames.filter((f) => f.endsWith('.md')).length
  d.jobs = countMatches('.github/workflows/tests.yml', /^ {2}[a-z0-9-]+:$/gm)
  const card = read('tests/card_drift.mjs')
  if (card) {
    const m = card.match(/const STATES = \[[\s\S]*?\n\]/)
    d.states = m ? (m[0].match(/\bname:/g) || []).length : null
  }
  d.services = countMatches('custom_components/heatpump_optimizer/services.yaml', /^[a-z_]+:/gm)
  d.modules = git(['ls-files', 'custom_components/heatpump_optimizer/']).trim().split('\n').filter((f) => f.endsWith('.py')).length
  d.goldens = git(['ls-files', 'tests/golden/*.json']).trim().split('\n').filter(Boolean).length
  const pb = read('dev/governance/config/policy_budgets.json')
  d.caps = pb ? JSON.parse(pb).files : null
  return d
}

// Number words the corpus actually uses, so "fourteen of sixteen" is checked.
export const WORDS = {
  two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10,
  eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16,
  seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, 'twenty-one': 21,
  'twenty-two': 22, 'twenty-three': 23, 'twenty-four': 24,
}
const NUM = `(\\d+|${Object.keys(WORDS).join('|')})`
export function toNum(tok) {
  return /^\d+$/.test(tok) ? Number(tok) : WORDS[tok.toLowerCase()]
}

// A cap stated in prose beside the name of the file it caps. Resolved, never
// guessed, which is the property that keeps every rule here at zero false
// positives: the file must name a key of policy_budgets.json by unique suffix,
// the number must sit against the word `cap` or carry a line unit, and an
// issue number is never read as one: wherever the number follows the cap word
// or the glue, the engine arrives at the `#` and the digit class fails there,
// and the one number-first form, "N-line cap", carries its own `#` lookbehind.
// An earlier draft guarded every position with a lookbehind; once the glue
// below became required it decided nothing in the number-after positions, its
// mutation arm went green, and it was removed there rather than kept as
// protection that protects nothing. "from X to Y" is the arrow written in
// prose, so `to` is accepted as an arrow and the claim is Y; a draft that read
// X reported a true raise as stale, which review round 3 found. Three shapes,
// because the file name can sit before the cap, after it, or between the cap
// and its number.
//
// Built from the one class that blocked every review round of #675, in the
// exact shapes those rounds found: "raised the cap for docs/HANDOVER.md: 273 ->
// 376", "375 lines exceeds its cap of 273", "against a cap of 257" -- and in the
// second of those it is the "cap of 273" that is read, never the "375 lines": a
// number followed by "lines" is the file's length, and a draft that read it as
// the cap reported a true sentence as stale, which review round 2 found. The
// number-first form that survives is "406-line cap", where the number IS the
// cap. Measured
// before it was wired: over the corpus, both disposition documents and all 59
// roster briefs at 0b66857 it reports nothing, because the one cap the tree
// states -- fixer.md's, in a plan row -- is correct; with that cap moved to 999
// in the caps map the row is reported, and nothing else is. Every
// number it reads sits against a cap word or against required glue after the
// file name -- never merely NEAR the name, which is how an earlier draft of the
// third shape read a date and a line count as caps. A "273 -> 384" with no cap
// word beside it is not caught, and is not meant to be: that is the shape
// writing-for-agents.md forbids outright. Limits: one line at a time, so a cap
// and its file name split across a wrap are not read, which the HISTORY guard
// shares; and a figure the corpus writes as a bare number beside a file name is
// #581's territory, refused there on a measurement.
const CAP_PATH = String.raw`\`?([A-Za-z0-9_./-]+\.md)\`?`
const CAP_NUM = String.raw`(?<![\w.])(\d{2,5})(?![\w%]|\.\d)`
const CAP_WORD = String.raw`\bcap(?:ped|s)?\b`
const CAP_AT = `(?:${CAP_WORD}(?:\\s*[:=]|\\s+(?:of|at|is|was|to|from))?\\s*\\(?(?:\\*\\*)?${CAP_NUM}\\)?(?:\\s*(?:->|→|to)\\s*${CAP_NUM})?|(?<!#)${CAP_NUM}[-\\s]line\\s+cap\\b)`
const CAP_RES = [
  new RegExp(`${CAP_PATH}[^\\n]{0,80}?${CAP_AT}`, 'g'),
  new RegExp(`${CAP_AT}[^\\n]{0,80}?${CAP_PATH}`, 'g'),
  new RegExp(`${CAP_WORD}[^\\n]{0,40}?${CAP_PATH}\\s*(?:[:=]|->|→|\\b(?:at|of|to|is|was)\\b)\\s*(?:\\*\\*)?${CAP_NUM}(?:\\s*(?:->|→|to)\\s*${CAP_NUM})?`, 'g'),
]
// The last number is the claim: in "273 -> 376" the cap being asserted is 376.
function parseCap(m, caps) {
  const groups = m.slice(1).filter((x) => x !== undefined)
  const p = groups.find((x) => /\.md$/.test(x))
  const nums = groups.filter((x) => /^\d+$/.test(x))
  if (!p || !nums.length) return null
  const cand = Object.keys(caps).filter((k) => k === p || k.endsWith('/' + p))
  if (cand.length !== 1) return null
  return { tok: nums[nums.length - 1], want: caps[cand[0]], what: `the cap on ${cand[0]} in .claude/workflows/policy_budgets.json` }
}

// Each rule: a regex whose first group is the stated count, and the derivation
// key it must equal. A rule may instead carry `res` (several regexes) and a
// `parse(match, derivation)` that resolves the claim itself, returning null
// where the sentence resolves to nothing. Deliberately narrow -- a rule that over-fires gets the
// linter bypassed, which is the failure mode this whole script exists to stop.
export const COUNT_RULES = [
  { key: 'budgets', re: new RegExp(`${NUM}\\s+(?:budgets|metrics)\\b`, 'gi'), what: 'metrics in tests/structure_budgets.json' },
  { key: 'scripts', re: new RegExp(`(?:of|all)\\s+${NUM}\\s+scripts?\\b`, 'gi'), what: 'selectable scripts in tests/closures.json' },
  { key: 'rules', re: new RegExp(`${NUM}\\s+(?:\`?alwaysApply\`?\\s+)?policies\\b`, 'gi'), what: '.cursor/rules/*.mdc files' },
  { key: 'states', re: new RegExp(`(?:STATES\\s*\\(${NUM}\\)|card's\\s+${NUM}\\s+states)\\b`, 'gi'), what: 'entries in card_drift.mjs STATES' },
  { key: 'services', re: new RegExp(`${NUM}\\s+services\\b`, 'gi'), what: 'keys in services.yaml' },
  { key: 'modules', re: new RegExp(`${NUM}\\s+modules\\b`, 'gi'), what: 'modules in custom_components/heatpump_optimizer/' },
  { key: 'goldens', re: new RegExp(`${NUM}\\s+GOLDEN\\s+SCENARIOS\\b|${NUM}\\s+golden\\s+fixtures\\b`, 'g'), what: 'fixtures in tests/golden/' },
  { key: 'briefs', re: new RegExp(`${NUM}\\s+dimension\\s+briefs\\b`, 'gi'), what: 'tools/audit/briefs/D*.md' },
  { key: 'caps', res: CAP_RES, parse: parseCap, what: 'a cap in .claude/workflows/policy_budgets.json' },
]

// A count inside a quotation, an example, or a passage the file itself marks
// as history is a record of what was once measured, not a live claim.
export const HISTORY_LINE = /^\s*(?:>|\|?\s*BORN:|EXAMPLE|#{1,6}\s|.*\b(?:once|used to|at the time|was then|historical|superseded)\b)/i

// ---------------------------------------------------------------------------
// The live required-context set (#957). Three assertion sites -- a governance.yml
// comment, the plan's CLOSED block, a decision-record status note -- each stated
// a required-context count the live ruleset no longer returned, and nothing in
// the tree could notice: the counts above derive from TREE artifacts, and the
// ruleset lives on the other side of an API call. This instrument derives the
// live set instead and polices two things against it: the corpus's literals
// (a stated count must equal the live count) and a recorded-shape FIXTURE (the
// committed list must equal the live list, name by name, so the next ruleset
// change reddens the tree within one push).
//
// THE DERIVATION READS BOTH SURFACES, never the branch endpoint alone: the
// D11 brief's warning is that `rules/branches/main` is not bypass-aware -- it
// merges the applicable view but says nothing about who the rule does not bind.
// The ruleset OBJECT is the authoritative definition. The two are required to
// AGREE on the context list; a disagreement is a topology this instrument
// refuses to interpret, and it skips (loudly) rather than guessing which view
// is the truth. Two `gh api` calls, memoized per process: about a second. What
// it RETURNS carries the ruleset's shape beside the contexts -- each rule's
// type, each bypass actor's mode -- because a rule or a bypass entry that
// changes without moving a context is still a change to what the merge boundary
// does (#1192).
//
// WHY A FETCH FAILURE IS A SKIP AND NOT A RED. `policy-docs` -- the job this
// runs in -- is itself a required context, so an unreachable or rate-limited
// API reddening this class would block every merge in the repository on a
// transient outage nobody's change caused. The failure mode is recorded here
// so the next reader does not "fix" it into fail-closed: unreachable means
// UNCHECKED, and the skip line says so, which is the difference between an
// open defect and a closed one. The acceptance pins the skip both ways: a
// null fetch produces no finding AND the line that says why.

let _liveRequiredContexts
let _liveRequiredContextsWhy = 'not asked yet'
export function liveRequiredContextsWhy() {
  return _liveRequiredContextsWhy
}

// WHERE TO ASK is the fixture's `branch_endpoint`, never the clone's own
// remote: the environment matrix builds synthetic clones whose origin is a
// LOCAL PATH, and a fork's origin names a different repository than the one
// the corpus's claims are about. The recorded shape names the repository the
// assertions cite; the ANSWER still comes from the API, never from the
// fixture -- recording where to ask is not recording what it said.
export function liveRequiredContexts() {
  if (_liveRequiredContexts !== undefined) return _liveRequiredContexts
  _liveRequiredContexts = null
  try {
    const fixture = JSON.parse(read('.claude/workflows/fixtures/required-contexts.json'))
    const base = (fixture && fixture.branch_endpoint || '').replace(/\/rules\/branches\/main$/, '')
    if (!/^repos\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(base)) {
      _liveRequiredContextsWhy = 'the recorded shape names no branch_endpoint to ask'
      return null
    }
    // Surface 1: the merged branch view.
    const branch = JSON.parse(execFileSync('gh', ['api', `${base}/rules/branches/main`], { encoding: 'utf8' }))
    const requiredIds = new Set()
    const viaBranch = new Set()
    for (const r of branch) {
      if (r.type !== 'required_status_checks') continue
      if (r.ruleset_id != null) requiredIds.add(Number(r.ruleset_id))
      for (const c of (r.parameters && r.parameters.required_status_checks) || []) viaBranch.add(c.context)
    }
    // Surface 2: the repository ruleset listing plus every ruleset object
    // (#1192, #4612). `rulesets` keeps its #1300 meaning (ids contributing
    // required_status_checks to main), while `objects` holds every active
    // repository ruleset (branch and tag) so none changes or appears unseen.
    const listed = JSON.parse(execFileSync('gh', ['api', `${base}/rulesets?per_page=100`], { encoding: 'utf8' }))
    if (!Array.isArray(listed) || listed.length >= 100) {
      _liveRequiredContextsWhy = 'the repository ruleset listing is not a complete single page'
      return null
    }
    const allIds = [...new Set([...requiredIds, ...listed.map((r) => Number(r.id)).filter((id) => Number.isFinite(id))])].sort((x, y) => x - y)
    const viaRulesets = new Set()
    const shapes = []
    const objects = {}
    for (const id of allIds) {
      const rs = JSON.parse(execFileSync('gh', ['api', `${base}/rulesets/${id}`], { encoding: 'utf8' }))
      objects[id] = rs
      shapes.push({ id, rules: (rs.rules || []).map((r) => r.type),
                    bypass: (rs.bypass_actors || []).map((a) => a.bypass_mode) })
      if (!requiredIds.has(id)) continue
      for (const rule of rs.rules || []) {
        if (rule.type !== 'required_status_checks') continue
        for (const c of (rule.parameters && rule.parameters.required_status_checks) || []) viaRulesets.add(c.context)
      }
    }
    const a = [...viaBranch].sort()
    const b = [...viaRulesets].sort()
    if (a.join('\n') !== b.join('\n')) {
      _liveRequiredContextsWhy = 'the branch endpoint and the ruleset objects disagree on the context list'
      return null
    }
    _liveRequiredContextsWhy = ''
    return { contexts: a, count: a.length, rulesets: [...requiredIds].sort((x, y) => x - y), shapes, objects }
  } catch (e) {
    _liveRequiredContextsWhy = `the fixture or the API failed: ${String((e && e.status) || (e && e.message) || e).split('\n')[0].slice(0, 100)}`
    return null
  }
}

// The literal shapes the assertion sites use. Deliberately narrower than "N
// required checks": "#656 read BLOCKED on two required checks still running"
// counts CHECKS AT A MOMENT, not the set's size, and would be a false refusal.
// "16-of-16 required checks" (a dated row) is not matched by any shape here --
// the number sits behind "of-", and no shape admits it.
export const REQUIRED_CONTEXT_RES = [
  new RegExp(`${NUM}\\s+required\\s+status\\s+checks\\b`, 'gi'),
  new RegExp(`${NUM}\\s+required\\s+contexts\\b`, 'gi'),
  new RegExp(`${NUM}-context\\s+required\\s+set\\b`, 'gi'),
]

// History guard for the SITE scan -- deliberately not counts.mjs's
// HISTORY_LINE: a decision record's status note is a blockquote (`>`) and is
// exactly the live claim this class exists to read. What IS history here is
// the plan's per-merge record furniture: Delivery-status TABLE rows (`| ...`)
// and per-PR rows (`- [#NNN] ...`), each dated by construction.
export const REQUIRED_CONTEXT_HISTORY = /^\s*(?:\||-\s*\[#\d+\])/

export function checkRequiredContexts(rel, text, live) {
  if (text == null || live == null) return []
  const out = []
  text.split('\n').forEach((line, i) => {
    if (REQUIRED_CONTEXT_HISTORY.test(line)) return
    for (const re of REQUIRED_CONTEXT_RES) {
      re.lastIndex = 0
      let m
      while ((m = re.exec(line))) {
        const got = toNum(m[1])
        if (got == null || got === live.count) continue
        out.push({
          severity: 'error',
          check: 'required-contexts',
          where: `${rel}:${i + 1}`,
          message: `states ${m[1]} for the required-context set; the live ruleset returns ${live.count}. State the rule, never a count -- "the required checks its endpoint returns" needs no number and cannot go stale.`,
        })
      }
    }
  })
  return out
}

// Every field of a ruleset object is compared with its recorded copy, except
// these, which GitHub rewrites with no change to the boundary (class I3, round
// 9: D11-s1-01's `dismiss_stale_reviews_on_push` moved with this check green,
// because it compared context names and ids and nothing else). ONE definition:
// field_coverage.mjs imports it as the ruleset arm's IGNORE list.
// The fields GitHub omits from a ruleset read by a token without admin, which
// is every Actions GITHUB_TOKEN. Only these may be absent and skipped; any
// other recorded field missing from the live read is a removal and fires.
export const RULESET_TOKEN_HIDDEN = ['bypass_actors']
// The one skip line that omission prints; env-matrix's "nothing skipped" row
// accepts exactly this shape and no other skip.
export const TOKEN_HIDDEN_SKIP_RE = /^\s*skip\s+required-contexts\s+ruleset \d+ field `(bypass_actors)` is (?:absent from the live read \(this token cannot see it\)|declared in `ruleset_unrecorded`); it is UNCHECKED this run, not confirmed$/
// The skip lines env-matrix's "nothing skipped" row refuses: every `skip` line
// but the token-hidden one. Its own function so a pin can drive the row with a
// second, non-token skip line (the #1721 review's surviving mutant).
export const unexpectedSkips = (out) => String(out).split('\n').filter((l) => /^\s*skip\s/.test(l) && !TOKEN_HIDDEN_SKIP_RE.test(l))
export const RULESET_VOLATILE = ['node_id', 'created_at', 'updated_at', '_links', 'current_user_can_bypass', 'source', 'source_type', 'name']
// A ruleset object as `path -> JSON value` leaves. Arrays are sorted by their
// members' JSON first, so an order GitHub does not guarantee is not a drift.
export function rulesetLeaves(o) {
  const out = {}
  const walk = (v, p) => {
    if (Array.isArray(v)) {
      const xs = v.map((x) => JSON.stringify(x)).sort().map((x) => JSON.parse(x))
      if (!xs.length) out[p] = '[]'
      xs.forEach((x, i) => walk(x, `${p}[${i}]`))
    } else if (v && typeof v === 'object') {
      const ks = Object.keys(v).filter((k) => !(p === '' && RULESET_VOLATILE.includes(k)))
      if (!ks.length) out[p] = '{}'
      for (const k of ks) walk(v[k], p ? `${p}.${k}` : k)
    } else out[p] = JSON.stringify(v)
  }
  walk(o, '')
  return out
}

// The record's `ruleset_unrecorded` ({ruleset id: [field]}): the token-hidden
// fields a recorded ruleset omits on purpose. A malformed declaration, or one
// naming an unrecorded ruleset, a field every token reads or a field the record
// carries, declares nothing and is a fault, so it cannot silence a comparison.
function unrecordedFields(fixture) {
  const declared = new Map()
  const faults = []
  const recObjs = fixture.ruleset_objects || {}
  for (const [id, fields] of Object.entries(fixture.ruleset_unrecorded || {})) {
    const why = !Array.isArray(fields) ? `entry \`${id}\` is not a list of field names`
      : !recObjs[id] ? `names ruleset \`${id}\`, which \`ruleset_objects\` lacks`
        : fields.some((k) => !RULESET_TOKEN_HIDDEN.includes(k)) ? `declares a field of ruleset \`${id}\` that every token can read`
          : fields.some((k) => k in recObjs[id]) ? `declares a field of ruleset \`${id}\` that \`ruleset_objects\` records`
            : ''
    if (why) faults.push(why)
    else declared.set(id, fields)
  }
  return { declared, faults }
}

// The recorded-shape fixture against the live boundary, by context NAME and by
// ruleset ID. A COUNT alone would pass a ruleset change that swapped one
// context for another, and the name reds below are what make that visible
// within one push. The ID reds are the other half (#1300): `live.rulesets` is
// the contributing ruleset the derivation READ the contexts out of, and a
// fixture recording a different id -- as the committed one did, naming
// `main-protect` 22628467 while the required contexts live on
// `main-protect-checks` 23698884 -- gave byte-identical output for a boundary
// whose checks are drawn from a ruleset the record never named. A stale id is
// not cosmetic: it is the difference between a record of the live boundary and
// a record of a ruleset that carries none of it. A fixture that names no
// rulesets at all FIRES rather than skipping -- silence on an absent record is
// exactly the blindness this comparison exists to end.
//
// Red here means re-record the fixture BY HAND from the API (both surfaces, as
// above) and re-read every assertion site against the new list.
export function requiredContextsDrift(fixtureRel, fixture, live) {
  if (fixture == null || live == null) return []
  const out = []
  const recorded = new Set(fixture.contexts || [])
  for (const c of live.contexts) {
    if (recorded.has(c)) continue
    out.push({
      severity: 'error',
      check: 'required-contexts',
      where: fixtureRel,
      message: `the live required-context set has \`${c}\`, which the recorded shape lacks. The ruleset changed: re-record ${fixtureRel} from the API and re-read every assertion site against the new list.`,
    })
  }
  for (const c of recorded) {
    if (live.contexts.includes(c)) continue
    out.push({
      severity: 'error',
      check: 'required-contexts',
      where: fixtureRel,
      message: `\`${c}\` is recorded as a required context but the live set no longer returns it. The ruleset changed: re-record ${fixtureRel} and re-read every assertion site against the new list.`,
    })
  }
  const recordedIds = new Set((fixture.rulesets || []).map(Number))
  const liveIds = new Set((live.rulesets || []).map(Number))
  for (const id of liveIds) {
    if (recordedIds.has(id)) continue
    out.push({
      severity: 'error',
      check: 'required-contexts',
      where: fixtureRel,
      message: `the live boundary draws its required contexts from ruleset \`${id}\`, which the recorded shape's \`rulesets\` list does not name. Re-record ${fixtureRel} from the API and re-read every assertion site against the new ruleset.`,
    })
  }
  for (const id of recordedIds) {
    if (liveIds.has(id)) continue
    out.push({
      severity: 'error',
      check: 'required-contexts',
      where: fixtureRel,
      message: `\`${id}\` is recorded in \`rulesets\` as carrying the required contexts, but the live boundary does not draw them from it. Re-record ${fixtureRel} from the API and re-read every assertion site against the new ruleset.`,
    })
  }
  // Every other field of each ruleset the reader fetched, by leaf. A reader
  // that fetched objects against a fixture recording none FIRES, for the
  // reason an absent `rulesets` list does.
  const liveObjs = (live && live.objects) || {}
  const recObjs = fixture.ruleset_objects || null
  if (Object.keys(liveObjs).length && !recObjs) {
    out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: 'records no `ruleset_objects`, so no ruleset field beyond the context names and ids is compared. Record each ruleset object from the API.' })
    return out
  }
  const { declared, faults } = unrecordedFields(fixture)
  for (const why of faults) out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: `\`ruleset_unrecorded\` ${why}. Correct ${fixtureRel} by hand.` })
  for (const [id, obj] of Object.entries(liveObjs)) {
    if (!recObjs || !recObjs[id]) {
      out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: `ruleset \`${id}\` is live, which the recorded \`ruleset_objects\` lacks. Re-record ${fixtureRel} by hand from the API and re-read every assertion site against it.` })
      continue
    }
    // A RULESET_TOKEN_HIDDEN field the live read does not carry at all is
    // UNREADABLE, not removed. Skipped, said out loud; `[]`, `null`, any other
    // missing field and an absence inside a field the read carried all fire.
    const unread = Object.keys(recObjs[id]).filter((k) => !(k in obj) && RULESET_TOKEN_HIDDEN.includes(k))
    for (const k of unread) console.log(`  skip     required-contexts     ruleset ${id} field \`${k}\` is absent from the live read (this token cannot see it); it is UNCHECKED this run, not confirmed`)
    // The other direction: a field the RECORD omits. Declared, it is the same
    // printed skip under every token; undeclared, an error under every token,
    // so a run that cannot read the field refuses what an admin run refuses.
    const unrecorded = declared.get(id) || []
    for (const k of unrecorded) console.log(`  skip     required-contexts     ruleset ${id} field \`${k}\` is declared in \`ruleset_unrecorded\`; it is UNCHECKED this run, not confirmed`)
    for (const k of RULESET_TOKEN_HIDDEN) {
      if (k in recObjs[id] || k in obj || unrecorded.includes(k)) continue
      out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: `ruleset ${id} field \`${k}\` is neither recorded nor declared in \`ruleset_unrecorded\`, and this token cannot read it. Record it from an admin read of the API, or declare it in ${fixtureRel}.` })
    }
    const under = (k) => [...unread, ...unrecorded].some((u) => k === u || k.startsWith(u + '.') || k.startsWith(u + '['))
    const want = rulesetLeaves(recObjs[id])
    const got = rulesetLeaves(obj)
    for (const k of new Set([...Object.keys(want), ...Object.keys(got)])) {
      if (want[k] === got[k] || under(k)) continue
      out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: `ruleset ${id} field \`${k}\` is ${got[k] ?? '(absent)'} live, ${want[k] ?? '(absent)'} recorded. The boundary changed or the record is wrong: re-record ${fixtureRel} by hand and re-read every assertion site against it.` })
    }
  }
  if (live.objects && recObjs) {
    for (const id of Object.keys(recObjs)) {
      if (id in liveObjs) continue
      out.push({ severity: 'error', check: 'required-contexts', where: fixtureRel, message: `ruleset \`${id}\` is recorded in \`ruleset_objects\`, but the live repository no longer returns it. Re-record ${fixtureRel} by hand and re-read every assertion site against it.` })
    }
  }
  return out
}

export function checkCounts(rel, text, derived) {
  const out = []
  const lines = text.split('\n')
  lines.forEach((line, i) => {
    if (HISTORY_LINE.test(line)) return
    for (const rule of COUNT_RULES) {
      const derivation = derived[rule.key]
      if (derivation == null) continue
      for (const re of rule.res ?? [rule.re]) {
        re.lastIndex = 0
        let m
        while ((m = re.exec(line))) {
          const r = rule.parse ? rule.parse(m, derivation) : { tok: m[1] || m[2], want: derivation, what: rule.what }
          if (!r || !r.tok) continue
          const got = toNum(r.tok)
          if (got == null || got === r.want) continue
          out.push({
            severity: 'error',
            check: 'counts',
            where: `${rel}:${i + 1}`,
            message: `states ${r.tok} for ${r.what}; derived ${r.want}. Derive the count, do not carry one.`,
          })
        }
      }
    }
  })
  return out
}
