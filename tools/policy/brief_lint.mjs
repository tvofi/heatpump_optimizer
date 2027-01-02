// Citation linter for .claude/workflows/wave-*-groups.json (issue #411).
//
// WHY THIS EXISTS. A brief is dense with measurements stated as literals --
// line numbers, harness paths, symbol names, budget figures -- and nothing
// checks that any of them still resolves. `.claude/` is on tests/closure.py's
// INERT list, so CI structurally cannot see this directory; this script runs
// by hand and is driven into CI by its own never-scoped job (tests.yml's
// `briefs`, shaped like `browser`'s), the same precedent as
// check-wave-script.mjs and tests/card_browser.mjs.
//
// Four citation classes, each cheap and offline (git objects already on
// disk; no network):
//   1. file paths        -- exist in the tree, or are cited with a tag ref
//                            that actually carries them (`git cat-file -e
//                            <ref>:<path>`, never a fetch).
//   2. path:line          -- the range resolves, and text the brief
//                            attributes to it (a quoted phrase, a curated
//                            code keyword, or a code-shaped identifier pulled
//                            from the words around the citation) is found
//                            there, in its enclosing def/class chain, or --
//                            failing that -- reported at wherever else in the
//                            file it now lives.
//   3. named symbols       -- exist somewhere in the tracked tree, or at a
//                            cited tag.
//   4. structure_budgets.json metrics -- must exist; a literal value quoted
//                            for one is ALWAYS an error (issue #411, class 4:
//                            "not merely stale"), because the fixer is
//                            supposed to re-measure at their own merge base.
// Plus: every `after:` edge names a group in the same file, and every group
// carries the fields a cold pickup needs -- a lintable `brief` and a `resume`
// (#582). Those are checked for presence and type only; see `checkShape`.
//
// A brief whose `resume.stage` is "done" describes finished, merged work: no
// fixer will read it again, so it is not linted -- checking it would only
// report citations that rotted after they stopped mattering.
//
// A citation this script cannot resolve reliably (no anchor text extracted,
// ambiguous shorthand, no tag object present locally) is a WARNING, not a
// failure -- a linter that cries wolf gets bypassed. Run:
//   node tools/policy/brief_lint.mjs [files...]
//   node tools/policy/brief_lint.mjs --repin [files...]   rewrite each moved line pin in place (see repinText)
// A named file is linted as a carry when its basename matches CARRY_FILE_RE
// and as a roster otherwise, so re-running one file reproduces CI's verdict.
//
// The same four classes lint a CARRY file, `dev/programme/carries/carry-<N>.json`
// -- the brief of a stage that has no roster group. See the block above
// `checkCarryShape` for why that shape exists and what each field pays for.
//
// The no-arg (CI) path also runs an acceptance per rule family, because every
// rule here is otherwise deletable in silence -- this job reports what the
// rules FOUND, and finding nothing is what a clean tree and a gutted linter
// both look like. fixtures/wave-1b-931dffe.json pins lintBrief,
// fixtures/shape-defects.json pins checkShape, fixtures/carry-99000*.json pin
// the carry rules in both directions, fixtures/playbook-*.md pin the playbook
// arm (dev/audit/README.md's paths), and a probe pins the driver guard. Each
// states the errors it must still produce; see REQUIRED_931DFFE.

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'
import { COUNT_RULES, checkCounts, derivations, canonList, excludeMoved, listDir, at, locate, gitRead } from './counts.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
export const ROOT = path.resolve(HERE, '..', '..')

const CODE_EXTS = ['py', 'mjs', 'js', 'json', 'yaml', 'yml', 'md', 'sh', 'txt', 'patch', 'out']
export const EXT_RE = CODE_EXTS.join('|')
const EXT_SET = new Set(CODE_EXTS)

// ---------------------------------------------------------------------------
// git plumbing -- every call reads objects already on disk; nothing fetches.

export function git(args, opts = {}) {
  try {
    return gitRead(args, { stdio: ['ignore', 'pipe', 'pipe'], ...opts })
  } catch (e) {
    if (opts.allowFail) return null
    throw e
  }
}

function basenameMap(files) {
  const byBase = new Map()
  for (const f of files) {
    const b = path.posix.basename(f)
    if (!byBase.has(b)) byBase.set(b, [])
    byBase.get(b).push(f)
  }
  return byBase
}

const FIXTURES = at(path.posix.join(path.relative(ROOT, HERE), 'fixtures'))
// Rosters stay under `.claude/workflows/` until they are archived. Live carries
// moved to dev/programme/carries/ (R9-RO-5); a carry still at the old path is
// one this pull request did not move. Both directories are read, and `at`
// follows a carry the move map relocated.
const workflowFiles = (re) => {
  const names = new Set(listDir('.claude/workflows').filter((f) => re.test(f)))
  try {
    for (const f of fs.readdirSync(at('dev/programme/carries'))) if (re.test(f)) names.add(f)
  } catch { /* the directory arrives with the programme move */ }
  return [...names].sort().map((f) => {
    const moved = path.join(ROOT, 'dev', 'programme', 'carries', f)
    if (fs.existsSync(moved)) return moved
    return at(`.claude/workflows/${f}`)
  })
}

let _trackedFiles = null
// The listing of `rev`, or of the checkout when rev is unset. A rev that does
// not resolve throws: falling back to the checkout would resolve a body's cited
// paths against the wrong tree.
export function treeListing(rev, cwd = ROOT) {
  const args = rev ? ['ls-tree', '-r', '--name-only', rev] : ['ls-files']
  return gitRead(args, { cwd, stdio: ['ignore', 'pipe', 'pipe'] })
}

// `cwd` is the acceptance probe's repo; it is never memoized, so the checkout's cache is untouched.
export function trackedFiles(cwd = ROOT) {
  if (cwd === ROOT && _trackedFiles) return _trackedFiles
  // BRIEF_LINT_TREE_REV: body_patch.sh lints a body at the PR head, which is
  // not the caller's checkout; cited paths must resolve in that head's tree.
  const out = treeListing(process.env.BRIEF_LINT_TREE_REV, cwd)
  const list = canonList(out.split('\n').filter(Boolean))
  const files = { set: new Set(list), byBase: basenameMap(list), list }
  if (cwd === ROOT) _trackedFiles = files
  return files
}

const _refResolveCache = new Map()
export function refResolves(ref) {
  if (_refResolveCache.has(ref)) return _refResolveCache.get(ref)
  const out = git(['rev-parse', '--verify', '--quiet', `${ref}^{commit}`], { allowFail: true })
  const ok = !!(out && out.trim())
  _refResolveCache.set(ref, ok)
  return ok
}

const _refFilesCache = new Map()
function refFiles(ref) {
  if (_refFilesCache.has(ref)) return _refFilesCache.get(ref)
  if (!refResolves(ref)) {
    _refFilesCache.set(ref, null)
    return null
  }
  const out = git(['ls-tree', '-r', '--name-only', ref], { allowFail: true })
  const list = out ? out.split('\n').filter(Boolean) : []
  const result = { set: new Set(list), byBase: basenameMap(list) }
  _refFilesCache.set(ref, result)
  return result
}

// Resolve a token against a file listing (either the working tree's or a
// tag's). Exact path wins; otherwise any file sharing the basename -- a bare
// filename in prose ("model_sanity.py") does not commit to a directory, so
// ambiguity between two same-named files is not grounds to call it unresolved.
function lookupPath(listing, token) {
  if (listing.set.has(token)) return token
  const base = path.posix.basename(token)
  const cands = listing.byBase.get(base)
  return cands && cands.length ? cands[0] : null
}

// A token whose basename does not resolve anywhere, but IS a substring of
// some tracked file's basename, is probably brief shorthand ("card.js" for
// ".../heatpump-optimizer-card.js") rather than a rotted citation -- warn,
// don't fail, since this cannot be resolved reliably.
function shorthandCandidates(token) {
  const stem = path.posix.basename(token).replace(/\.[^.]+$/, '')
  if (stem.length < 3) return []
  const { list } = trackedFiles()
  const low = stem.toLowerCase()
  return list.filter((f) => path.posix.basename(f).toLowerCase().includes(low)).slice(0, 5)
}

export function resolvePathToken(token) {
  return lookupPath(trackedFiles(), token)
}

const _tagFileCache = new Map()
// null = ref not resolvable locally (can't verify, no network attempted).
function pathExistsAtRef(ref, token) {
  const key = `${ref}:${token}`
  if (_tagFileCache.has(key)) return _tagFileCache.get(key)
  const listing = refFiles(ref)
  const result = listing === null ? null : !!lookupPath(listing, token)
  _tagFileCache.set(key, result)
  return result
}

function symbolInRefTree(ref, symbol) {
  if (!refResolves(ref)) return null
  const out = git(['grep', '-I', '-l', '-w', '-F', symbol, ref], { allowFail: true })
  return !!(out && out.trim())
}

// One directory is excluded from "does this symbol exist anywhere":
//   .claude/            -- every wave-*-groups.json brief IS the text this
//                          script is scanning, so a symbol it names would
//                          otherwise "exist" by matching its own citation.
//
// `tools/audit/round2` was the second entry, for the same reason in a different
// shape -- write-once evidence, prose ABOUT a finding rather than resolvable
// current state, so a symbol mentioned only there would have passed the check
// on the strength of the report describing the rot. That tree is archived and
// no tracked file starts with the prefix any more, so the entry stopped
// excluding anything and was deleted. IT WAS NOT NOTICED BY ANYTHING: the list
// had no assertion, which is precisely the hole `policy_lint`'s
// `CORPUS_EXCLUDED` assertion was written to close two rounds earlier -- an
// exclusion that names nothing is a destination waiting to be used, because a
// file written at that path later is excluded with no diff to this file for a
// reviewer to see. `assertGrepExcludeBounded` below now bounds this list the
// same way, in BOTH directions.
const SYMBOL_GREP_EXCLUDE = [':!.claude']

// The entries this list cannot lose without the check going quietly vacuous.
// A ceiling alone is half the answer: deleting `.claude` would make every
// symbol cited by a roster "exist" by matching its own citation, and nothing
// downstream would report a thing.
const SYMBOL_GREP_EXCLUDE_FLOOR = [':!.claude']

export function symbolInTree(symbol) {
  const out = git(['grep', '-I', '-l', '-w', '-F', symbol, '--', '.', ...excludeMoved(SYMBOL_GREP_EXCLUDE)], { allowFail: true })
  return !!(out && out.trim())
}

const _fileLinesCache = new Map()
export function fileLines(relPath) {
  if (_fileLinesCache.has(relPath)) return _fileLinesCache.get(relPath)
  let lines = null
  try {
    lines = fs.readFileSync(at(relPath), 'utf8').split('\n')
  } catch {
    lines = null
  }
  _fileLinesCache.set(relPath, lines)
  return lines
}

// ---------------------------------------------------------------------------
// tag-like reference extraction: 7-40 hex chars with at least one a-f letter
// (so a plain decimal count, e.g. a line number, never matches), or the
// literal evidence-tag name. Checked per BRIEF, not per-citation proximity:
// briefs are short paragraphs, and issue #411 licenses "cited together with"
// at that grain.

const SHA_RE = /\b(?=[0-9a-f]{7,40}\b)(?=[0-9a-f]*[a-f][0-9a-f]*\b)[0-9a-f]{7,40}\b/g
const TAG_NAME_RE = /\baudit-round2-evidence\b/g

export function tagRefsIn(text) {
  const refs = new Set()
  for (const m of text.matchAll(SHA_RE)) refs.add(m[0])
  for (const m of text.matchAll(TAG_NAME_RE)) refs.add(m[0])
  return [...refs]
}

// Resolve a path/symbol against every tag ref cited in the brief.
//   'ok'    -- at least one cited ref carries it: tag-scoped, accepted.
//   'error' -- at least one cited ref resolves locally but does NOT carry it,
//              and none that resolves does.
//   'warn'  -- every cited ref is unresolvable locally (nothing to check
//              without a fetch this script will not perform).
//   'none'  -- no ref was cited at all.
export function checkAgainstTags(refs, checkFn) {
  if (refs.length === 0) return { status: 'none' }
  let sawResolvable = false
  for (const ref of refs) {
    const r = checkFn(ref)
    if (r === true) return { status: 'ok', ref }
    if (r === false) sawResolvable = true
  }
  return sawResolvable ? { status: 'error' } : { status: 'warn' }
}

export function reportUnresolvedPath(add, kind, label, token, tagResult, refs) {
  if (tagResult.status === 'warn') {
    add('warning', kind, `${label}: not in the tree; cited tag ref(s) [${refs.join(', ')}] not resolvable locally (no network attempted) -- accepting textual co-citation`)
  } else if (tagResult.status === 'error') {
    add('error', kind, `${label}: not in the tree, and not present at its cited tag ref(s) [${refs.join(', ')}]`)
  } else {
    const short = shorthandCandidates(token)
    if (short.length) {
      add('warning', kind, `${label}: not in the tree and no tag cited; could be shorthand for ${short.join(', ')} -- verify by hand`)
    } else {
      add('error', kind, `${label}: not in the tree, and no tag SHA is cited alongside it`)
    }
  }
}

// ---------------------------------------------------------------------------
// symbol-candidate extraction: code-shaped tokens only, so English prose
// cannot flood the symbol check. Snake_case (>=2 segments, leading
// underscores allowed -- most production helpers here are private),
// SCREAMING_SNAKE, dotted module.symbol, or a genuinely quoted phrase.

export const SNAKE_RE = /\b_*[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b/g
export const SCREAM_RE = /\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b/g
const DOTTED_RE = /\b([a-z][a-z0-9_]*)\.([a-z_][a-z0-9_]*)\b/g
// A single/double quote pair only counts as a quoted PHRASE when the opening
// mark is preceded by whitespace/bracket/punctuation (or string start) and
// the closing mark is followed by the same -- otherwise `scipy's` and
// `jac's f0` read as a spurious quotation spanning both possessives.
const QUOTED_RE = /(?:^|[\s([{:,\u2014-])['"]([^'"\n]{3,60})['"](?=[\s.,;:)\]}!?\u2014-]|$)/g

// Common code keywords that are legitimate anchors for a path:line citation
// ("the return around :1152") but too generic to run through the tree-wide
// named-symbol check.
const KEYWORD_ANCHORS = ['return', 'raise', 'assert', 'yield', 'except', 'elif', 'lambda', 'continue', 'break']

export function symbolCandidates(text) {
  const out = new Set()
  for (const m of text.matchAll(SNAKE_RE)) out.add(m[0])
  for (const m of text.matchAll(SCREAM_RE)) out.add(m[0])
  return [...out]
}

export function dottedCandidates(text) {
  const out = []
  for (const m of text.matchAll(DOTTED_RE)) {
    if (EXT_SET.has(m[2])) continue // "card_geometry.mjs" is a path, not module.symbol
    out.push({ module: m[1], symbol: m[2], full: m[0] })
  }
  return out
}

export function quotedPhrases(text) {
  const out = new Set()
  for (const m of text.matchAll(QUOTED_RE)) {
    const p = m[1].trim()
    if (/[a-zA-Z]/.test(p) && p.length >= 4) out.add(p)
  }
  return [...out]
}

function keywordsIn(text) {
  return KEYWORD_ANCHORS.filter((k) => new RegExp(`\\b${k}\\b`).test(text))
}

export function resolveModuleFile(moduleName) {
  const { byBase } = trackedFiles()
  for (const ext of ['py', 'mjs', 'js']) {
    const cands = byBase.get(`${moduleName}.${ext}`)
    if (cands && cands.length) return cands[0]
  }
  return null
}

// ---------------------------------------------------------------------------
// class 1 + 2 path tokens

export const PATH_TOKEN_RE = new RegExp(
  `\\b(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(?:${EXT_RE})\\b`,
  'g'
)
export const PATHLINE_RE = new RegExp(
  `(?<pth>(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(?:${EXT_RE}))` +
    `:(?<start>\\d+)(?:[-\u2013](?<end>\\d+))?\\+?`,
  'g'
)
// Bare `:N` (optionally a range) not already part of a path:line match -- the
// anchored form fixer.md's citation guidance prefers, back-referencing a
// module.symbol mentioned nearby in the same brief.
const BARE_LINE_RE = /(?<!\w)(?<!\.\w{1,4}):(?<start>\d+)(?:[-\u2013](?<end>\d+))?(?!\d)/g

// A brief that says "do not go looking for X" or "X does not exist" is
// documenting an ABSENCE on purpose (a fixer trap), not citing something it
// expects to resolve. Skip those rather than reporting the rot the brief
// already named.
export const NEGATION_RE = /\b(?:do not go looking for|must not exist|should not exist|never existed|does not exist|whose source is (?:only )?in)\s*$/i

const DEF_RE_PY = /^(\s*)(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)/
const DEF_RE_JS = /^(\s*)(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_]\w*)/

function enclosingScopeChain(lines, zeroBasedLine, isJs) {
  const chain = []
  let indentLimit = Infinity
  const defRe = isJs ? DEF_RE_JS : DEF_RE_PY
  for (let i = Math.min(zeroBasedLine, lines.length - 1); i >= 0; i--) {
    const m = lines[i].match(defRe)
    if (m) {
      const indent = m[1].length
      if (indent < indentLimit) {
        chain.push(m[2])
        indentLimit = indent
        if (indent === 0) break
      }
    }
  }
  return chain
}

function windowText(lines, startLine, endLine, pad) {
  const s = Math.max(0, startLine - 1 - pad)
  const e = Math.min(lines.length, endLine + pad)
  return lines.slice(s, e).join('\n')
}

// The enclosing sentence/clause around a citation: bounded by `.` or `;`
// followed by whitespace (or the string's ends), capped at `radius` so one
// run-on paragraph cannot swallow an unrelated citation's anchor text. This
// is what keeps two citations in the same sentence -- a path:line and,
// thirty words later, an unrelated quoted phrase about a different file --
// from cross-contaminating each other's anchors.
function clauseWindow(text, idx, radius) {
  const isBoundary = (i) => /[.;]/.test(text[i]) && (i + 1 >= text.length || /\s/.test(text[i + 1]))
  let start = idx
  let end = idx
  while (start > 0 && !isBoundary(start - 1)) start--
  while (end < text.length && !isBoundary(end)) end++
  const s = Math.max(start, idx - radius)
  const e = Math.min(end + 1, idx + radius)
  return text.slice(s, e)
}

function anchorCandidatesFor(context, excludeStems) {
  const cands = new Set()
  for (const p of quotedPhrases(context)) cands.add(p)
  for (const k of keywordsIn(context)) cands.add(k)
  for (const s of symbolCandidates(context)) {
    if (!excludeStems.has(s)) cands.add(s)
  }
  return [...cands]
}

// Every line a candidate sits on, 1-based. One place is a pin that moved and can
// be re-pinned by rule; several is a pin whose target a person has to choose.
function candidateLines(lines, candidate) {
  const out = []
  lines.forEach((l, i) => { if (l.includes(candidate)) out.push(i + 1) })
  return out
}

export function checkPathLine(relPath, start, end, context, excludeStems, exact) {
  const lines = fileLines(relPath)
  if (!lines) return { ok: false, reason: `${relPath} could not be read` }
  // A file ending in a newline splits into one empty element past its last line.
  const lineCount = lines.length - (lines[lines.length - 1] === '' ? 1 : 0)
  if (start > lineCount) return { ok: false, reason: `line ${start} is past end of file (${lineCount} lines)` }
  const isJs = /\.(mjs|js)$/.test(relPath)
  const pad = exact ? 0 : 1 // an explicit range is checked as given; a single line gets +-1 for off-by-one
  const win = windowText(lines, start, end ?? start, pad)
  const candidates = anchorCandidatesFor(context, excludeStems)
  if (candidates.length === 0) {
    return { ok: true, warn: true, reason: 'no anchor text extracted near the citation; line range only' }
  }
  const chain = enclosingScopeChain(lines, start - 1, isJs)
  for (const c of candidates) {
    if (win.includes(c)) return { ok: true, matched: c }
    if (chain.includes(c)) return { ok: true, matched: c, via: 'enclosing scope' }
  }
  // A pin whose anchor sits at exactly one other place has moved, not rotted:
  // the cited fact is still in the file, so it is a warning that names the new
  // line and `--repin` rewrites it (R11-PRE-SHARED-FILES: a line pin is
  // regenerated, not hand-edited inside every pull request that shifts a file).
  // A clause that quotes a phrase cites that phrase, so the quoted phrases
  // alone decide where the pin went: each must sit at exactly one place and all
  // at the same line, and one that is gone or repeated keeps the error. A
  // keyword or symbol of the clause never stands in for a missing phrase.
  // Without a quoted phrase the most specific candidate found anywhere decides.
  // One found at several places stays an error, because no rule picks among them.
  const cited = `${relPath}:${start}${end ? '-' + end : ''}`
  const ambiguous = (c, at) => ({ ok: false, reason: `'${c}' not found near ${cited}; found at ${at.length} places instead (lines ${at.slice(0, 5).join(', ')}${at.length > 5 ? ', ...' : ''}), so the pin is ambiguous` })
  const moved = (c, line) => {
    const to = { start: line, end: end ? Math.min(lineCount, line + (end - start)) : undefined }
    return { ok: true, warn: true, movedTo: to,
      reason: `'${c}' moved from ${cited} to line ${to.start}${to.end ? '-' + to.end : ''}, its one place in the file; re-pin with \`brief_lint.mjs --repin\`` }
  }
  const quoted = quotedPhrases(context).filter((p) => candidates.includes(p))
  if (quoted.length) {
    const places = quoted.map((c) => ({ c, at: candidateLines(lines, c) }))
    const lost = places.filter((p) => p.at.length === 0).map((p) => p.c)
    if (lost.length) return { ok: false, reason: `the quoted anchor [${lost.join(', ')}] is not found near ${cited}, or anywhere else in the file` }
    const several = places.find((p) => p.at.length > 1)
    if (several) return ambiguous(several.c, several.at)
    const at = [...new Set(places.map((p) => p.at[0]))]
    if (at.length > 1) return { ok: false, reason: `the quoted anchors [${quoted.join(', ')}] are not found near ${cited} and sit at different lines (${at.join(', ')}), so the pin is ambiguous` }
    return moved(places.sort((a, b) => b.c.length - a.c.length)[0].c, at[0])
  }
  const bySpecificity = [...candidates].sort((a, b) => b.length - a.length)
  for (const c of bySpecificity) {
    const at = candidateLines(lines, c)
    if (at.length === 1) return moved(c, at[0])
    if (at.length > 1) return ambiguous(c, at)
  }
  return { ok: false, reason: `none of [${bySpecificity.join(', ')}] found near ${cited}, or anywhere else in the file` }
}

// ---------------------------------------------------------------------------
// class 4: structure_budgets.json metrics

let _budgets = null
export function budgets() {
  if (_budgets) return _budgets
  _budgets = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests', 'structure_budgets.json'), 'utf8'))
  return _budgets
}

export function resolveMetricName(word) {
  const b = budgets()
  if (word in b) return word
  const suffix = `_${word}`
  const hits = Object.keys(b).filter((k) => k.endsWith(suffix))
  if (hits.length === 0) return null
  hits.sort((a, c) => a.length - c.length) // shortest match wins a suffix tie
  return hits[0]
}

// `word NUMBER <comparator> NUMBER` -- the literal-figure shape #411 names.
export const METRIC_LITERAL_RE = /\b([a-z][a-z_]{2,})\s+(\d+(?:\.\d+)?)\s*(<=|>=|==|<|>)\s*(\d+(?:\.\d+)?)\b/g

// ---------------------------------------------------------------------------
// class 3-narrow: VERSION drift. Checked against the live root VERSION file
// (not flagged unconditionally like a budget), because the brief is
// asserting the current release, not instructing a re-measurement.

let _liveVersion
export function liveVersion() {
  if (_liveVersion !== undefined) return _liveVersion
  try {
    _liveVersion = fs.readFileSync(path.join(ROOT, 'VERSION'), 'utf8').trim()
  } catch {
    _liveVersion = null
  }
  return _liveVersion
}

const VERSION_ARROW_RE = /\bVERSION\b[^.\n]{0,40}?(\d+\.\d+\.\d+)\s*->\s*(\d+\.\d+\.\d+)/g
const VERSION_DIRECT_RE = /\bVERSION\b(?:\s+is\s+|\s*==\s*|\s+)(\d+\.\d+\.\d+)\b/g

function versionLiteralsIn(text) {
  const claims = new Set()
  for (const m of text.matchAll(VERSION_ARROW_RE)) claims.add(m[2])
  for (const m of text.matchAll(VERSION_DIRECT_RE)) claims.add(m[1])
  return [...claims]
}

// ---------------------------------------------------------------------------
// class 5: derived counts (#581)
//
// #581 asked for the literal-metric rule of class 4 to be widened to "the other
// kinds of number a brief asserts" -- coverage percentages, statement and file
// counts, page and field counts, any `N of M` -- and set its own acceptance
// test: how many of its ten stale figures would a rule catch WITHOUT flagging
// something legitimate. That rule was built and driven before this one, over
// the 29 briefs a `resume.stage` other than "done" leaves linted, at 244ea5f.
// It reported 20 figures. Five were the defect, four figures between them.
// Fifteen were not, and they fell into the two families #581 predicted: a
// threshold repeated in prose (one `30-50 LOC` sweep window accounts for five
// of them on its own) and evidence from a completed measurement, which is the
// thing a brief exists to carry. Three wrong reports for every right one, on a
// corpus written by seats who mostly did anchor -- four of the fifteen name
// their anchor in the sentence the rule read, and the rule could not see it. #581's own criterion returns "close it", and shape matching is not
// in this file for that reason.
//
// What is here instead is the half of #581 that resolves rather than guesses.
// policy_lint.mjs already derives counts from the artefacts that answer
// them and refuses a policy file that states a different one. Both of #581's
// guards come free: a CORRECT figure passes, so provenance is never demanded,
// and a figure whose name resolves to no derivation -- a threshold, a budget
// ratio, an issue number -- is never looked at. That check had simply never
// read a brief: POLICY_GLOBS matches CLAUDE.md, `.claude/rules/*.md` and the
// role contracts, and matches no `wave-*-groups.json` at all. Rosters are where
// #581 says the stale figures got carried.
//
// `modules` is left out, and that is a measurement rather than a taste. Driven
// over all 59 briefs at 244ea5f it produced every hit the eight rules produced
// -- four, every one about a subset or a coverage denominator. Policy prose
// says "N modules" about the tree; brief prose says it about a subset ("do not
// expand this group into those 15 modules") or about a coverage denominator
// ("38 of 48 modules have errors").
//
// WHAT THIS REPORTS ON THE LIVE ROSTERS TODAY: nothing, and that is measured
// rather than assumed. The seven rules match zero times across the 29 linted
// briefs; adding a 25th key to tests/structure_budgets.json -- literally "the
// day a budget is added" -- leaves this file at TOTAL 0 over all four rosters.
// The one brief that states the ratchet's metric count is W5-G5, whose stage is
// "done", so STAGE_SKIP passes over it, which is right: a merged brief will not
// be read again and a stale count in it misleads nobody. So the class is held
// ENTIRELY by its two fixtures until a live brief states one of the seven, and
// a reader who takes the live silence for coverage has it backwards. An earlier
// draft of this comment claimed that live figure and shipped the claim; the
// review drove the budget-file mutation above and refuted it.
const BRIEF_COUNT_KEYS = new Set(COUNT_RULES.map((r) => r.key).filter((k) => k !== 'modules'))

let _briefDerived
// checkCounts skips any rule whose derivation is absent, so deleting a key is
// the whole mechanism for excluding its rule -- no second scanner, no forked
// copy of the loop that would drift from the policy one.
function briefDerivations() {
  if (_briefDerived) return _briefDerived
  _briefDerived = {}
  for (const [k, v] of Object.entries(derivations())) {
    if (BRIEF_COUNT_KEYS.has(k)) _briefDerived[k] = v
  }
  return _briefDerived
}

// ---------------------------------------------------------------------------
// per-brief lint

function lintBrief(groupName, brief, findings, repins = null) {
  const add = (severity, kind, message) => findings.push({ group: groupName, severity, kind, message })
  const briefTagRefs = tagRefsIn(brief)

  const pathlineMatches = [...brief.matchAll(PATHLINE_RE)]
  const pathlineSpans = pathlineMatches.map((m) => [m.index, m.index + m[0].length])
  const insidePathline = (i) => pathlineSpans.some(([s, e]) => i >= s && i < e)

  // --- class 1: bare file paths (no line number) ------------------------
  const seenBarePaths = new Set()
  for (const m of brief.matchAll(PATH_TOKEN_RE)) {
    if (insidePathline(m.index)) continue // covered by class 2 below
    const token = m[0]
    if (seenBarePaths.has(token)) continue
    seenBarePaths.add(token)
    if (NEGATION_RE.test(brief.slice(Math.max(0, m.index - 60), m.index))) continue // brief asserts this does NOT exist
    if (resolvePathToken(token)) continue
    const tagResult = checkAgainstTags(briefTagRefs, (ref) => pathExistsAtRef(ref, token))
    if (tagResult.status === 'ok') continue
    reportUnresolvedPath(add, 'path', token, token, tagResult, briefTagRefs)
  }

  // --- class 2: path:line -------------------------------------------------
  for (const m of pathlineMatches) {
    const token = m.groups.pth
    const start = Number(m.groups.start)
    const end = m.groups.end ? Number(m.groups.end) : undefined
    const label = `${token}:${start}${end ? '-' + end : ''}`
    const resolved = resolvePathToken(token)
    if (!resolved) {
      const tagResult = checkAgainstTags(briefTagRefs, (ref) => pathExistsAtRef(ref, token))
      if (tagResult.status === 'ok') continue
      reportUnresolvedPath(add, 'path:line', label, token, tagResult, briefTagRefs)
      continue
    }
    const context = clauseWindow(brief, m.index, 220)
    const stems = new Set([token, path.posix.basename(token), path.posix.basename(token).replace(/\.[^.]+$/, '')])
    const r = checkPathLine(resolved, start, end, context, stems, end !== undefined)
    if (!r.ok) add('error', 'path:line', `${label}: ${r.reason}`)
    else if (r.warn) add('warning', 'path:line', `${label}: ${r.reason}`)
    if (r.movedTo && repins) {
      const sep = m[0].slice(token.length + 1 + m.groups.start.length, token.length + 2 + m.groups.start.length)
      const tail = m[0].endsWith('+') ? '+' : ''
      repins.push({ index: m.index, length: m[0].length,
        text: `${token}:${r.movedTo.start}${end ? sep + r.movedTo.end : ''}${tail}` })
    }
  }

  // --- class 2b: bare :line anchored forms -------------------------------
  for (const m of brief.matchAll(BARE_LINE_RE)) {
    if (insidePathline(m.index)) continue
    const start = Number(m.groups.start)
    const end = m.groups.end ? Number(m.groups.end) : undefined
    const before = brief.slice(Math.max(0, m.index - 150), m.index)
    const dotted = dottedCandidates(before).pop()
    if (!dotted) continue // no resolvable file context: leave to the symbol check
    const resolvedFile = resolveModuleFile(dotted.module)
    if (!resolvedFile) continue
    const label = `${dotted.full}:${start}${end ? '-' + end : ''}`
    // Tight, asymmetric window: the qualifying phrase for a bare back-
    // reference sits mostly BEFORE it ("the return around :1152"); a wide
    // symmetric window pulls in the NEXT clause's unrelated symbols.
    const context = brief.slice(Math.max(0, m.index - 70), Math.min(brief.length, m.index + 15))
    const stems = new Set([dotted.module, dotted.symbol, dotted.full])
    const r = checkPathLine(resolvedFile, start, end, context, stems, false)
    if (!r.ok) add('error', 'path:line (anchored)', `${label} (${resolvedFile}): ${r.reason}`)
    else if (r.warn) add('warning', 'path:line (anchored)', `${label}: ${r.reason}`)
    if (r.movedTo && repins) {
      const sep = end ? m[0].slice(1 + m.groups.start.length, 2 + m.groups.start.length) : ''
      repins.push({ index: m.index, length: m[0].length, text: `:${r.movedTo.start}${end ? sep + r.movedTo.end : ''}` })
    }
  }

  // --- class 3: named symbols ---------------------------------------------
  const consumedStems = new Set()
  for (const m of pathlineMatches) consumedStems.add(path.posix.basename(m.groups.pth).replace(/\.[^.]+$/, ''))
  for (const m of brief.matchAll(PATH_TOKEN_RE)) consumedStems.add(path.posix.basename(m[0]).replace(/\.[^.]+$/, ''))

  for (const d of dottedCandidates(brief)) {
    const resolvedFile = resolveModuleFile(d.module)
    if (!resolvedFile) continue
    const lines = fileLines(resolvedFile)
    if (lines && lines.some((l) => l.includes(d.symbol))) continue
    if (symbolInTree(d.symbol)) continue
    const tagResult = checkAgainstTags(briefTagRefs, (ref) => symbolInRefTree(ref, d.symbol))
    if (tagResult.status === 'ok') continue
    if (tagResult.status === 'warn') {
      add('warning', 'symbol', `${d.full}: '${d.symbol}' not found in ${resolvedFile}; cited tag ref(s) not resolvable locally`)
    } else if (tagResult.status === 'error') {
      add('error', 'symbol', `${d.full}: '${d.symbol}' not found in ${resolvedFile}, and not present at its cited tag ref(s)`)
    } else {
      add('error', 'symbol', `${d.full}: '${d.symbol}' not found in ${resolvedFile}`)
    }
  }

  for (const s of symbolCandidates(brief)) {
    if (consumedStems.has(s)) continue
    if (resolveMetricName(s)) continue // valid bare metric mention; the literal-value case is handled below
    if (symbolInTree(s)) continue
    const tagResult = checkAgainstTags(briefTagRefs, (ref) => symbolInRefTree(ref, s))
    if (tagResult.status === 'ok') continue
    if (tagResult.status === 'warn') {
      add('warning', 'symbol', `'${s}': not found in the tracked tree; cited tag ref(s) not resolvable locally`)
    } else {
      // 'error' (a cited tag resolves locally but does not carry it) and
      // 'none' (no tag cited at all) both mean the same thing here: nothing
      // in this run can find the symbol anywhere it could legitimately live.
      add('error', 'symbol', `'${s}': not found in the tracked tree${tagResult.status === 'error' ? ', and not present at its cited tag ref(s)' : ' (no tag cited either)'}`)
    }
  }

  // --- class 4: structure_budgets.json metric literals --------------------
  for (const m of brief.matchAll(METRIC_LITERAL_RE)) {
    const metric = resolveMetricName(m[1])
    if (!metric) continue // not metric-shaped prose; already covered by the symbol check
    add('error', 'metric', `'${m[1]} ${m[2]} ${m[3]} ${m[4]}' cites a literal value for ${metric}; #411 rule 4: a fixer must re-measure at their own merge base, a literal is always an error`)
  }

  // --- class 3-narrow: VERSION literals ------------------------------------
  const lv = liveVersion()
  if (lv) {
    for (const claim of versionLiteralsIn(brief)) {
      if (claim !== lv) add('error', 'version', `VERSION ${claim} cited; live VERSION is ${lv}`)
    }
  }

  // --- class 5: derived counts ---------------------------------------------
  for (const f of checkCounts('brief', brief, briefDerivations())) {
    add('error', 'counts', `${f.message} (brief line ${f.where.split(':').pop()})`)
  }
}

function lintAfterEdges(groups, findings) {
  const names = new Set(groups.filter((g) => typeof g?.group === 'string').map((g) => g.group))
  for (const g of groups) {
    // `after` is iterated, so a string here would silently walk its characters.
    if (!Array.isArray(g?.after)) continue
    for (const dep of g.after) {
      if (!names.has(dep)) {
        findings.push({ group: g.group, severity: 'error', kind: 'after', message: `after: '${dep}' names no group in this file` })
      }
    }
  }
}

// ---------------------------------------------------------------------------
// roster shape (#582)
//
// A roster promises two things to a seat picking a lane up cold: a `brief` this
// script can check, and a `resume` saying where the lane restarts. Nothing
// checked either. A group missing `brief` threw a TypeError out of lintBrief --
// and because the no-arg run lints in sorted order with nothing catching, ONE
// malformed roster suppressed every later roster's findings and the fixture
// vacuity assertion with them. A group missing `resume` was accepted in
// silence, which is the deficit #582 names.
//
// These check PRESENCE AND TYPE, never truthfulness. Deliberately no vocabulary
// check on `stage`: only the exact string "done" skips a brief, so every
// misspelling already fails safe by linting MORE, and a `stage` that simply
// lies about a lane's state passes a vocabulary check anyway. A rule that
// catches only the safe direction would look like protection and add none.
//
// TWO THINGS THIS MUST NOT DO, both found by the acceptance fixture below when
// an earlier draft did them.
//   * It does not gate lintBrief. A group missing `resume` still has its
//     citations checked; the missing field is reported beside them. Letting a
//     shape failure silence the citation check is one check disabling another,
//     which is the defect class this repository keeps paying for -- the draft
//     that did it removed all nine of the fixture's acceptance pins and the
//     vacuity assertion is what caught it.
//   * It does not run on the fixture, which is a FROZEN SNAPSHOT of the roster
//     at 931dffe, when nine of its fifteen groups carried no `resume` at all.
//     Those absences are the historical record and are not defects to repair;
//     reporting them would invite a later seat to "fix" the fixture and destroy
//     what it pins.
const STAGE_SKIP = 'done'
const ROSTER_LIB = path.join(ROOT, 'tools', 'audit', 'seat', 'roster_lib.py')

// A roster, its done stages as roster_lib.py reads them: the one rule for "done"
// lives there. A roster with no such stage asks nothing, so it starts no python.
function readRoster(file) {
  const data = JSON.parse(fs.readFileSync(file, 'utf8'))
  if (!Array.isArray(data?.groups) || !data.groups.some((g) => g?.resume?.stage === STAGE_SKIP)) return data
  return JSON.parse(execFileSync('python3', [ROSTER_LIB, 'read', file], { encoding: 'utf8', maxBuffer: 1 << 28 }))
}

// Reports shape defects. Purely additive: it never decides what gets linted.
function checkShape(groups, findings) {
  const bad = (group, message) => findings.push({ group, severity: 'error', kind: 'shape', message })
  if (groups.length === 0) {
    findings.push({ group: '(file)', severity: 'warning', kind: 'shape', message: 'roster has no groups, so it asserts nothing' })
  }
  const seen = new Set()
  groups.forEach((g, i) => {
    const named = g && typeof g.group === 'string' && g.group.trim()
    const label = named ? g.group : `(index ${i})`
    if (!g || typeof g !== 'object' || Array.isArray(g)) {
      bad(label, 'group entry is not an object')
      return
    }
    if (!named) {
      bad(label, '`group` is missing or is not a non-empty string')
    } else if (seen.has(g.group)) {
      bad(label, 'duplicate group id; an `after` edge and a resume both become ambiguous')
    } else {
      seen.add(g.group)
    }
    if (typeof g.brief !== 'string' || !g.brief.trim()) {
      bad(label, '`brief` is missing or is not a non-empty string, so no citation in it can be checked')
    }
    if (!g.resume || typeof g.resume !== 'object' || Array.isArray(g.resume)) {
      bad(label, '`resume` is missing or is not an object; the lane cannot be picked up cold without one')
    } else if (typeof g.resume.stage !== 'string' || !g.resume.stage.trim()) {
      bad(label, '`resume.stage` is missing or is not a non-empty string')
    }
    // #2733's second invariant: a live group lists at least one issue. A
    // warning, not an error, so roster_edit's --push gate and a fly-in's
    // registration are never blocked; read only on a group of the
    // orchestrator's schema (one carrying `issues` or `fixes`), and live is
    // this linter's own rule: every stage but STAGE_SKIP.
    const wired = ['issues', 'fixes'].filter((k) => Array.isArray(g[k]))
    if (wired.length && g.resume?.stage !== STAGE_SKIP && wired.every((k) => g[k].length === 0)) {
      findings.push({ group: label, severity: 'warning', kind: 'issues', message: 'a live group lists no issue in `issues` or `fixes` (#2733 invariant 2)' })
    }
    // lintAfterEdges skips a non-array `after` rather than walking its
    // characters, so without this a string here would pass in silence.
    if (g.after !== undefined && !Array.isArray(g.after)) {
      bad(label, '`after` is present but is not an array')
    }
    // check_scopes.py --open-cards would read a word here as unmarked.
    if (g.gates_finders !== undefined && typeof g.gates_finders !== 'boolean') {
      bad(label, '`gates_finders` is present but is not true or false')
    }
  })
}


// A group's `files` and `hot_files` are what keeps two groups that edit one
// file apart, so a name nothing in the tree answers to orders nothing (#5378).
// A file still to be written is listed in a group's `new_files`. A group whose
// work has landed or will not be done is not read: its list is history.
function checkFiles(groups, findings) {
  const live = groups.filter((g) => g && typeof g === 'object')
  for (const g of live) {
    if (g.new_files !== undefined && !Array.isArray(g.new_files)) {
      findings.push({ group: g.group, severity: 'error', kind: 'shape', message: '`new_files` is present but is not an array' })
    }
  }
  const planned = live.flatMap((g) => (Array.isArray(g.new_files) ? g.new_files : []))
  const { set, list } = rawTree() // a roster names a file where it is now
  // A `files` entry is a path or a directory; a `hot_files` one may be its tail.
  const held = (p, tail) => set.has(p) || planned.includes(p)
    || list.some((f) => f.startsWith(p.replace(/\/?$/, '/')) || (tail && f.endsWith(`/${p}`)))
    || (tail && planned.some((f) => f.endsWith(`/${p}`)))
  const dead = live.flatMap((g) => ['files', 'hot_files'].flatMap((key) =>
    (Array.isArray(g[key]) ? g[key] : []).filter((p) => !held(String(p), key === 'hot_files')).map((p) => ({ g, key, p }))))
  if (!dead.length) return
  const landed = new Set(JSON.parse(execFileSync('python3', [ROSTER_LIB, 'landed-stages'], { encoding: 'utf8' })))
  for (const { g, key, p } of dead) {
    if (landed.has(g.resume?.stage)) continue
    findings.push({ group: g.group, severity: 'error', kind: 'files', message: `\`${key}\` names '${p}', which is no file in the tree; correct it, or list a file still to be written in \`new_files\`` })
  }
}

// ---------------------------------------------------------------------------
// carry files (dev/programme/carries/carry-<N>.json)
//
// WHY A SECOND SHAPE. `.claude/rules/finding-propagation.md` sends a finding
// that constrains a later stage to that stage's own brief. A stage with a
// wave-roster group has one -- the group's `brief` string, linted above. A
// stage with NO roster group had no destination but
// `docs/plan-2026-09-open-issues.md`, one document every such carry had to
// queue on: #708, #711, #717 and #718 each touch that file and nothing else.
// A carry file is that stage's brief, one file per destination issue, so two
// branches carrying to two stages never write the same file.
//
// The required fields are not a schema someone liked. Each one is a sentence
// of the rule that a reviewer would otherwise have to take on trust:
//   from      -- the producing pull request ("its body names the file and the
//                stage that received it").
//   effect    -- which of the rule's THREE effects this is. Free text here
//                would let "worth knowing" back in, which is the adjective the
//                rule refuses by name.
//   control   -- "established by measurement with its null control"; a carry
//                without the perturbation cannot be re-checked after a rebase.
//   remeasure -- "give the numbers a re-measurement instruction"; figures in a
//                brief are snapshots.
//   brief     -- the carry text, linted for citations exactly like a roster's.
//
// TWO DESTINATIONS IS THE FAILURE THIS REPLACES, so it is refused: a carry
// file for an issue a live roster group (any stage but STAGE_SKIP) already
// covers is an error naming the group, because the group's brief is that stage's destination and a reader
// who finds two trusts neither (the rule says so about role contracts, and it
// is the same argument).
//
// An EMPTY `carries` array is an error, not a pass: a destination that exists
// and holds nothing is what a deleted carry looks like.
//
// WHAT THIS SCAN CANNOT SEE, stated so nobody reads more into it. There are
// FOUR cases, and a check decides two of them:
//
//   1. A carry file that was never created is not in the scan, so no rule here
//      reports it; `CARRY: N` printing zero is a fact for a reader, not a
//      check.
//   2. A body naming a destination NOT IN THE TREE is refused one layer up, by
//      policy_lint.mjs's --pr-body rule on `## Forward-carry`, and that is a
//      required check.
//   3. A body naming a destination that IS in the tree and received nothing
//      this round PASSES BOTH LAYERS. The rule tests EXISTENCE, NOT
//      AUTHORSHIP: it asks resolvePathToken whether the file is there, never
//      whether this branch wrote it. Do not read case 2 as "a body naming a
//      carry it did not write is refused" -- that sentence stood here, and it
//      was false by exactly this margin.
//   4. A pull request that OWED a carry and wrote `none` is decided by neither
//      layer. That needs knowing a finding existed, which no file in the tree
//      knows.
//
// Cases 3 and 4 stay with the fix reviewer (fix-review.md step 10) by design
// rather than by omission, and case 3 is the one that looks like an oversight,
// so here is why it is not. It reads as tree-decidable -- the named path either
// is or is not in this branch's three-dot diff -- but the section is prose and
// the rule collects EVERY path token in it, so that predicate tests the
// citations too. Measured before being refused, on the 11 pull requests open on
// 2026-09-10: of the 6 whose `## Forward-carry` was not `none`, 6 name at least
// one path that is not in their own diff, and every one of the 6 is legitimate
// -- a mechanism cited as context, a destination named as OWED but deliberately
// unwritten because it is policy the owner must approve, a `none` whose prose
// says which rule it is `none` under. Re-measure rather than trusting that
// count: gh pr list --state open --json number,body,files, tokens by
// PATH_TOKEN_RE and MDC_PATH_RE over the section. A predicate that reddens 6 of
// 6 is one every seat learns to route around, which is worse than the gap it
// closes. Soundness needs a section grammar that separates the destination from
// the citation; absent that grammar, case 3 collapses into case 4's judgement
// and belongs where case 4 already is.
export const CARRY_FILE_RE = /^carry-(\d+)\.json$/
export const ROSTER_FILE_RE = /^wave-.*-groups\.json$/
export const ROSTERS_DIR = path.join(ROOT, 'dev', 'programme', 'rosters')
const CARRY_EFFECTS = new Set(['narrows', 'invalidates', 'removes'])
const CARRY_FIELDS = ['from', 'effect', 'control', 'remeasure', 'brief']

// Every issue number a LIVE roster group claims. Read from the same files the
// no-arg run lints, so a group added tomorrow closes its own destination.
//
// A group at STAGE_SKIP is not indexed, by the same constant that skips its
// brief. Before 2026-09-17 this indexed it anyway, so for an issue only done
// groups covered the one destination the linter accepted was a brief the same
// linter calls unread and web-fix-wave.js dispatches nobody from: PR #1072's
// round-2 verdict (5703182791) blocked `carry-missing` on exactly that, a carry
// in W4D-G9's done brief for #954. The owner's ruling (#201, 5708947495) sends
// such a carry to carry-<N>.json. A live group anywhere still wins, in either
// order, so a stage reopened as a group closes the carry file again.
export function rosterIssues(dir) {
  const out = new Map()
  let files
  try {
    // No argument reads the roster directory (roster_lib.ROSTERS_DIR) as well as workflowFiles(): a default
    // that read only the latter indexed one issue, so the live-group refusal never fired in CI (#2896 A1).
    const d = dir ?? ROSTERS_DIR
    files = fs.readdirSync(d).filter((f) => ROSTER_FILE_RE.test(f)).sort().map((f) => path.join(d, f))
    if (!dir) files = [...new Set([...files, ...workflowFiles(ROSTER_FILE_RE)])]
  } catch {
    return out
  }
  for (const f of files) {
    const n = path.basename(f)
    let data
    try {
      data = readRoster(f)
    } catch {
      continue // that roster's own parse error is reported by lintFile
    }
    for (const g of data?.groups ?? []) {
      if (g?.resume?.stage === STAGE_SKIP) continue
      for (const num of g?.issues ?? []) {
        // A roster records issues as ints today. Reading ONLY ints made the
        // collision rule decay in silence: one roster written with "681"
        // instead of 681 would hand that stage a second destination and
        // report nothing, which is the exact failure this file replaces.
        // Coerced here rather than trusted, so the rule survives the typo.
        const id = typeof num === 'number' ? num : /^\s*\d+\s*$/.test(num) ? Number(num) : NaN
        if (Number.isInteger(id) && id > 0 && !out.has(id)) out.set(id, `${n} ${g.group}`)
      }
    }
  }
  return out
}

// Reports shape defects in one carry file. Like checkShape, purely additive:
// a carry whose fields are wrong still has its `brief` citations checked, so
// one defect never hides another.
export function checkCarryShape(file, data, findings, roster) {
  const label = path.posix.basename(file)
  const bad = (message, kind = 'carry') => findings.push({ group: label, severity: 'error', kind, message })
  const m = CARRY_FILE_RE.exec(label)
  const fromName = m ? Number(m[1]) : null

  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    bad('carry file is not a JSON object')
    return
  }
  if (typeof data.issue !== 'number' || !Number.isInteger(data.issue) || data.issue <= 0) {
    bad('`issue` is missing or is not a positive integer; nothing says which stage this carries to')
  } else if (fromName !== null && data.issue !== fromName) {
    bad(`\`issue\` is ${data.issue} but the filename says ${fromName}; a seat looking for its own stage opens the filename`)
  } else if (roster.has(data.issue)) {
    bad(
      `issue ${data.issue} already has a live roster group (${roster.get(data.issue)}), whose \`brief\` is that stage's destination. ` +
        'Two destinations is the failure this file replaces: carry it to the group instead.'
    )
  }
  if (typeof data.stage !== 'string' || !data.stage.trim()) {
    bad('`stage` is missing or is not a non-empty string; the issue number alone does not say what the stage is')
  }
  if (!Array.isArray(data.carries)) {
    bad('`carries` is missing or is not an array')
    return
  }
  if (data.carries.length === 0) {
    bad('`carries` is empty; a destination that exists and holds nothing reads exactly like a carry that was never written')
  }
  data.carries.forEach((c, i) => {
    if (!c || typeof c !== 'object' || Array.isArray(c)) {
      bad(`carry ${i} is not an object`)
      return
    }
    for (const f of CARRY_FIELDS) {
      if (typeof c[f] !== 'string' || !c[f].trim()) {
        bad(`carry ${i}: \`${f}\` is missing or is not a non-empty string`)
      }
    }
    if (typeof c.effect === 'string' && c.effect.trim() && !CARRY_EFFECTS.has(c.effect)) {
      bad(
        `carry ${i}: \`effect\` is ${JSON.stringify(c.effect)}, not one of ${[...CARRY_EFFECTS].join('/')}. ` +
          'The rule carries a finding on those three effects and refuses a threshold of importance; free text here is that threshold.'
      )
    }
  })
}

// Carry files written before the control lint existed (#2438 (i)), whose controls name no path.
// Repairing them would rewrite other groups' controls, so the control lint leaves out these files and
// only them (both its citation check and its no-path rule): the set is closed -- a new carry file is
// never added here -- and shrinks as a carry is re-measured or consumed.
// LEGACY_CONTROL_CAP pins that: the set may only shrink (assertLegacyControl), and a member whose
// controls now lint clean must leave it.
const LEGACY_CONTROL_CAP = 14
// The members are data, not source: tools/policy/legacy_control_files.json, which no check pins, so a
// repair that delists a member is one pull request. The cap stays here. Fail-closed: an unreadable or
// malformed file yields an empty set, so every listed carry is linted with the control rules.
const LEGACY_CONTROL_DATA = path.join(HERE, 'legacy_control_files.json')
function readLegacyControlFiles() {
  try {
    const d = JSON.parse(fs.readFileSync(LEGACY_CONTROL_DATA, 'utf8'))
    return new Set(Array.isArray(d.files) ? d.files.filter((x) => typeof x === 'string') : [])
  } catch {
    return new Set()
  }
}
const LEGACY_CONTROL_FILES = readLegacyControlFiles()

export function lintCarryFile(file, { roster, legacy = LEGACY_CONTROL_FILES, moved = null } = {}) {
  const pins = (text) => { if (!moved) return null; const r = []; moved.push({ text, repins: r }); return r }
  const findings = []
  const label = path.posix.basename(file)
  let data
  try {
    data = JSON.parse(fs.readFileSync(file, 'utf8'))
  } catch (e) {
    findings.push({ group: label, severity: 'error', kind: 'carry', message: `could not be read as JSON: ${e.message}` })
    return findings
  }
  checkCarryShape(file, data, findings, roster || rosterIssues())
  const carries = Array.isArray(data?.carries) ? data.carries : []
  carries.forEach((c, i) => {
    if (!c || typeof c !== 'object') return
    // The control is cited prose like the brief: an unresolvable path or symbol, a metric literal or a
    // derived count in it is refused the same way (the next stage re-establishes the finding from it).
    if (typeof c.control === 'string' && c.control.trim() && !legacy.has(label)) {
      lintBrief(`${label} carry ${i} control`, c.control, findings, pins(c.control))
      // A control no seat can re-run is a figure, not a control (writing-for-agents.md: no enumerator,
      // no figure). The requirement binds every carry file but the LEGACY_CONTROL_FILES recorded below.
      const names = [...c.control.matchAll(PATH_TOKEN_RE)].length + [...c.control.matchAll(PATHLINE_RE)].length
      if (!names) {
        findings.push({ group: `${label} carry ${i} control`, severity: 'error', kind: 'carry', message: 'names no path to the harness or command that re-establishes it; a bare figure or section name is not an enumerator' })
      }
    }
    if (typeof c.brief !== 'string' || !c.brief.trim()) return // absence already reported
    lintBrief(`${label} carry ${i}`, c.brief, findings, pins(c.brief))
  })
  return findings
}

export function carryFiles(dir) {
  if (!dir) return workflowFiles(CARRY_FILE_RE)
  let names
  try {
    names = fs.readdirSync(dir)
  } catch {
    return []
  }
  return names
    .filter((f) => CARRY_FILE_RE.test(f))
    .sort()
    .map((f) => path.join(dir, f))
}

// ---------------------------------------------------------------------------
// driver

// `shape` is off for the acceptance fixture only -- see checkShape's note.
// ---------------------------------------------------------------------------
// The playbook arm (R10-ROUND-PLAYBOOK). dev/audit/README.md tells a fresh
// orchestrator which instrument and contract binds each phase of a round; a
// renamed or deleted one leaves the phase pointing at nothing. Every backticked
// span whose first word is a path is resolved in the tree under test (the
// checkout, or BRIEF_LINT_TREE_REV), or at a SHA or tag the same file cites.
// Fenced and indented code is a command transcript, not a citation, and is
// skipped. A token with a slash must match a tracked path exactly or as a
// whole-segment suffix, so an instrument moved to another directory is red;
// a bare basename resolves anywhere, as a brief's does. A trailing slash names
// a directory: some tracked path starts with it.
export const PLAYBOOK_FILE = 'dev/audit/README.md'
const PLAYBOOK_PATH_RE = new RegExp(`^(?:[A-Za-z0-9_.][A-Za-z0-9_.-]*/)*(?:[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(?:${EXT_RE})|[A-Za-z0-9_.][A-Za-z0-9_.-]*/)$`)

const PLAYBOOK_CAP_FIGURE_RE = /\b\d+\s+(?:open\s+)?(?:PRs?|pull requests)?\s*in round \d+|\b(?:open-PR|PR|pull-request) cap\s*(?:is|of|at|:|=)\s*\d+|\b\d+-PR cap/gi

const PLAYBOOK_SECTION_START_RE = /^## Running a round: the playbook\b/m
const PLAYBOOK_NEXT_SECTION_RE = /^## (?!Round start\b)/m

// Stateless playbook rules (R12-OWNER-ROUND-PLAYBOOK): inside the playbook
// sections ("Running a round: the playbook" and "Round start"), no concrete
// round number, version, date or issue/PR number may appear. Sections below
// ("The harness contract" and historical notes) stay out of scope.
const PLAYBOOK_STATELESS_RULES = [
  {
    kind: 'playbook round',
    re: /\b(?:round[-_ ]?\d+|(?:audit|wave)-r\d+|r\d+)\b|\bR\d+-[A-Z0-9]+/gi,
    why: 'stateless playbook: use round N / N-1 or resolve dynamically via roster_lib, not a concrete round number',
  },
  {
    kind: 'playbook version',
    re: /\bv\.?\d+\.\d+(?:\.\d+)?\b/gi,
    why: 'stateless playbook: cite decision 0016 or N.0.0, not a concrete version',
  },
  {
    kind: 'playbook date',
    re: /\b\d{4}-\d{2}(?:-\d{2})?\b/g,
    why: 'stateless playbook: cite provenance by decision record, not a date',
  },
  {
    kind: 'playbook issue',
    re: /#\d+\b|\b(?:issue|issues|PR|PRs|pull request|pull requests)\s+#?\d+\b/gi,
    why: 'stateless playbook: refer to the present tracking issue dynamically, not an issue or PR number',
  },
]

export function playbookSection(text) {
  const start = text.search(PLAYBOOK_SECTION_START_RE)
  if (start === -1) return ''
  const afterStart = text.indexOf('\n', start)
  if (afterStart === -1) return text.slice(start)
  const rest = text.slice(afterStart + 1)
  const end = rest.search(PLAYBOOK_NEXT_SECTION_RE)
  return end === -1 ? text.slice(start) : text.slice(start, afterStart + 1 + end)
}

export function playbookCitations(text) {
  return playbookCitedAt(text).map((c) => c.token).filter((t, i, a) => a.indexOf(t) === i)
}

// Each citation with the prose line it stands on, so a tag SHA licenses only
// the paragraph that cites it (brief-citations.md: a tag carries what is cited
// "in the same brief"; a document's brief is the paragraph, not the file).
// A paragraph is a run of lines between blank lines; a table row is its own.
function playbookCitedAt(text) {
  const out = []
  let fenced = false
  let para = []
  const flush = () => {
    const joined = para.map((p) => p.line).join('\n')
    for (const p of para) {
      const own = p.line.trimStart().startsWith('|') ? p.line : joined
      for (const m of p.line.matchAll(/`([^`\n]+)`/g)) {
        const word = m[1].trim().split(/\s+/)[0].replace(/:\d+(?:-\d+)?$/, '')
        // `../x` is outside the repository by construction: a statement, not a citation.
        if (PLAYBOOK_PATH_RE.test(word) && !word.startsWith('../')) out.push({ token: word, scope: own })
      }
    }
    para = []
  }
  for (const line of text.split('\n')) {
    if (/^\s*```/.test(line)) { fenced = !fenced; continue }
    if (fenced || /^ {4}/.test(line)) continue
    if (!line.trim()) flush()
    else para.push({ line })
  }
  flush()
  return out
}

function playbookLookup(listing, token) {
  const list = listing.list || [...listing.set]
  if (token.endsWith('/')) return list.some((f) => f.startsWith(token) || f.includes(`/${token}`))
  if (!token.includes('/')) return !!lookupPath(listing, token)
  return listing.set.has(token) || list.some((f) => f.endsWith(`/${token}`))
}

// The checkout is tried raw and canonical: trackedFiles() files a moved path
// under its pre-move name (canonList), and a directory has no such entry.
let _rawTree = null
function rawTree() {
  if (_rawTree) return _rawTree
  const list = treeListing(process.env.BRIEF_LINT_TREE_REV).split('\n').filter(Boolean)
  _rawTree = { set: new Set(list), byBase: basenameMap(list), list }
  return _rawTree
}

export function lintPlaybook(label, text, findings) {
  const add = (severity, kind, message) => findings.push({ group: label, severity, kind, message })
  const seen = new Set()
  for (const { token, scope } of playbookCitedAt(text)) {
    const refs = tagRefsIn(scope)
    const key = `${token}\0${refs.join(',')}`
    if (seen.has(key)) continue
    seen.add(key)
    if (playbookLookup(rawTree(), token) || playbookLookup(trackedFiles(), canonList([token])[0])) continue
    const tagResult = checkAgainstTags(refs, (ref) => {
      const listing = refFiles(ref)
      return listing === null ? null : playbookLookup(listing, token)
    })
    if (tagResult.status === 'ok') continue
    // No shorthand warning here: a playbook names an instrument to run, so a
    // path that matches only part of a basename is a rename, not prose.
    if (tagResult.status === 'none') add('error', 'playbook path', `${token}: not in the tree, and no tag SHA is cited alongside it`)
    else reportUnresolvedPath(add, 'playbook path', token, token, tagResult, refs)
  }
  // The open-PR cap is the owner's and lives in tools/plan/replan.py; a figure
  // for it written here goes stale at the next raise.
  for (const m of text.matchAll(PLAYBOOK_CAP_FIGURE_RE)) add('error', 'playbook cap', `${m[0].trim()}: the open-PR cap is read from tools/plan/replan.py, not stated`)
  const section = playbookSection(text)
  if (section) {
    for (const { kind, re, why } of PLAYBOOK_STATELESS_RULES) {
      for (const m of section.matchAll(re)) add('error', kind, `${m[0].trim()}: ${why}`)
    }
  }
  return findings
}

const lintPlaybookFile = (file) => lintPlaybook('(playbook)', fs.readFileSync(file, 'utf8'), [])

// The arm's acceptance: the renamed fixture must be refused for exactly the
// instruments it renames, removes and moves to another directory, the directory
// it renames and the renamed path it cites at a line, and the null fixture -- the same prose
// with the real paths -- must produce no finding of any severity.
const REQUIRED_PLAYBOOK = ['tools/release/stamp_renamed.py', 'tools/audit/seat/no_such_beat.py', 'tools/pr/state_docs.py', 'tools/audit/seatz/', 'tools/audit/seat/beat_jobz.py', 'tools/audit/round2/JUDGE.md', 'open-PR cap is 16']
function assertPlaybookFixtures() {
  const problems = []
  const red = lintPlaybookFile(path.join(FIXTURES, 'playbook-renamed.md'))
  const errs = red.filter((f) => f.severity === 'error')
  for (const needle of REQUIRED_PLAYBOOK) {
    if (!errs.some((e) => e.message.startsWith(`${needle}:`))) problems.push(`playbook-renamed.md: no error for ${needle}`)
  }
  if (errs.length !== REQUIRED_PLAYBOOK.length) problems.push(`playbook-renamed.md: ${errs.length} error(s), not ${REQUIRED_PLAYBOOK.length}`)
  for (const f of lintPlaybookFile(path.join(FIXTURES, 'playbook-null.md'))) problems.push(`playbook-null.md: ${f.severity} ${f.message}`)
  const stateful = [
    '## Running a round: the playbook',
    'From round 11, v10.0.0 landed on 2026-11-15 with #201 and R11-PRE-X.',
    '## Round start',
    'Pickup rides audit-r10-roster.',
    '## The harness contract',
    'Ignored outside: round 2, v6.3.18, 2026-09-01, #290.',
  ].join('\n')
  const stateErrs = lintPlaybook('(stateless-red)', stateful, []).filter((f) => f.severity === 'error')
  for (const kind of ['playbook round', 'playbook version', 'playbook date', 'playbook issue']) {
    if (!stateErrs.some((e) => e.kind === kind)) problems.push(`stateless-red: no error for ${kind}`)
  }
  if (stateErrs.some((e) => /round 2|v6\.3\.18|2026-09-01|#290/.test(e.message))) {
    problems.push('stateless-red: matched outside the playbook sections')
  }
  for (const tok of ['round_12', 'r12']) {
    const tokErrs = lintPlaybook('(stateless-tok)', `## Running a round: the playbook\nSee ${tok}.\n`, [])
    if (!tokErrs.some((e) => e.severity === 'error' && e.kind === 'playbook round')) {
      problems.push(`stateless-tok: no playbook round error for ${tok}`)
    }
  }
  const stateless = [
    '## Running a round: the playbook',
    'Round N closes at major version `N.0.0` (decision 0016), leaving at most four branches on `origin`.',
    '## Round start',
    'Pickup reads `tools/audit/seat/roster_lib.py` for round N-1.',
    '## The harness contract',
    'Historical section: round 2, v6.3.18, 2026-09-01, #290.',
  ].join('\n')
  for (const f of lintPlaybook('(stateless-null)', stateless, [])) {
    problems.push(`stateless-null: ${f.severity} ${f.message}`)
  }
  if (problems.length) {
    console.log('\nPLAYBOOK VACUOUS:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log(`\nPLAYBOOK ok: the renamed fixture is refused for its ${REQUIRED_PLAYBOOK.length} moved instruments, statelessness refuses round/version/date/issue, and null fixtures lint clean`)
  return 0
}

function lintFile(file, { shape = true, moved = null } = {}) {
  const pins = (text) => { if (!moved) return null; const r = []; moved.push({ text, repins: r }); return r }
  const findings = []
  let data
  try {
    data = readRoster(file)
  } catch (e) {
    findings.push({ group: '(file)', severity: 'error', kind: 'shape', message: `could not be read as JSON: ${e.message}` })
    return findings
  }
  if (!data || typeof data !== 'object' || !Array.isArray(data.groups)) {
    findings.push({ group: '(file)', severity: 'error', kind: 'shape', message: '`groups` is missing or is not an array' })
    return findings
  }
  if (shape) checkShape(data.groups, findings)
  if (shape) checkFiles(data.groups, findings)
  lintAfterEdges(data.groups, findings)
  for (const g of data.groups) {
    if (!g || typeof g !== 'object') continue
    if (g.resume?.stage === STAGE_SKIP) continue // merged work; brief will not be read again
    if (typeof g.brief !== 'string' || !g.brief.trim()) continue // absence already reported
    lintBrief(typeof g.group === 'string' ? g.group : '(unnamed)', g.brief, findings, pins(g.brief))
  }
  return findings
}

// Every lint of a roster goes through here. An unexpected throw becomes that
// roster's own error instead of aborting the run, which before #582 took every
// later roster's findings and the acceptances below down with it.
//
// `lint` is injected by assertDriverGuard and by nothing else. checkShape and
// lintFile's own field guards closed every throw a roster can now stage, so
// what is left for this to catch comes from underneath -- `git ls-files`
// refusing, tests/structure_budgets.json unparseable -- and no committed
// fixture can produce that. Measured at aea7f86: with nothing driving it,
// deleting this try/catch left the whole no-arg run byte-identical at rc=0.
function lintFileGuarded(file, opts, lint = lintFile) {
  try {
    return lint(file, opts)
  } catch (e) {
    return [{ group: '(file)', severity: 'error', kind: 'shape', message: `lint aborted: ${e.message}` }]
  }
}

// --repin: rewrite each `path:line` whose anchor moved to its one other place
// (checkPathLine's `movedTo`). The file is JSON and is never re-serialised: a
// cited string is replaced as the JSON text of itself, which must sit in the
// file exactly once, so a pin is rewritten only inside the brief that cites it
// and every other byte stays. A string whose JSON text is not found once (an
// escape JSON.stringify would not write, or two briefs with the same text) is
// refused by name and left as it was.
export function repinText(raw, moved) {
  const refused = []
  let out = raw
  let n = 0
  for (const { text, repins } of moved) {
    if (!repins.length) continue
    let next = text
    for (const r of [...repins].sort((a, b) => b.index - a.index)) next = next.slice(0, r.index) + r.text + next.slice(r.index + r.length)
    const was = JSON.stringify(text)
    if (out.split(was).length !== 2) { refused.push(text.slice(0, 60)); continue }
    out = out.replace(was, () => JSON.stringify(next))
    n += repins.length
  }
  return { text: out, repinned: n, refused }
}

function repinFile(file, lint, opts = {}) {
  const moved = []
  lint(file, { ...opts, moved })
  const raw = fs.readFileSync(file, 'utf8')
  const r = repinText(raw, moved)
  if (r.text !== raw) fs.writeFileSync(file, r.text)
  return r
}

function printReport(file, findings) {
  const errors = findings.filter((f) => f.severity === 'error')
  const warnings = findings.filter((f) => f.severity === 'warning')
  console.log(`\n== ${file} ==`)
  for (const f of findings) {
    console.log(`  ${f.severity.toUpperCase().padEnd(7)} [${f.group}] ${f.kind}: ${f.message}`)
  }
  console.log(`  -- ${errors.length} error(s), ${warnings.length} warning(s)`)
  return errors.length
}

// ---------------------------------------------------------------------------
// acceptances
//
// A frozen input, plus the errors it must still produce. A rule with no such
// list is deletable in silence, because this job's only signal is what the
// rules report and a deleted rule reports nothing.

// #411 acceptance at 931dffe: the four half-II groups named in the issue.
// min_ink_gap is not pinned: a later doc (#417 `.cursor/rules`) names it,
// so the symbol check goes quiet on a merge even though lintBrief is live.
// The nine below still go missing if lintBrief is deleted.
const REQUIRED_931DFFE = [
  // Holds only while coordinator_loc is a key in tests/structure_budgets.json;
  // #1738 R3-2 retires it, and the pin drops out with the key.
  { group: 'W1-G8', kind: 'metric', needle: 'coordinator_loc', whileBudgetKey: 'coordinator_loc' },
  { group: 'W1-G8', kind: 'metric', needle: 'methods 255' },
  { group: 'W1-G8', kind: 'metric', needle: 'attrs 176' },
  { group: 'W1-G13', kind: 'path', needle: 'card_geometry.mjs' },
  // The quoted phrase sits at one place in tests/entities.py, so the pin has
  // moved and is a warning naming its new line; assertRepin holds the error arms.
  { group: 'W1-G14', kind: 'path:line', severity: 'warning', needle: "'does not run ahead' moved from tests/entities.py:6042-6062 to line " },
  { group: 'W1-G14', kind: 'version', needle: '6.3.9' },
  { group: 'W1-G9', kind: 'path', needle: 'model_sanity.py' },
  { group: 'W1-G9', kind: 'path:line (anchored)', needle: 'wood_share:1152' },
  { group: 'W1-G9', kind: 'symbol', needle: 'wood_share_vec_parity' },
  // The snapshot states the ratchet's metric count as it stood at 931dffe.
  // Pinned on the stated figure rather than the derived one: the message's
  // second half moves whenever a budget is added, the first half does not.
  { group: 'W1-G2', kind: 'counts', needle: 'states 22 for metrics' },
]

// checkShape acceptance: fixtures/shape-defects.json holds one group per rule,
// so a deleted rule surfaces as its own missing pin rather than as a count that
// moved. `no-resume` carries a rotted citation as well as its missing field,
// which pins the property the first draft of checkShape broke -- it reports
// beside lintBrief and never gates it. `edge-probe` pins lintAfterEdges still
// running alongside. The fixture is linted with shape ON; wave-1b-931dffe.json
// is the one linted with it off, for the reason checkShape's note gives.
const REQUIRED_SHAPE_DEFECTS = [
  { group: '(index 0)', kind: 'shape', needle: 'group entry is not an object' },
  { group: '(index 1)', kind: 'shape', needle: '`group` is missing or is not a non-empty string' },
  { group: 'no-brief', kind: 'shape', needle: '`brief` is missing or is not a non-empty string' },
  { group: 'no-resume', kind: 'shape', needle: '`resume` is missing or is not an object' },
  { group: 'no-resume', kind: 'path', needle: 'no_such_probe_file.py' },
  { group: 'no-stage', kind: 'shape', needle: '`resume.stage` is missing or is not a non-empty string' },
  { group: 'after-not-array', kind: 'shape', needle: '`after` is present but is not an array' },
  { group: 'gates-not-bool', kind: 'shape', needle: '`gates_finders` is present but is not true or false' },
  { group: 'twin', kind: 'shape', needle: 'duplicate group id' },
  { group: 'edge-probe', kind: 'after', needle: "'no-such-group' names no group in this file" },
]

function assertAcceptanceFixture(name, label, opts, required) {
  const fixture = path.join(FIXTURES, name)
  const findings = lintFileGuarded(fixture, opts)
  const errors = findings.filter((f) => f.severity === 'error')
  printReport(path.relative(ROOT, fixture), findings)
  const held = required.filter((r) => !r.whileBudgetKey || r.whileBudgetKey in budgets())
  // A pin is an error unless it names another severity; a pin that names one
  // must be met at that severity, so a warning promoted or demoted goes missing.
  const missing = held.filter(
    (r) => !findings.some((e) => e.severity === (r.severity ?? 'error') && e.group === r.group && e.kind === r.kind && e.message.includes(r.needle))
  )
  if (missing.length) {
    console.log(`\nFIXTURE VACUOUS: ${label} acceptance pins missing:`)
    for (const m of missing) console.log(`  [${m.group}] ${m.kind}: ${m.needle}`)
    return 1
  }
  console.log(`\nFIXTURE ok: ${errors.length} error(s) pin the ${label} acceptance (${held.length} required)`)
  return 0
}

// #2733's second invariant, a WARNING by design (so neither roster_edit's
// --push lint gate nor a fly-in registration is blocked): a live group lists
// at least one issue in `issues` or `fixes`. Driven in memory, both ways: the
// issueless live group warns; one that gains an issue, a done group and a
// group of another schema (no `issues`/`fixes` keys) do not.
function assertIssuelessWarning() {
  const g = (group, stage, extra) => ({ group, brief: 'probe', resume: { stage }, ...extra })
  const findings = []
  checkShape([
    g('bare', 'not-started', { issues: [], fixes: [] }),
    g('issued', 'not-started', { issues: [], fixes: [7] }),
    g('closed', STAGE_SKIP, { issues: [], fixes: [] }),
    g('other-schema', 'pending', {}),
  ], findings)
  const warned = findings.filter((f) => f.severity === 'warning' && f.kind === 'issues').map((f) => f.group)
  const errors = findings.filter((f) => f.severity === 'error')
  if (warned.join() === 'bare' && errors.length === 0) {
    console.log('\nISSUELESS ok: a live group with no issue warns; one with an issue, a done group and another schema do not')
    return 0
  }
  console.log(`\nISSUELESS VACUOUS: warned [${warned}] errors ${errors.length}; want [bare] and 0`)
  return 1
}

// SYMBOL_GREP_EXCLUDE, bounded by the tree in both directions. The ceiling
// refuses an entry that names nothing, which is the dead weight the archive
// created and nothing caught. The floor refuses the deletion of an entry the
// check needs to mean anything, which is the failure the ceiling cannot see:
// an empty list passes every "names nothing" test there is.
// counts.mjs's `locate`, which every pinned Node grader reads data through
// (R9-RO-2): a FILE is read at its old path while it is there, so a copy at
// its new path cannot shadow it (#1886 review, round 1, which grew COMMON.md
// past its cap beside a pristine copy and saw policy_lint pass); a moved file
// is read at its new path; a directory resolves new-first, since it moves whole.
function assertLocateOldFirst() {
  const old = 'tools/audit/briefs/COMMON.md'
  const neu = locate(old, (p) => (p === old ? undefined : { isFile: () => true }))
  const st = (have) => (p) => (p in have ? { isFile: () => have[p] } : undefined)
  const both = locate(old, st({ [old]: true, [neu]: true }))
  const dirNew = locate('docs/delivery', (p) => (p === 'docs/delivery' ? undefined : { isFile: () => false }))
  const dirBoth = locate('docs/delivery', () => ({ isFile: () => false }))
  if (neu !== old && both === old && dirBoth === dirNew && dirNew !== 'docs/delivery') {
    console.log(`\nLOCATE ok: ${old} is read there beside a copy at ${neu}; a moved file and a directory resolve to the new path`)
    return 0
  }
  console.log(`\nLOCATE VACUOUS: new=${neu} both=${both} dir=${dirBoth}/${dirNew}; a copy at a new path would shadow the file in use`)
  return 1
}

function assertGrepExcludeBounded() {
  const tracked = canonList(git(['ls-files']).split('\n').filter(Boolean))
  const dead = SYMBOL_GREP_EXCLUDE.filter((e) => {
    const prefix = e.replace(/^:!/, '')
    return !tracked.some((f) => f === prefix || f.startsWith(prefix.endsWith('/') ? prefix : prefix + '/'))
  })
  if (dead.length) {
    console.log(`\nEXCLUDE VACUOUS: ${JSON.stringify(dead)} in SYMBOL_GREP_EXCLUDE match no tracked file. An exclusion that names nothing is a destination waiting to be used: a file written there later is invisible to symbolInTree with no diff to this file.`)
    return 1
  }
  const missing = SYMBOL_GREP_EXCLUDE_FLOOR.filter((e) => !SYMBOL_GREP_EXCLUDE.includes(e))
  if (missing.length) {
    console.log(`\nEXCLUDE VACUOUS: SYMBOL_GREP_EXCLUDE has lost ${JSON.stringify(missing)}. Without it a symbol resolves against the rosters that cite it, so the citation proves itself.`)
    return 1
  }
  console.log(`\nEXCLUDE ok: ${SYMBOL_GREP_EXCLUDE.length} symbol-search exclusion(s), each naming a prefix the tree has, none of the load-bearing ones dropped`)
  return 0
}

// #581 acceptance: fixtures/count-drift.json, one group per case, positive and
// negative in the same fixture. A count check is not in danger of failing to
// shout -- the 931dffe pin above covers that -- it is in danger of shouting in
// a genre where the same words mean something else, and only a fixture that
// requires SILENCE from three briefs can hold that. So this asserts the exact
// set: one error, from one group, and nothing else of any kind, which also
// keeps the three control briefs from quietly citing something.
const COUNT_DRIFT_EXPECTED = new Map([['stale-count', 'states 999 for metrics in tests/structure_budgets.json']])

function assertCountDrift() {
  const fixture = path.join(FIXTURES, 'count-drift.json')
  const findings = lintFileGuarded(fixture, {})
  printReport(path.relative(ROOT, fixture), findings)
  const errors = findings.filter((f) => f.severity === 'error')
  const problems = []
  for (const [group, needle] of COUNT_DRIFT_EXPECTED) {
    if (!errors.some((e) => e.kind === 'counts' && e.group === group && e.message.includes(needle))) {
      problems.push(`[${group}] no counts error containing "${needle}"; the derived-count class reports nothing here`)
    }
  }
  for (const e of errors) {
    if (e.kind === 'counts' && COUNT_DRIFT_EXPECTED.has(e.group)) continue
    problems.push(`[${e.group}] ${e.kind}: this fixture exists to be silent here -- ${e.message}`)
  }
  if (problems.length) {
    console.log('\nFIXTURE VACUOUS: count-drift acceptance:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log(
    `\nCOUNTS ok: ${COUNT_DRIFT_EXPECTED.size} error(s) and ${findings.length - errors.length} warning(s) on count-drift.json; ` +
      `${BRIEF_COUNT_KEYS.size} of ${COUNT_RULES.length} shared rule(s) run over a brief`
  )
  return 0
}

// Carry acceptance: fixtures/carry-99000*.json, the positive and the negative
// in one set. `carry-990001.json` is a CORRECT carry and must produce NOTHING
// -- errors and warnings both -- because a check that only ever shouts is a
// check nobody can tell apart from a check that always shouts.
// `carry-990002.json` is malformed in one way per rule, `carry-990003.json`
// carries nothing at all, and `carry-990004.json` is filed at an issue a
// roster group already covers. The roster is injected so the last of those
// pins the rule rather than the current contents of wave-5-groups.json.
const CARRY_FIXTURE_ROSTER = new Map([[990004, 'wave-probe-groups.json PROBE-G1']])
const REQUIRED_CARRY = [
  { file: 'carry-990002.json', kind: 'carry', needle: '`issue` is 990009 but the filename says 990002' },
  { file: 'carry-990002.json', kind: 'carry', needle: '`stage` is missing' },
  { file: 'carry-990002.json', kind: 'carry', needle: 'carry 0: `from` is missing' },
  { file: 'carry-990002.json', kind: 'carry', needle: 'carry 0: `control` is missing' },
  { file: 'carry-990002.json', kind: 'carry', needle: 'carry 0: `remeasure` is missing' },
  { file: 'carry-990002.json', kind: 'carry', needle: 'carry 1: `brief` is missing' },
  { file: 'carry-990002.json', kind: 'carry', needle: '`effect` is "worth knowing"' },
  // The citation lint runs on a carry whose shape is already broken: one
  // defect never hides another, the property checkShape's note protects.
  { file: 'carry-990002.json', kind: 'path', needle: 'no_such_carry_probe.py' },
  { file: 'carry-990003.json', kind: 'carry', needle: '`carries` is empty' },
  { file: 'carry-990004.json', kind: 'carry', needle: 'already has a live roster group (wave-probe-groups.json PROBE-G1)' },
]

// A carry's control is cited like its brief and must name a path a seat can re-run (#2438 (i)).
function carryControlFindings(control, name = 'carry-999999.json') {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'carry-control-'))
  try {
    const file = path.join(dir, name)
    const fx = JSON.parse(fs.readFileSync(path.join(FIXTURES, 'carry-990001.json'), 'utf8'))
    fx.issue = Number(name.match(/\d+/)[0])
    fx.carries[0].control = control
    fs.writeFileSync(file, JSON.stringify(fx))
    return lintCarryFile(file, { roster: new Map() }).filter((f) => f.severity === 'error')
  } finally {
    fs.rmSync(dir, { recursive: true, force: true })
  }
}

function assertCarryControl() {
  const problems = []
  for (const bad of ['the FUTURE-STATE section 2 figures', 'states 22 for metrics (a bare statistic)']) {
    if (!carryControlFindings(bad).some((f) => f.message.includes('names no path'))) problems.push(`control ${JSON.stringify(bad)} is accepted`)
  }
  if (!carryControlFindings('run dev/audit/harnesses/no_such_probe_x.py').some((f) => f.kind === 'path')) {
    problems.push('a control citing a path not in the tree is accepted; it is not linted as a brief is')
  }
  const good = carryControlFindings('dev/audit/harnesses/agreement_two_pr.mjs prints the count')
  if (good.length) problems.push(`a control naming an existing harness is refused (null control): ${good[0].message}`)
  // The legacy example is read from the set, not named: the set only shrinks, and a
  // named member that leaves it would turn this narrowing check into a refusal.
  const member = [...LEGACY_CONTROL_FILES].sort()[0]
  if (!member) problems.push('the legacy set is empty, so the narrowing is unexercised')
  const legacy = member ? carryControlFindings('the FUTURE-STATE section 2 figures', member) : []
  if (legacy.length) problems.push(`a legacy carry file (${member}) is refused (the narrowing): ${legacy[0].message}`)
  if (problems.length) {
    console.log('\nCONTROL VACUOUS: carry control:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log('\nCONTROL ok: a carry control with no path, or an unresolvable one, is refused; one naming an existing harness is not; the legacy files are left out')
  return 0
}

function assertCarryFixtures() {
  const dir = FIXTURES
  let problems = []
  for (const name of ['carry-990001.json', 'carry-990002.json', 'carry-990003.json', 'carry-990004.json']) {
    const file = path.join(dir, name)
    const findings = lintFileGuarded(file, { roster: CARRY_FIXTURE_ROSTER }, lintCarryFile)
    printReport(path.relative(ROOT, file), findings)
    if (name === 'carry-990001.json') {
      for (const f of findings) problems.push(`[${name}] ${f.severity} ${f.kind}: a correct carry must lint clean -- ${f.message}`)
      continue
    }
    const errors = findings.filter((f) => f.severity === 'error')
    for (const r of REQUIRED_CARRY.filter((r) => r.file === name)) {
      if (!errors.some((e) => e.kind === r.kind && e.message.includes(r.needle))) {
        problems.push(`[${name}] ${r.kind}: no error containing "${r.needle}"`)
      }
    }
  }
  if (problems.length) {
    console.log('\nFIXTURE VACUOUS: carry acceptance:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log(
    `\nCARRY ok: ${REQUIRED_CARRY.length} error(s) pin the carry acceptance across three malformed fixtures, ` +
      'and the correct one produces no finding of any severity'
  )
  return 0
}

// A1 (#2896) and the carry-control narrowing, pinned:
//  - the no-argument roster default reads dev/programme/rosters, so a carry file at an issue a live group
//    covers is refused by lintCarryFile with no roster handed in (a carry at 999999 is not: null control);
//  - LEGACY_CONTROL_FILES only shrinks: its size is at most LEGACY_CONTROL_CAP, and every member still has a
//    control error when linted without the exemption (a repaired file must be removed from the set).
export function staleLegacyMembers(labels, files) {
  const problems = []
  for (const label of labels) {
    const f = files.get(label)
    if (!f) { problems.push(`${label} is in LEGACY_CONTROL_FILES and in no carry directory: remove it`); continue }
    const errs = lintCarryFile(f, { roster: new Map(), legacy: new Set() }).filter((x) => x.severity === 'error' && / control/.test(x.group))
    if (!errs.length) problems.push(`${label}: its controls lint clean without the exemption: remove it from LEGACY_CONTROL_FILES`)
    // Drift-exposed: a member held only by stale path:line citations lints clean the day an unrelated
    // line holding the anchor drifts into the window, and the line above then turns an unrelated
    // diff's `tests / briefs` red (carry-1412.json, anchor `p_max`). Such a member is repaired now.
    else if (errs.every((x) => x.kind === 'path:line')) {
      problems.push(`${label}: its only control errors are stale path:line citations, which an unrelated edit can clear: re-cite them without a line number, then remove it from LEGACY_CONTROL_FILES`)
    }
  }
  return problems
}

function assertLegacyControl() {
  const problems = []
  const live = [...rosterIssues(ROSTERS_DIR).keys()][0]
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'carrycollide-'))
  try {
    const model = JSON.parse(fs.readFileSync(path.join(FIXTURES, 'carry-990001.json'), 'utf8'))
    const at = (n) => {
      const f = path.join(tmp, `carry-${n}.json`)
      fs.writeFileSync(f, JSON.stringify({ ...model, issue: n }))
      return lintCarryFile(f).filter((x) => x.severity === 'error' && x.message.includes('live roster group'))
    }
    if (!Number.isInteger(live)) problems.push('the roster directory indexes no issue: the default reads nothing')
    else if (!at(live).length) problems.push(`a carry file at #${live}, covered by a live group, is accepted with the default roster`)
    if (at(999999).length) problems.push('a carry file at an uncovered issue (999999) is refused as a collision (null control)')
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
  if (LEGACY_CONTROL_FILES.size > LEGACY_CONTROL_CAP) problems.push(`LEGACY_CONTROL_FILES holds ${LEGACY_CONTROL_FILES.size} files, over its cap ${LEGACY_CONTROL_CAP}: the set only shrinks`)
  const files = new Map(carryFiles().map((f) => [path.posix.basename(f), f]))
  problems.push(...staleLegacyMembers([...LEGACY_CONTROL_FILES], files))
  if (problems.length) {
    console.log('\nLEGACY-CONTROL VACUOUS:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log('\nLEGACY-CONTROL ok: the default roster refuses a live-group collision and accepts an uncovered carry; the legacy set is within its cap and each member still needs the exemption')
  return 0
}

// A listed-but-clean file is still refused (the data file's own guard): a carry whose controls lint
// clean without the exemption is reported by staleLegacyMembers, a carry that still needs it is not
// (null control), and a check that reports nothing -- the mutant -- is told apart by this arm.
function assertLegacyListedClean() {
  const problems = []
  const clean = path.join(FIXTURES, 'carry-990001.json')
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'legacyclean-'))
  const bad = path.join(tmp, 'carry-990001.json')
  const model = JSON.parse(fs.readFileSync(clean, 'utf8'))
  fs.writeFileSync(bad, JSON.stringify({ ...model, carries: model.carries.map((c) => ({ ...c, control: 'a plain sentence that names no path at all' })) }))
  // Held only by a stale path:line citation: the drift-exposed shape (carry-1412.json, carry-1644.json).
  const driftDir = fs.mkdtempSync(path.join(os.tmpdir(), 'legacydrift-'))
  const drift = path.join(driftDir, 'carry-990001.json')
  fs.writeFileSync(drift, JSON.stringify({ ...model, carries: model.carries.map((c) => ({ ...c, control: 'Re-measured by tests/doc_claims.py:1 "no such anchor phrase here", which prints the count.' })) }))
  const staleOf = (check, f) => check([path.posix.basename(f)], new Map([[path.posix.basename(f), f]]))
  const mutant = () => []
  const hit = (check) => staleOf(check, clean).length
  if (!hit(staleLegacyMembers)) problems.push('a listed carry whose controls lint clean is not refused')
  try {
    if (staleOf(staleLegacyMembers, bad).length) problems.push('a listed carry that still needs the exemption is refused (null control)')
    const kinds = lintCarryFile(drift, { roster: new Map(), legacy: new Set() }).filter((x) => x.severity === 'error').map((x) => x.kind)
    if (!kinds.length || kinds.some((k) => k !== 'path:line')) problems.push(`the drift fixture's errors are not all path:line (${kinds.join(', ') || 'none'}): the arm's precondition`)
    else if (!staleOf(staleLegacyMembers, drift).some((m) => m.includes('stale path:line'))) problems.push('a listed carry held only by a stale path:line citation is not refused')
  } finally {
    fs.rmSync(driftDir, { recursive: true, force: true })
    fs.rmSync(tmp, { recursive: true, force: true })
  }
  if (hit(mutant)) problems.push('the vacuous check is not told apart from the real one')
  if (problems.length) {
    console.log('\nLEGACY-LISTED-CLEAN VACUOUS:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log('\nLEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, so is one held only by a stale path:line citation, one that needs the exemption otherwise is not, and the vacuous check is told apart')
  return 0
}

// Node's default execFileSync maxBuffer (1 MiB) killed treeListing with ENOBUFS
// once the repository's own listing crossed it. The index of the probe repo is
// filled by plumbing with paths whose listing exceeds that default, in both the
// checkout (ls-files) and the rev (ls-tree) form; the precondition is asserted,
// so a probe that shrank under the default would refuse rather than pass.
const NODE_DEFAULT_MAX_BUFFER = 1024 * 1024
function treeListingOverDefaultBuffer(g, dir) {
  const problems = []
  const blob = execFileSync('git', ['hash-object', '-w', '--stdin'], { cwd: dir, input: 'x', encoding: 'utf8' }).trim()
  const names = []
  for (let bytes = 0; bytes <= NODE_DEFAULT_MAX_BUFFER + 4096;) {
    names.push(`big/${String(names.length).padStart(6, '0')}-${'p'.repeat(200)}.txt`)
    bytes += names.at(-1).length + 1
  }
  execFileSync('git', ['update-index', '--add', '--index-info'], { cwd: dir, input: names.map((n) => `100644 ${blob}\t${n}\n`).join('') })
  const tree = g('write-tree').trim()
  const rev = g('commit-tree', tree, '-m', 'big').trim()
  for (const [form, arg] of [['rev', rev], ['checkout', undefined]]) {
    let out
    try { out = treeListing(arg, dir) } catch (e) { problems.push(`the ${form} listing over the default maxBuffer threw (${e.code || e.message})`); continue }
    if (out.length <= NODE_DEFAULT_MAX_BUFFER) problems.push(`the ${form} probe listing is ${out.length} bytes, not over the ${NODE_DEFAULT_MAX_BUFFER}-byte default: vacuous`)
    const big = out.split('\n').filter((n) => n.startsWith('big/')).length
    if (big !== names.length) problems.push(`the ${form} listing carried ${big} of ${names.length} probe paths`)
  }
  return problems
}

// treeListing acceptance: a throwaway repo whose second commit adds b.txt and
// deletes a.txt. The head listing must show the add and not the delete, the
// first commit's the reverse (null control), the checkout form follows the
// working tree, and an unresolvable rev must throw.
function assertTreeRev() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'treerev-'))
  const problems = []
  try {
    const g = (...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', ...a], { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })
    g('init', dir); g('config', 'maintenance.auto', 'false'); g('config', 'gc.auto', '0') // the local layer of tests/throwaway_git.py, which has no node twin
    fs.writeFileSync(path.join(dir, 'a.txt'), 'a')
    g('add', '.'); g('commit', '-qm', 'one')
    const first = g('rev-parse', 'HEAD').trim()
    fs.writeFileSync(path.join(dir, 'b.txt'), 'b')
    g('rm', '-q', 'a.txt'); g('add', '.'); g('commit', '-qm', 'two')
    const head = g('rev-parse', 'HEAD').trim()
    g('checkout', '-q', first)
    const at_head = treeListing(head, dir).split('\n')
    const at_first = treeListing(first, dir).split('\n')
    const checkout = treeListing(undefined, dir).split('\n')
    if (!at_head.includes('b.txt') || at_head.includes('a.txt')) problems.push('the head listing is not the head tree (b.txt present, a.txt absent)')
    if (!at_first.includes('a.txt') || at_first.includes('b.txt')) problems.push('the null control listing is not the first commit tree')
    if (!checkout.includes('a.txt') || checkout.includes('b.txt')) problems.push('the checkout listing does not follow the checkout (a rev would be ignored)')
    // The wiring: trackedFiles reads the variable, not only treeListing the argument.
    const prior = process.env.BRIEF_LINT_TREE_REV
    process.env.BRIEF_LINT_TREE_REV = head
    let viaEnv, envNull
    try {
      viaEnv = trackedFiles(dir).list
      delete process.env.BRIEF_LINT_TREE_REV
      envNull = trackedFiles(dir).list
    } finally {
      if (prior === undefined) delete process.env.BRIEF_LINT_TREE_REV; else process.env.BRIEF_LINT_TREE_REV = prior
    }
    if (!viaEnv.includes('b.txt') || viaEnv.includes('a.txt')) problems.push('trackedFiles ignores BRIEF_LINT_TREE_REV (the head tree was not listed)')
    if (!envNull.includes('a.txt') || envNull.includes('b.txt')) problems.push('trackedFiles with the variable unset does not follow the checkout (null control)')
    let threw = false
    try { treeListing('no-such-rev-probe', dir) } catch { threw = true }
    if (!threw) problems.push('an unresolvable rev did not throw; it fell back silently')
    problems.push(...treeListingOverDefaultBuffer(g, dir))
  } catch (e) {
    problems.push(`probe repo failed: ${e.message}`)
  } finally {
    fs.rmSync(dir, { recursive: true, force: true })
  }
  if (problems.length) {
    console.log('\nTREEREV VACUOUS:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log('\nTREEREV ok: treeListing lists the named revision (adds and deletes), differs from the checkout, and throws on an unresolvable one')
  return 0
}

// #5378: a `files` or `hot_files` entry nothing in the tree answers to is an
// error, unless a `new_files` list says it is still to be written. Driven
// through lintFile over a scratch roster, both ways.
function assertRosterFiles() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'brief-files-'))
  const g = (group, stage, extra) => ({ group, brief: 'probe', resume: { stage }, ...extra })
  const mjs = 'tools/policy/brief_lint.mjs'
  const groups = [
    g('DEAD', 'not-started', { files: ['tools/policy/no_such_probe.mjs'], hot_files: ['no_such_hot.mjs'] }),
    g('HELD', 'not-started', { files: [mjs, 'tools/policy/', 'tools/policy/fixtures'], hot_files: ['brief_lint.mjs', 'policy/brief_lint.mjs'] }),
    g('NEW', 'queued', { files: ['tools/policy/planned_probe.mjs'], new_files: ['tools/policy/planned_probe.mjs'] }),
    g('LATER', 'queued', { files: ['tools/policy/planned_probe.mjs'], hot_files: ['planned_probe.mjs'] }),
    g('BARE', 'queued', { files: ['brief_lint.mjs'] }),
    g('BAD-NEW', 'queued', { new_files: 'tools/policy/other_probe.mjs' }),
    ...['done', 'absorbed', 'deferred', 'carries-open'].map((stage) => g(`PAST-${stage}`, stage, { files: ['tools/policy/gone_probe.mjs'] })),
  ]
  let got
  try {
    const f = path.join(dir, 'wave-files-groups.json')
    fs.writeFileSync(f, JSON.stringify({ groups }))
    got = lintFile(f).filter((x) => x.kind === 'files' || x.message.includes('new_files'))
      .map((x) => `${x.severity} ${x.group} ${x.message.split("'")[1] ?? 'new_files'}`).sort()
  } finally {
    fs.rmSync(dir, { recursive: true, force: true })
  }
  const want = [
    'error BAD-NEW new_files',
    'error BARE brief_lint.mjs',
    'error DEAD no_such_hot.mjs',
    'error DEAD tools/policy/no_such_probe.mjs',
  ]
  if (JSON.stringify(got) !== JSON.stringify(want)) {
    console.log(`\nFILES VACUOUS: roster file entries gave ${JSON.stringify(got)}, wanted ${JSON.stringify(want)}`)
    return 1
  }
  console.log('\nFILES ok: an entry that names no file is an error; a held path, a directory, a hot basename, a file marked new and a landed group are not')
  return 0
}

const GUARD_PROBE = 'driver-guard acceptance probe'

// Roster-reader acceptance: fixtures/roster-probe/wave-probe-groups.json.
// The carry fixtures inject their roster as a Map, so rosterIssues() -- the
// function that decides whether a stage already HAS a destination -- was
// reached by no acceptance at all. Three shapes in one probe: the int every
// roster uses, the numeric string a typo produces, and a non-numeric entry
// that must index NOTHING. The last is the over-fire control; without it a
// widening that indexed everything would pass this probe and refuse every
// carry.
function assertRosterIssues() {
  const dir = path.join(FIXTURES, 'roster-probe')
  let idx
  try {
    idx = rosterIssues(dir)
  } catch (e) {
    console.log(`\nROSTER VACUOUS: rosterIssues threw on the probe (${e.message})`)
    return 1
  }
  const problems = []
  if (idx.get(990010) !== 'wave-probe-groups.json PROBE-INT') {
    problems.push('an int `issues` entry (990010) is not indexed; the collision rule sees no roster at all')
  }
  for (const n of [990011, 990012]) {
    if (idx.get(n) !== 'wave-probe-groups.json PROBE-STR') {
      problems.push(`a numeric-string \`issues\` entry ("${n}") is not indexed; a typo hands that stage a second destination in silence`)
    }
  }
  // PROBE-DONE is at STAGE_SKIP and claims three issues: 990013 only it covers,
  // which must index NOTHING (a carry there is accepted), and 990010 and 990014,
  // which a live group covers before and after it, which must still name that
  // live group. The two orders catch a skip that deletes or overwrites.
  if (idx.has(990013)) {
    problems.push('990013, covered only by a done group, is indexed; a carry for it is refused and its one destination is a brief nobody reads')
  }
  if (idx.get(990014) !== 'wave-probe-groups.json PROBE-LATE') {
    problems.push('990014, covered by a done group and a later live one, does not name the live group; a done group hid a live destination')
  }
  // TWO numeric strings, and the size checked against them: a reader that maps
  // every string to one constant satisfies a single get() and a size of two.
  // That mutation escaped the first form of this control.
  if (idx.size !== 4) {
    problems.push(`the index holds ${idx.size} issue(s), not 4: a non-numeric entry ("NA") or a done-only issue was indexed, or two distinct numeric strings collapsed onto one key`)
  }
  if (problems.length) {
    console.log('\nROSTER VACUOUS: roster reader:')
    for (const m of problems) console.log(`  ${m}`)
    return 1
  }
  console.log('\nROSTER ok: rosterIssues indexes one int and two numeric-string issues by value, nothing for a non-numeric one, nothing a done group alone covers, and the live group where a done one also covers')
  return 0
}

// Driver-guard acceptance. No committed roster can throw any more, so the only
// honest pin is to hand the guard a lint that does: what is being asserted is
// that one roster's failure comes back as that roster's error, leaving the
// loop and the fixtures above to finish.
// The re-pin acceptance, over a frozen fixture file (playbook-null.md) so the
// lines do not move under it. A roster is written to a scratch directory and
// linted, re-pinned and linted again: the moved pin warns with its new line,
// is rewritten to it and is then clean; a pin in place leaves the file's bytes
// alone (the null); an anchor at several places and one that is gone stay
// errors and are not rewritten, and a quoted phrase that is gone is not
// replaced by a symbol of its clause.
function assertRepin() {
  const target = 'tools/policy/fixtures/playbook-null.md'
  const lines = fileLines(target)
  const lineOf = (needle) => lines.findIndex((l) => l.includes(needle)) + 1
  const want = lineOf('Not a citation')
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'brief-repin-'))
  const roster = (brief) => {
    const f = path.join(dir, 'wave-repin-groups.json')
    fs.writeFileSync(f, JSON.stringify({ groups: [{ group: 'P', brief, resume: { stage: 'fix' } }, { group: 'Q', brief: 'untouched: 1 + 1', resume: { stage: 'fix' } }] }, null, 1) + '\n')
    return f
  }
  const pathline = (f) => lintFile(f, { shape: false }).filter((x) => x.kind === 'path:line')
  const problems = []
  const expect = (name, ok) => { if (!ok) problems.push(name) }
  try {
    let f = roster(`See ${target}:2 "Not a citation" for the null row.`)
    let found = pathline(f)
    expect('a moved pin with one other place is a warning naming the new line',
      found.length === 1 && found[0].severity === 'warning' && found[0].message.includes(`to line ${want},`))
    let r = repinFile(f, lintFile, { shape: false })
    expect('--repin rewrites the moved pin to its one place', r.repinned === 1 && r.refused.length === 0
      && JSON.parse(fs.readFileSync(f, 'utf8')).groups[0].brief === `See ${target}:${want} "Not a citation" for the null row.`)
    expect('the re-pinned brief lints clean', pathline(f).length === 0)
    const before = fs.readFileSync(f, 'utf8')
    r = repinFile(f, lintFile, { shape: false })
    expect('null: a pin in place is not rewritten and the file keeps its bytes', r.repinned === 0 && fs.readFileSync(f, 'utf8') === before)
    f = roster(`See ${target}:2-3 "Not a citation" for the null row.`)
    repinFile(f, lintFile, { shape: false })
    expect('a moved range keeps its length at the new place', fs.readFileSync(f, 'utf8').includes(`${target}:${want}-${want + 1} `) && pathline(f).length === 0)
    f = roster(`See ${target}:2 "is_skipped" for the fence.`)
    found = pathline(f)
    const two = fs.readFileSync(f, 'utf8')
    r = repinFile(f, lintFile, { shape: false })
    expect('an anchor at several places is an error and is not rewritten',
      found.length === 1 && found[0].severity === 'error' && found[0].message.includes('ambiguous') && r.repinned === 0 && fs.readFileSync(f, 'utf8') === two)
    f = roster(`See ${target}:2 for indented_is_skipped.`)
    found = pathline(f)
    expect('with no quoted phrase, a symbol at one other place is a moved pin',
      found.length === 1 && found[0].severity === 'warning' && found[0].message.includes(`to line ${lineOf('indented_is_skipped')},`))
    f = roster(`See ${target}:2 for the is_skipped fences.`)
    found = pathline(f)
    const bare = fs.readFileSync(f, 'utf8')
    r = repinFile(f, lintFile, { shape: false })
    expect('an unquoted anchor at several places is an error and is not rewritten',
      found.length === 1 && found[0].severity === 'error' && found[0].message.includes('ambiguous') && r.repinned === 0 && fs.readFileSync(f, 'utf8') === bare)
    f = roster(`See ${target}:2 "no such phrase anywhere" for nothing.`)
    found = pathline(f)
    expect('an anchor that is gone is an error', found.length === 1 && found[0].severity === 'error' && found[0].message.includes('anywhere else in the file'))
    // A quoted phrase is the anchor the brief cites: when it is gone, a shorter
    // symbol of the same clause found once elsewhere must not stand in for it.
    f = roster(`See ${target}:2 "no such phrase anywhere" which bounds indented_is_skipped.`)
    found = pathline(f)
    const gone = fs.readFileSync(f, 'utf8')
    r = repinFile(f, lintFile, { shape: false })
    expect('a gone quoted anchor stays an error when a clause symbol sits once in the file',
      found.length === 1 && found[0].severity === 'error' && found[0].message.includes('no such phrase anywhere')
      && r.repinned === 0 && fs.readFileSync(f, 'utf8') === gone)
    f = roster(`See ${target}:2 "Not a citation" beside "indented_is_skipped" for two rows.`)
    found = pathline(f)
    const apart = fs.readFileSync(f, 'utf8')
    r = repinFile(f, lintFile, { shape: false })
    expect('two quoted anchors each at one place but on different lines are an error and are not rewritten',
      found.length === 1 && found[0].severity === 'error' && found[0].message.includes('different lines')
      && r.repinned === 0 && fs.readFileSync(f, 'utf8') === apart)
    // An anchored bare `:N-M` (class 2b) re-pinned to a file's last line keeps
    // its range inside the file, as class 2's does.
    const tail = 'dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/clean_fixture/bounded.py'
    const tailLines = (fileLines(tail) || []).join('\n').replace(/\n+$/, '').split('\n')
    const last = tailLines[tailLines.length - 1].trim()
    expect('precondition: the anchored fixture resolves and its last line sits once in it',
      resolveModuleFile('bounded') === tail && last.length >= 4 && tailLines.filter((l) => l.includes(last)).length === 1)
    f = roster(`The loop "${last}" in bounded.add at :1-3 trims old days.`)
    r = repinFile(f, lintFile, { shape: false })
    const anchored = (g) => lintFile(g, { shape: false }).filter((x) => x.kind === 'path:line (anchored)')
    expect('an anchored range re-pinned at the end of the file ends inside it',
      r.repinned === 1 && JSON.parse(fs.readFileSync(f, 'utf8')).groups[0].brief.includes(`at :${tailLines.length}-${tailLines.length} `)
      && anchored(f).length === 0)
    const twice = repinText('{"a": "x.py:1", "b": "x.py:1"}', [{ text: 'x.py:1', repins: [{ index: 0, length: 6, text: 'x.py:2' }] }])
    expect('a cited string in the file twice is refused, not guessed', twice.refused.length === 1 && twice.repinned === 0 && twice.text === '{"a": "x.py:1", "b": "x.py:1"}')
  } finally {
    fs.rmSync(dir, { recursive: true, force: true })
  }
  if (problems.length) {
    console.log('\nREPIN VACUOUS:')
    for (const p of problems) console.log(`  ${p}`)
    return 1
  }
  console.log('\nREPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin in place is untouched')
  return 0
}

function assertDriverGuard() {
  const thrower = () => {
    throw new TypeError(GUARD_PROBE)
  }
  let findings
  try {
    findings = lintFileGuarded('(driver-guard probe)', {}, thrower)
  } catch (e) {
    console.log(`\nGUARD VACUOUS: a throw escaped lintFileGuarded (${e.message}); one bad roster would abort the run`)
    return 1
  }
  if (!findings.some((f) => f.severity === 'error' && f.message.includes(GUARD_PROBE))) {
    console.log('\nGUARD VACUOUS: lintFileGuarded swallowed a throw instead of reporting it')
    return 1
  }
  console.log("\nGUARD ok: an unexpected throw is reported as that roster's own error")
  return 0
}

function main() {
  const argv = process.argv.slice(2)
  const repin = argv.includes('--repin')
  const args = argv.filter((a) => a !== '--repin')
  const defaultRun = args.length === 0
  const files = defaultRun
    ? workflowFiles(ROSTER_FILE_RE)
    : args

  // A carry file is linted with the carry rules whether it arrives from the
  // default scan or is named on the command line -- a reviewer re-running one
  // file must get the same verdict CI got.
  const isCarry = (f) => CARRY_FILE_RE.test(path.posix.basename(f))
  const carries = defaultRun ? carryFiles() : files.filter(isCarry)
  const rosters = defaultRun ? files : files.filter((f) => !isCarry(f))
  const roster = rosterIssues()

  // The re-pin run writes and exits: it lints nothing else and runs no
  // acceptance, so its exit code is its own (1 on a string it had to refuse).
  if (repin) {
    let refused = 0
    for (const f of [...rosters, ...carries]) {
      const r = isCarry(f) ? repinFile(f, lintCarryFile, { roster }) : repinFile(f, lintFile)
      for (const t of r.refused) console.log(`REPIN REFUSED ${path.relative(ROOT, f)}: the cited text is not in the file exactly once as JSON: ${JSON.stringify(t)}`)
      if (r.repinned) console.log(`REPIN ${path.relative(ROOT, f)}: ${r.repinned} pin(s) rewritten`)
      refused += r.refused.length
    }
    console.log(`REPIN: ${rosters.length + carries.length} file(s) read, ${refused} refused`)
    process.exit(refused ? 1 : 0)
  }

  let totalErrors = 0
  for (const f of rosters) {
    totalErrors += printReport(path.relative(ROOT, f), lintFileGuarded(f))
  }
  for (const f of carries) {
    totalErrors += printReport(path.relative(ROOT, f), lintFileGuarded(f, { roster }, lintCarryFile))
  }
  if (defaultRun) totalErrors += printReport(PLAYBOOK_FILE, lintPlaybookFile(path.join(ROOT, PLAYBOOK_FILE)))
  // Printed even at zero, and named: a destination nobody has written to is a
  // fact a reviewer should read, not an absence they have to infer.
  console.log(`\nCARRY: ${carries.length} carry file(s) (dev/programme/carries/carry-<issue>.json)`)
  console.log(`\nTOTAL: ${totalErrors} error(s) across ${rosters.length + carries.length} file(s)`)
  // Summed rather than short-circuited: a run that fails one acceptance still
  // reports every other one, so a report names every rule that stopped holding.
  let acceptanceRc = 0
  if (defaultRun) {
    acceptanceRc += assertAcceptanceFixture('wave-1b-931dffe.json', '931dffe', { shape: false }, REQUIRED_931DFFE)
    acceptanceRc += assertAcceptanceFixture('shape-defects.json', 'shape-defects', {}, REQUIRED_SHAPE_DEFECTS)
    acceptanceRc += assertCountDrift()
    acceptanceRc += assertDriverGuard()
    acceptanceRc += assertGrepExcludeBounded()
    acceptanceRc += assertLocateOldFirst()
    acceptanceRc += assertIssuelessWarning()
    acceptanceRc += assertRosterIssues()
    acceptanceRc += assertCarryFixtures()
    acceptanceRc += assertCarryControl()
    acceptanceRc += assertLegacyControl()
    acceptanceRc += assertLegacyListedClean()
    acceptanceRc += assertTreeRev()
    acceptanceRc += assertPlaybookFixtures()
    acceptanceRc += assertRepin()
    acceptanceRc += assertRosterFiles()
  }
  process.exit(totalErrors > 0 || acceptanceRc ? 1 : 0)
}

// Import-safe: the CLI path runs only when this file IS the entry point, so
// policy_lint.mjs can reuse the resolvers above without running the linter.
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main()
}
