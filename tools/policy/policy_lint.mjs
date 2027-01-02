// Policy-document linter: the refusal for the governance corpus.
//
// WHY THIS EXISTS. `brief_lint.mjs` checks citations in wave rosters and
// deliberately does not read `dev/programme/plan-*.md`, `HANDOVER.md` or
// `dev/governance/roles/` (.cursor/rules/brief-citations.mdc). So the four
// citation classes are enforced downward onto rosters and practised by
// nothing that governs a seat. The 2026-09 governance audit measured the
// consequence: dead symbols inside dispatch instructions, counts that drifted
// only ever upward, and one `gh` invocation per contract in an environment with
// no `gh`, and an always-loaded file that grew from 134 to 464 lines with no
// commit ever making it shorter.
//
// This script is that refusal. It reuses brief_lint's resolvers by import --
// one implementation of "does this path/symbol/metric resolve", not two --
// and adds the checks a prose policy file needs and a JSON roster does not.
//
// Check classes over the corpus (`--list` prints the whole set), among them:
//   citations   paths, path:line and named symbols in policy prose resolve
//   counts      a literal count in policy prose matches its derivation
//   no-gh       no `gh <verb>` outside the MCP mapping table
//   budgets     one-sided size caps: a policy file may shrink, never grow
//   index       CLAUDE.md names every policy file, and every file it names exists
//   duplicates  no 12-word run shared between two policy files
//
// ...and those that measure the LOOP around it -- whether the process that
// maintains the corpus is still running. These read merged history, so none of
// them runs on a pull request (see the `record` job in governance.yml):
//   record      every merged pull request has a disposition somewhere  (refuses)
//               -- except a RECORD-CLASS merge (delivery rows, carry ledgers,
//               plan files, nothing else), which is the record being written
//               and is listed as `self-disposing (record-class)` instead
//   stats       verdict and friction histograms, and what they would open
//   sunset      rules that have outlived the reason they were written
//
// Every class is otherwise deletable in silence, so the no-arg (CI) path also
// runs an acceptance over fixtures/policy-rot/ and fixtures/policy-loop/, which
// states the errors each class must still produce and the healthy input each
// must stay silent on. A run that finds nothing and a gutted linter look
// identical without it.
//
//   node tools/policy/policy_lint.mjs            # lint + acceptance (CI)
//   node tools/policy/policy_lint.mjs --list     # every check + fixture
//   node tools/policy/policy_lint.mjs --budgets  # sizes vs caps
//   node tools/policy/policy_lint.mjs --hooks [settings.json]  # wired and self-testing
//   node tools/policy/policy_lint.mjs --report   # enforcement summary
//   ... | node tools/policy/policy_lint.mjs --corpus-filter  # keep the policy paths
//   node tools/policy/policy_lint.mjs --verdict-class <word>  # a block's class word: rc 0 taught, 1 not, 2 unread
//   node tools/policy/policy_lint.mjs <files...> # lint just these
//   node tools/policy/policy_lint.mjs --record-known-bad   # reseed the ratchet
//   node tools/policy/policy_lint.mjs --pr-body <file> --head <sha> [--base <sha>] [--title t] [--red names] [--paths-file f] [--existing-file f] [--author login] [--outside-author login | --outside-pull f --outside-ref sha] [--commits-file f] [--required-file f]
//   node tools/policy/policy_lint.mjs --record --since <ref>   # dispositions
//   node tools/policy/policy_lint.mjs --stats  --since <ref>   # histograms
//   node tools/policy/policy_lint.mjs --sunset --since <ref>   # dead rules
//   ... --record|--stats|--sunset --since <ref> --window-cache <file>   # one window walk shared by the three
//
// `--record` and `--record-known-bad` are two different things and the names sit
// one hyphen apart: the first REFUSES a merge with no disposition, the second
// reseeds the known-bad ledger. Argument matching below is exact-string, never
// prefix, so neither can be reached by mistyping the other.

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync, spawnSync } from 'node:child_process'
import {
  trackedFiles,
  resolvePathToken,
  symbolInTree,
  budgets,
  resolveMetricName,
  liveVersion,
  tagRefsIn,
  fileLines,
  symbolCandidates,
  PATH_TOKEN_RE,
  PATHLINE_RE,
  METRIC_LITERAL_RE,
  NEGATION_RE,
  ROSTER_FILE_RE,
  CARRY_FILE_RE,
} from './brief_lint.mjs'
import { checkCounts, derivations, liveRequiredContexts, liveRequiredContextsWhy, checkRequiredContexts, requiredContextsDrift, TOKEN_HIDDEN_SKIP_RE, unexpectedSkips, canon, canonList, excludeMoved, listDir, at, moves, locate } from './counts.mjs'
import { inspectRender } from './render_md.mjs'
import { DEPENDABOT_AUTHORS, dependabotManifests, dependencyBumpProblems, parseCommits } from './dependabot_contract.mjs'

// brief_lint's CODE_EXTS has no `mdc`, because a wave roster never cites one.
// Half this corpus's citations are `.cursor/rules/*.mdc`, so they are matched
// here rather than by widening a regex the roster linter depends on.
const MDC_PATH_RE = /(?<![\w./-])\.?(?:[A-Za-z0-9_][A-Za-z0-9_.-]*\/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.mdc\b/g
// ...and the same for `file.mdc:120`, which PATHLINE_RE cannot see for the same
// reason. Named groups match brief_lint's, so one loop handles both.
const MDC_PATHLINE_RE =
  /(?<![\w./-])(?<pth>\.?(?:[A-Za-z0-9_][A-Za-z0-9_.-]*\/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.mdc):(?<start>\d+)(?:[-\u2013](?<end>\d+))?\+?/g

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')

function git(args, { allowFail = false, env, quiet = false } = {}) {
  try {
    return execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, ...(env ? { env } : {}),
      ...(quiet ? { stdio: ['ignore', 'pipe', 'pipe'] } : {}) })
  } catch (e) {
    if (allowFail) return ''
    throw e
  }
}

// symbolInTree greps the whole tracked tree, and the policy file being linted
// is tracked, so a symbol invented in that file resolved against itself. That
// inverted the check on 24 of 28 files: brief_lint is immune only because its
// rosters live under the `.claude/` prefix it already excludes. Excluding
// only the file under test was not enough: a symbol invented in two
// policy files resolved against the other one, so a pair of briefs could keep
// each other's dead citation alive indefinitely. A policy file's symbol has to
// resolve against production, tests or tooling -- prose citing prose is the
// thing this check exists to catch. The
// MCP mapping table in `web-fragments.md` is the registry of tools that
// live OUTSIDE this repository, which is why the symbol pass already skips that
// file entirely. A contract instructing one of those tools cites a real thing
// that no tree grep can find, so the table is consulted as an allowlist.
//
// Deliberately an allowlist and not a directory exemption: `.claude/workflows/`
// also holds the wave scripts, whose prompt strings are brief PROSE citing
// production symbols. Widening the grep to that directory made five genuinely
// dead citations resolve against prose that merely mentions them -- the same
// prose-citing-prose trap the `.cursor/` exclusion exists for.
let _mcpTools = null
function isMcpTool(symbol) {
  if (!_mcpTools) {
    const raw = read('.claude/workflows/web-fragments.md') ?? ''
    _mcpTools = new Set()
    for (const block of raw.matchAll(/const GH(?:_[A-Z]+)? = `([\s\S]*?)`/g)) {
      for (const m of block[1].matchAll(/\b([a-z][a-z0-9]*(?:_[a-z0-9]+)+)\b/g)) {
        _mcpTools.add(m[1])
      }
    }
  }
  return _mcpTools.has(symbol)
}

// The budget file's own keys are the second allowlist. A rule that governs the
// caps has to name them, and they live under `.claude/`, which the grep below
// excludes wholesale for a reason the comment above states. Sourced FROM the
// file rather than hand-listed, so it cannot drift: a key that is renamed stops
// being citable in the same commit that renames it.
//
// Extending the grep to `.claude/workflows/*.mjs` instead was measured and
// refused -- `SCREAMING_SNAKE` and `min_ink_gap`, two of the five dead
// citations the wholesale exclusion keeps dead, resolve against COMMENTS in
// `brief_lint.mjs` that name them precisely to say they are not pinned. The
// known-bad ledger reported both as `entry no longer fires`. An extension is
// prose or code by what it holds, not by its name.
let _budgetKeys = null
function isBudgetKey(symbol) {
  if (!_budgetKeys) {
    _budgetKeys = new Set()
    try {
      const b = JSON.parse(read(BUDGET_FILE) ?? '{}')
      for (const k of Object.keys(b)) _budgetKeys.add(k)
      for (const k of Object.keys(b.roles ?? {})) _budgetKeys.add(k)
      for (const spec of Object.values(b.roles ?? {})) for (const k of Object.keys(spec)) _budgetKeys.add(k)
    } catch {}
  }
  return _budgetKeys.has(symbol)
}

let _policySpec = null
function symbolElsewhere(symbol, exceptRel) {
  if (isMcpTool(symbol)) return true
  if (isBudgetKey(symbol)) return true
  if (!_policySpec) _policySpec = policyFiles().map((f) => `:!${f}`)
  const spec = _policySpec.includes(`:!${exceptRel}`) ? _policySpec : [..._policySpec, `:!${exceptRel}`]
  const out = git(
    ['grep', '-I', '-l', '-w', '-F', symbol, '--', '.', ...excludeMoved([':!.claude', ':!.cursor', ':!tools/audit/round2', ...spec])],
    { allowFail: true }
  )
  return !!(out && out.trim())
}

// A path or symbol cited alongside a tag SHA is checked AT that tag, which is
// what brief_lint's rule 1 does. The first draft skipped the whole FILE when
// any hex token appeared anywhere in it, so one tag citation in a header
// disabled every path and symbol check below it -- on six files, three of them
// role contracts. The skip is now per token and has to resolve at the ref.
const _refListing = new Map()
function refListing(ref) {
  if (_refListing.has(ref)) return _refListing.get(ref)
  const out = git(['ls-tree', '-r', '--name-only', ref], { allowFail: true })
  const list = out ? out.split('\n').filter(Boolean) : null
  _refListing.set(ref, list)
  return list
}

function pathAtRef(ref, token) {
  const list = refListing(ref)
  if (!list) return false
  if (list.includes(token)) return true
  const base = path.posix.basename(token)
  return list.some((f) => path.posix.basename(f) === base)
}

function symbolAtRef(ref, symbol) {
  const out = git(['grep', '-I', '-l', '-w', '-F', symbol, ref], { allowFail: true })
  return !!(out && out.trim())
}

// resolvePathToken resolves a bare basename against ANY tracked file sharing it. That
// is right for "does this path exist" and wrong for "is line N inside it":
// A citation like `README.md:400` would be measured against whichever same-named
// file the listing happened to yield. A line range is only checked where the
// basename is unambiguous.
let _byBase = null
function candidatesFor(token) {
  if (!_byBase) {
    _byBase = new Map()
    for (const f of canonList(git(['ls-files']).split('\n').filter(Boolean))) {
      const b = path.posix.basename(f)
      if (!_byBase.has(b)) _byBase.set(b, [])
      _byBase.get(b).push(f)
    }
  }
  const exact = _byBase.get(path.posix.basename(token)) ?? []
  if (exact.includes(token)) return [token]
  return exact
}

function read(rel) {
  try {
    return fs.readFileSync(at(rel), 'utf8')
  } catch {
    return null
  }
}

// ---------------------------------------------------------------------------
// The policy set. Everything CLAUDE.md's "Where the policy is" section binds a
// seat to, plus the two READMEs a seat is sent to read. Kept as globs resolved
// against the tracked tree so a new brief joins without editing this list.

const POLICY_GLOBS = [
  /^CLAUDE\.md$/,
  // The harness-neutral entry point: ZCode and Codex auto-load a root
  // AGENTS.md where Claude Code loads CLAUDE.md. It defers to CLAUDE.md and
  // states no policy of its own, but it is seat-facing text a harness loads
  // before anything else. So it is measured and capped like the rest of the
  // corpus rather than sitting outside every cap as a door prose can leave
  // through. Widening this list is the owner's decision; this entry was made
  // by the owner's instruction in the pull request that added it.
  /^AGENTS\.md$/,
  // `.cursor/rules/*.mdc` is NOT here: it is generated from `.claude/rules/`
  // by rules_sync.mjs, whose --check byte-compares it. Linting a generated copy
  // reports every finding twice, doubles every ledger entry, and -- since the
  // bodies are identical by construction -- makes `duplicates` refuse every copy.
  // The source is linted; the output is compared.
  /^\.claude\/rules\/[a-z0-9-]+\.md$/,
  // R9-RO-5: the canonical copies. `trackedFiles` still spells a moved path
  // by its old name (canon) until R9-RO-9, so the patterns above keep matching
  // that spelling. These match a listing that has not been canon'd, and the
  // coverage probe below.
  /^dev\/governance\/rules\/[a-z0-9-]+\.md$/,
  /^dev\/governance\/roles\/[A-Za-z0-9_.-]+\.md$/,
  /^dev\/governance\/dimensions\/[A-Za-z0-9_.-]+\.md$/,
  // The owner's acceptance criteria per dimension, named by
  // dev/audit/config/objective.json's owner_criteria: what a finder grades
  // against, so measured like the brief beside it (R11-PRE-OWNER-CRITERIA,
  // under mandate 6893738184).
  /^dev\/governance\/dimensions\/criteria\/[A-Za-z0-9_.-]+\.md$/,
  /^tools\/audit\/briefs\/[A-Za-z0-9_.-]+\.md$/,
  /^tools\/audit\/README\.md$/,
  /^dev\/audit\/README\.md$/,
  /^tests\/README\.md$/,
  /^\.claude\/workflows\/web-fragments\.md$/,
  // A skill is seat-facing text loaded by the harness at the moment a pull
  // request event arrives, which makes it policy with an unusually short path
  // to acting on it. It is linted like the rest.
  /^\.claude\/skills\/[a-z0-9-]+\/SKILL\.md$/,
  // The template states the contract `checkPrBody` enforces, so a seat follows
  // it and CI grades against it. It was given a cap while it was outside this
  // list, which compared it against nothing: measured at 539 lines with the cap
  // recorded at 38, the run was still `TOTAL: 0`. A cap on an unmeasured file
  // is the whole escape `checkOrphanCaps` now refuses, and the fix for THIS
  // file is to measure it rather than to drop its cap.
  /^\.github\/PULL_REQUEST_TEMPLATE\.md$/,
]

// Always loaded by a tool, so their size is charged to every session.
//
// `CLAUDE.md` always. A `.claude/rules/*.md` only when it has NO `paths:` key:
// the harness loads an unscoped rule at session start and a scoped one when the
// seat reads a file matching one of its globs. Charging a scoped rule to every
// session would overstate the floor and make the cap refuse the very scoping
// that lowers it.
const RULE_FILE = /^\.claude\/rules\/[a-z0-9-]+\.md$/
function isAlwaysLoaded(rel) {
  if (rel === 'CLAUDE.md') return true
  if (!RULE_FILE.test(rel)) return false
  const raw = read(rel)
  if (raw == null) return false
  const fm = /^---\n([\s\S]*?)\n---/.exec(raw)
  return !(fm && /^paths:/m.test(fm[1]))
}

// Every tracked file under a policy DIRECTORY has to be matched by a glob
// above. A one-character gap is enough to lose one silently. The `.mdc` pattern
// allowed no digits while the `.claude/rules/` pattern beside it did, so a rule
// file with a digit in its name would have left the corpus entirely. The run
// would still have printed `TOTAL: 0`. This is the same argument
// closure.orphan_files() makes about the gate -- a file that is neither matched
// nor deliberately excluded is an oversight, not a pass.
const POLICY_DIRS = [
  /^\.cursor\/rules\//,
  /^\.claude\/rules\//,
  /^\.claude\/skills\//,
  /^\.agents\/skills\//,
  /^tools\/audit\/briefs\//,
  /^dev\/governance\//,
]
// Deliberate exclusions: write-once evidence under briefs/, and generated copies.
const POLICY_DIR_EXCLUDE = [
  /^tools\/audit\/briefs\/.*\.(json|txt|png|svg)$/,
  // Generated from `.claude/rules/` and byte-compared by `rules_sync --check`,
  // which is a stronger guarantee than linting it a second time would give.
  /^\.cursor\/rules\/[a-z0-9-]+\.mdc$/,
  // Generated from dev/governance/rules/ (D1). The source is the measured copy.
  /^\.claude\/rules\/[a-z0-9-]+\.md$/,
  // Generated from .claude/skills/ and dev/governance/rules/ by rules_sync.mjs.
  /^\.agents\/skills\/[a-z0-9-]+\/SKILL\.md$/,
  // A grader's data (budgets, ledgers, exclusions), read by the checks that
  // own it and never prose. The four moved here escaped only because the move
  // map spells them by their old `.claude/workflows/` names; a new one did not
  // (R10-MACHINERY-RATCHETS), and R9-RO-9 would have flagged all five.
  /^dev\/governance\/config\/[a-z0-9_]+\.json$/,
]

// `files` is injectable for ONE reason: the acceptance. This check runs over
// the tracked tree. There, a healthy corpus produces nothing, so a fixture
// directory cannot make it fire, and the whole check was deletable in silence.
// The `--self-test` 11/11 and `FIXTURE ok` both stayed green with the call site
// removed. Passing a synthetic file list is what lets the pin invoke the real
// function instead of re-testing its regexes, which is a different change.
function uncoveredPolicyFiles(files = null) {
  const list = files ?? trackedFiles().list
  return list
    .filter((f) => POLICY_DIRS.some((re) => re.test(f)))
    .filter((f) => !POLICY_GLOBS.some((re) => re.test(f)))
    .filter((f) => !POLICY_DIR_EXCLUDE.some((re) => re.test(f)))
    .sort()
}

// The corpus-level checks, as a LIST rather than four calls inline, so the
// acceptance can assert what is in it. `checkCoverage` was pinned by the
// acceptance calling it directly, which left it deletable from the pipeline
// with every pin green.
//
// The list pins MEMBERSHIP AND IDENTITY, and that is all it pins. It does not
// pin that the loop over it runs: truncating `main`'s own `for` line disables a
// check with the list intact, and no assertion inside a program can pin its own
// last call site. One unpinned hop, named here rather than claimed away.
//
// Membership alone was not enough either. `length === 4` is arity, and three
// different edits keep the arity while disabling the check: a no-op arrow, a
// duplicated entry, and -- the one that needs no malice -- replacing the
// wrapper below with `checkCoverage` itself. That last is a ONE-TOKEN cleanup
// an earlier version of this comment openly invited, and it silently voids the
// check, because the loop passes the POLICY FILE list and every policy file is
// covered by definition. Hence the name, and hence asserting names.
const CORPUS_CHECK_NAMES = ['checkIndex', 'checkDuplicates', 'checkBudgets', 'coverageOverTree', 'namedDocsOverTree', 'citationPresenceOverTree', 'orphanCapsOverTree', 'requiredContextsOverTree', 'checkProvenance', 'rowFreezeOverPlan', 'ruleBindingOverTree', 'ledgerGrowthOverTree']

// THE RECORD MODE'S CHECKS, enumerated HERE beside the corpus list rather than
// in the mutation lane, for the reason the corpus list gives about itself: a
// second copy is the same defect one level up, and a regex over this file's
// source re-derives the enumeration from spelling.
//
// `cmdRecordDispositions` prints four lines -- `RECORD:`, `TABLES:`, `CAPS:`
// and `RENDER:` -- and each is driven inside `assertAcceptance` against a
// fixture under fixtures/policy-loop/, so a check emptied outright is already
// refused THERE. That is not the question this list is for. The corpus lane's
// whole argument is that an acceptance cannot derive its own drive loop, and
// the argument does not weaken one mode over. Nothing established that the
// drive which is supposed to catch an emptied `checkTableSplit` is the drive
// that runs. #683. `checkRender` is the fourth (#682).
//
// An entry carries its FILE and its mutation KIND, because two of the five are
// not functions in this module:
//
//   - `checkCounts` and the regex list its `caps` rule scans both live in
//     counts.mjs, so mutating them means mutating that file and pointing this
//     one's import at the copy.
//   - `CAP_RES` is not a function at all, and emptying it is a DIFFERENT
//     mutation from emptying the check: `checkCounts` still runs, still walks
//     COUNT_RULES, and the `caps` rule simply scans every line with no regex. Silent,
//     and on a corpus that states no cap it is indistinguishable from
//     a correct run -- which is the shape decisions/0002 is about.
//
// WHAT THIS DOES NOT COVER, on the same terms as the corpus list above: it is a
// list, not a registry. So a check the record mode grows and nobody adds here
// is mutated by nothing and this file cannot tell. The converse IS covered, and
// by the lane rather than by an assertion here: an entry the record mode has
// stopped driving survives its own emptying and is reported `ACCEPTED`.
const LOOP_CHECK_NAMES = [
  { name: 'checkRecord', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkTableSplit', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkRender', file: 'policy_lint.mjs', kind: 'return' },
  // The fifth loop output: the conditional fetch-failure skip line, printed by
  // both `--record` and `--stats` (enumSkipLine). It produces no findings, so
  // the acceptance drives its SHAPE directly -- the one output whose deletion
  // leaves every count green and only the marker's own pin red.
  { name: 'enumSkipLine', file: 'policy_lint.mjs', kind: 'return' },
  // The sixth: the window guard's OTHER half (badRefLine), printed by every
  // mode that takes `--since`. Same reason as the fifth -- it produces no
  // findings, so the acceptance drives its shape directly. It has a different
  // arm: `enumSkipLine` covers a fetch that died. This one covers a ref that never
  // resolved, which reaches an empty window one step earlier and with no
  // marker of its own until this existed.
  { name: 'badRefLine', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkCounts', file: 'counts.mjs', kind: 'return' },
  { name: 'CAP_RES', file: 'counts.mjs', kind: 'array' },
  // The pr-body contract and the one friction grammar it shares with `--stats`. Neither
  // is a record-mode check; both are driven inside the same acceptance
  // and were in the position the corpus checks were in before this lane
  // existed -- an emptied `checkPrBody` was refused by eight fixture pins and
  // nothing asked whether the drive that holds those pins is the drive that
  // runs. Emptying `frictionEntries` leaves the contract accepting every
  // `## Friction` section and the histogram keying nothing, which is the
  // silent shape the shared parser replaced.
  { name: 'checkPrBody', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'figureBlockProblems', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'frictionEntries', file: 'policy_lint.mjs', kind: 'return' },
  // The histogram's KEYING, which is a second silent shape beside the grammar's:
  // `frictionEntries` decides what an entry IS, `frictionKey` decides which key
  // it counts under. An emptied keyer leaves every entry parsed, every
  // count printed, and every rule filed under whichever spelling a seat typed. That
  // is the defect this entry arrived with, and it was invisible to the
  // whole acceptance until the keying window pinned it.
  { name: 'frictionKey', file: 'policy_lint.mjs', kind: 'return' },
  // The seventh: `--sunset`'s marker census (sunsetMarkerLine), printed by the
  // third loop mode. Same shape as the fifth and sixth -- no findings, so the
  // acceptance drives its SHAPE and both ends of it. The reason it exists
  // is that this class's zero was the one print in the corpus that a reader
  // could not tell from a measurement (#1469, D11-03).
  // The record-class predicate. Pure over a path list, so emptying it is the
  // mutation that turns every merge back into an unrowed one. That is the recursion
  // this exists to end. The acceptance arms beneath the record region
  // pins drive it both ways, so the emptied form refuses.
  { name: 'recordClassPaths', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'sunsetMarkerLine', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkCitations', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkNoGh', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'checkSunset', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'statsFindings', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'lintFile', file: 'policy_lint.mjs', kind: 'return' },
  { name: 'applyKnownBad', file: 'policy_lint.mjs', kind: 'return' },
]

// WHAT THIS PIN DOES NOT COVER, stated rather than implied. It compares the
// wired list against the names above, so it catches a registered check that is
// mis-wired -- removed, duplicated, replaced by a no-op or by an unwrapped
// call. It CANNOT catch a check function that was never registered at all:
// adding `checkNamedDocs` and forgetting both lists left every pin green, which
// is how this comment came to exist. Detecting that needs a registry the
// checks declare themselves into, and until one exists this is the floor.
const CORPUS_CHECKS = []

// Named, not an arrow, so removing the wrapper is a rename the acceptance sees. It
// discards the loop's argument deliberately: the loop passes the POLICY FILE
// list, and coverage's whole subject is a file that list does not contain.
//
// A name pin is not a behaviour pin. Asserting only the name left two silent
// mutations -- a body of `return []`, and one forwarding the loop's argument as
// `checkCoverage(files)` -- each of which keeps every pin green and stops the
// check firing. `coverageFileSource` exists so the acceptance can drive this
// wrapper for real: it returns null in production, which `checkCoverage` reads
// as "the tracked tree", and the acceptance swaps it for a synthetic list. Both
// mutations then fail, because `return []` reports nothing and a forwarded
// `files` is undefined here and falls back to the tree.
let coverageFileSource = () => null

function coverageOverTree() {
  return checkCoverage(coverageFileSource())
}

// Deliberately outside the corpus, each for a stated reason. CLAUDE.md's own
// scope rule -- "it does not govern README.md or the rest of docs/" -- puts the
// first two beyond it; the last two are programme records a seat reads as data
// rather than as policy. Adding to this list is a visible edit in the diff a
// reviewer reads, which is the same bar as raising a cap.
const CORPUS_EXCLUDED = new Set([
  'README.md',                        // user-facing
  'RELEASE_NOTES.md',                 // user-facing
  'docs/audit-2026-09.md',            // evidence register
  'docs/plan-2026-09-open-issues.md', // plan of record
  'DISCLAIMER.md',                    // user-facing, same ground as README.md
  'dev/archive/README.md',            // archive index, not policy; a seat is not sent here to learn a rule
  // The living handover left POLICY_GLOBS by the owner's decision of 2026-09-16
  // (#201 comment 5702401684): it carries state, not rules, changes with nearly
  // every record PR, and so owes no `## Approval` and no code-owner review. Its
  // cap went with it. The residual risk is ADRs' below: prose moved into it
  // leaves the corpus, and only a reviewer reading the diff sees that.
  'docs/HANDOVER.md',
  // The architecture decision records. An ADR states a decision ALREADY TAKEN
  // and the measurement behind it; it binds no seat and no seat is sent to one
  // to learn what it must do. The corpus machinery is built for text that binds
  // someone. There, `checkIndex` refuses a policy file `CLAUDE.md` does not name,
  // because "the index is the only way a seat finds a policy file". And
  // naming them all here would push the ALWAYS-LOADED set, the one number this
  // audit exists to drive down, past its cap to carry documents nobody must
  // read. Measured before choosing, and stated as a SHAPE rather than a count. The
  // reason is that the count is a function of how many decisions exist and this comment
  // has already carried three stale readings: 14, then 24, then 24 again after
  // the list grew. Bringing `dev/governance/decisions/` under POLICY_GLOBS reports, for
  // every decision, one [budgets] error (no cap) and one [index] error (CLAUDE.md
  // does not name it), plus [duplicates] between records that share a paragraph
  // and [citations] below. The total therefore grows with the directory, which is
  // itself half the argument. Re-derive it rather than reading it here: put the
  // glob back, delete the exclusion entries, and run the linter. The
  // five [citations] are named one by one rather than summarised. The reason is that
  // the first version of this sentence said they were all 0003's and three of
  // them are: `docs/Zednotes.md`, `NOT_A_DOCUMENT` and `NEVER_NOT_A_DOCUMENT`,
  // correct BECAUSE 0003 describes an experiment over files and symbols that do
  // not exist. The fourth is 0005 citing `docs/plan-2026-09-governance-audit.md`
  // and is a TRUE positive: that plan is archived on a branch and is not in this
  // tree. The fifth is 0006 citing `POLICY_GLOBS`, which exists a few lines
  // above here. `git grep -w POLICY_GLOBS` finds three tracked files, and
  // `symbolElsewhere` below excludes all three by three different clauses of
  // its own inline list: this file by `:!.claude`, ADR 0002 by `...spec` (a
  // policy file cannot satisfy a citation, and once ADRs are policy files --
  // the state being measured -- 0002 is one), and 0006 itself by `exceptRel`. Two
  // are independently sufficient: dropping `:!.claude` removes this error,
  // and so does un-excluding 0002. Neither total is written here -- the previous
  // two versions of this sentence carried one, both went stale, and the second
  // went stale in the same commit that removed the count from the sentence above
  // it. Named this precisely because the
  // sentence has been wrong twice, once as "all five are 0003's" and once as
  // `SYMBOL_GREP_EXCLUDE`, which this file imports and never calls on this
  // path. So three of the five are a check applied to the wrong kind of text,
  // one is the check working, and one is three exclusions meeting a document
  // that cites into all of them. The count grows with the directory, which is
  // the other half of the argument: measuring ADRs makes the corpus pay per
  // decision.
  //
  // THE RESIDUAL RISK, stated rather than left to be found: prose moved from a
  // capped file into an ADR leaves the corpus and buys headroom in every cap at
  // once, and nothing detects it. Only a reviewer reading the diff does. These
  // are named ONE BY ONE and not by prefix, deliberately. A `.md` is never
  // excused by location here. So the NEXT ADR costs a line in this list. That
  // is the same bar as raising a cap and is the point. It has already been paid
  // once: this comment said "a sixth" while it was written against five, and
  // 0006 landed on `main` before the branch did. A count in a comment goes
  // stale on the next merge; the list is the count.
  'docs/decisions/0001-session-policy-merge-grant.md',
  'docs/decisions/0002-self-witnessed-proxy-assertion.md',
  'docs/decisions/0003-enumerate-what-you-may-ignore.md',
  'docs/decisions/0004-an-assertion-can-be-correct-and-never-run.md',
  'docs/decisions/0005-no-codeowners-while-one-identity-authors-and-approves.md',
  'docs/decisions/0006-policy-merge-grant-regranted-to-the-local-session.md',
  'docs/decisions/0007-after-this-session-owner-approval-per-pull-request.md',
  'docs/decisions/0008-a-seat-identity-distinct-from-the-owner.md',
  // The W4D-G9 decision record (#954): agent identities for author and
  // approver, no separate human approval, the approver created before the
  // rule. Named one by one per the rule above, under the 2026-09-14 session
  // grant (#201 comment 5670246622), which covers the policy change. An
  // uncited ADR needs no line. Measured again on this branch: the file
  // added and cited by nothing keeps TOTAL at 0. But the line is owed the
  // moment a capped file names it. The first will be the handover
  // recording that merge, so it is paid here rather than left to redden the
  // record seat that writes it.
  'docs/decisions/0009-agent-identities-for-author-and-approver.md',
  // The merge-method record (#1041): `main` takes a pull request as a merge
  // commit, the owner's ruling of 2026-09-16. Named one by one per the rule
  // above, and owed rather than optional -- `dev/governance/roles/orchestrator.md`
  // cites it and is capped, so `checkNamedDocs` reports it without this line. THAT
  // SENTENCE SAID THREE FILES until PR #1117's review measured it: it named
  // `.claude/workflows/web-fragments.md` and `dev/governance/roles/fixer.md` too,
  // and neither cites the record any more. The count rotted from three to one
  // with nothing watching -- which is this entry's own thesis, arriving as a
  // wrong sentence in the comment that states it. A prose count of citers is a
  // measurement and decays; only the ONE the check below carries is maintained,
  // and it is carried for the message rather than as the key. That is the whole enforcement a decision citation has here: the cited
  // path must resolve (`checkCitations`) and must be classified (this list). The
  // citation being REMOVED again is the third direction, and it was a clean
  // zero until `checkCitationPresence` below: this entry is listed there, so
  // dropping the last policy-file citation of it now refuses.
  'docs/decisions/0010-merge-commits-on-main.md',
  // The author-identity record (#201 comment 5744682317): pull requests are
  // authored by the `hpo-author` App, seats are LOCAL-ONLY, the retired
  // account never writes again. Named one by one per the rule above, and owed
  // rather than optional: a capped policy file cites it, and
  // `EXCLUDED_BECAUSE_CITED` below refuses the last such citation going.
  'docs/decisions/0011-app-authored-identity.md',
  // The process-diet record (round-8 convergence programme, item F6),
  // revoked 2026-10-21 by decision 0014 and kept as history: it recorded a
  // process moratorium until 2026-10-31, the D11/D13 and D5/D6 cadence, the
  // one-enforcement-point rule, and D14's stop rule. Named one by one per the rule above. Cited by nothing
  // in the capped corpus as of this pull request. TOTAL stays at 0 for
  // this entry. So no capped file's `checkNamedDocs` count depends on it
  // yet; the line is paid here anyway, per this list's own rule that the
  // next ADR costs a line regardless of citation.
  'docs/decisions/0012-process-diet-and-round-cadence.md',
  // The verdict-identity record (the owner's ruling of 2026-09-24): verdicts
  // post as the `hpo-approver` App, budget files are code-owned. Named one by
  // one per the rule above; cited by no capped file, so TOTAL stays at 0.
  'docs/decisions/0013-verdicts-post-as-the-approver-app.md',
  // Round-evidence exclusions (finder reports and round baselines) are DATA,
  // not source: they live in .claude/workflows/corpus_excluded.json and are
  // merged into this set below. They are not here because the `policy-docs`
  // job's restore step (#1403) rewrites this file from the base commit before
  // grading. So a round could not ship its evidence and its exclusions in the
  // same branch -- the catch-22 the data file exists to break.
])

// The round-evidence part of the exclusion set is read from a DATA file rather
// than written into the Set above, so a round can ship its evidence files and
// their exclusions in the same branch. The `policy-docs` job's restore step
// (#1403) rewrites `.claude/workflows/*.mjs` from the base commit before
// grading. That step would erase a round block written here. A `.json` data
// file is outside that pathspec. This is the shape the #1403 fix's own comment
// names for `policy_budgets.json`, `policy_known_bad.json` and
// `cfr_exclusions.json`: a grader's criteria are data, and a fixture's expected
// outcome has to be the data under test.
//
// Fail-closed by construction, so no separate pin is needed for the read: a
// missing or unparseable file, or a non-array `excluded`, merges nothing, and
// the cited-but-unexcluded evidence files then re-arm `named-docs` on the
// production run. That is the same refusal that would have fired on the
// branch that added them, one restore step later. The `deadExcluded` pin below
// still holds every merged entry to a tracked file, so a vacuous entry in the
// data file is refused exactly as a vacuous entry in the Set was.
const CORPUS_EXCLUDED_DATA = 'dev/governance/config/corpus_excluded.json'
for (const rel of roundEvidenceExclusions()) CORPUS_EXCLUDED.add(rel)
// A moved document keeps its old exclusion key, because canon still spells the
// listing that way, and gains the new path so a citation of the destination
// is classified too. Derived from the move map, not a second hand list.
for (const [oldPath, newPath] of moves()) {
  if (!oldPath.endsWith('/')) {
    if (CORPUS_EXCLUDED.has(oldPath)) CORPUS_EXCLUDED.add(newPath)
    continue
  }
  for (const rel of [...CORPUS_EXCLUDED]) {
    if (rel.startsWith(oldPath)) CORPUS_EXCLUDED.add(newPath + rel.slice(oldPath.length))
  }
}

function roundEvidenceExclusions() {
  const raw = read(CORPUS_EXCLUDED_DATA)
  if (raw == null) return []
  let parsed
  try {
    parsed = JSON.parse(raw)
  } catch {
    return []
  }
  const entries = parsed?.excluded
  return Array.isArray(entries) ? entries.filter((e) => typeof e === 'string') : []
}

// Widening the scan past `.md` brought in every `.txt` a policy file cites, and
// in this tree every one of them is DATA rather than a document: the two claim
// files, `tests/requirements-ci.txt`, and the round-2 and wave-5 evidence dumps. A
// directory rule rather than seven more names, because the property is where
// the repository keeps data, and a name list would go stale on the next fixture.
//
// MARKDOWN IS NEVER EXCUSED BY LOCATION. The first version of this list applied
// to every extension. That REOPENED the escape it was written beside. The
// #615 round-two review moved ten lines of CLAUDE.md plus 4756 bytes of new
// prose into `tests/POLICY-NOTES.md` and named it from CLAUDE.md. Then it measured
// `rc=0` with 138 tokens freed in each of the five caps and a two-file diff. The
// prefixes exist for `.txt` and its neighbours, which this repository keeps
// under `tests/` and the evidence directories as data; a `.md` is a document
// wherever it sits, so it is never excused here. Measured cost of the narrowing:
// none -- the healthy tree stays at TOTAL 0 with every fixture pin intact.
const CORPUS_EXCLUDED_PREFIX = [
  'tests/',                            // suite data: fixtures, claim files, requirements
  'dev/audit/waves/w5-g5-195-coverage/',   // wave-5 evidence, kept until that wave closes
]

// A SECOND, DIFFERENT KIND OF EXCLUSION, and it must not be folded into the
// first. CORPUS_EXCLUDED_PREFIX says "this directory holds data, so a
// location-dependent extension is data here" -- and round three established
// that a DOCUMENT is never excused by location, so that list deliberately does
// not apply to one. Generated output is the other case: `.cursor/rules/*.mdc`
// is produced from `.claude/rules/` by rules_sync.mjs and byte-compared by
// `--check`, so it cannot carry a word its source does not have, and its source
// IS measured. Excluding it is not a hole; measuring it would double-count the
// corpus. This applies whatever the extension, which is exactly why it is
// separate -- writing `.cursor/rules/` into the list above would have silently
// re-excused a document by location.
const GENERATED_PREFIX = ['.cursor/rules/', '.claude/rules/', '.agents/skills/']

// AN ALLOWLIST OF DOCUMENT EXTENSIONS CANNOT BE COMPLETE, and three review
// rounds proved it one extension at a time: `.MD` and `.txt`, then `.rst`, then
// `.mdx/.adoc/.org/.text/.mdown/.mkd/.rest/.asciidoc`, then `.mdc` -- which is
// NINE real files in this tree. Each round closed the named ones and shipped a
// body claiming the rest were covered. The list that must be complete is
// therefore the other one.
//
// INVERTED. Any tracked path a policy file names is a document unless its
// extension says otherwise. `NOT_A_DOCUMENT` is bounded by what this repository
// actually contains -- `git ls-files | sed 's/.*\.//' | sort -u` -- so it is
// checkable, and an extension nobody thought of now defaults to REPORTED rather
// than to silent. The acceptance drives that default with an invented extension.
//
// Measured on the healthy tree: the inverted form reports 14 paths, TEN already
// in CORPUS_EXCLUDED or under CORPUS_EXCLUDED_PREFIX. The other four are
// `.cursor/rules/*.mdc` -- generated by rules_sync.mjs and byte-compared by
// `--check`, so they cannot carry prose their source does not have. One prefix
// entry below, and the whole inversion costs nothing.
const NOT_A_DOCUMENT = new Set([
  'gitattributes',
  'gitignore',
  'js',
  'json',
  'log',
  'mjs',
  'png',
  'py',
  'sh',
  'svg',
  'tsv',
  'yaml',
  'yml',
])

// THE BLOCKLIST NEEDS A FLOOR AS WELL AS A CEILING. `deadWeight` in the
// acceptance bounds NOT_A_DOCUMENT from ABOVE: no entry the tree does not
// have. The round-six review measured what that leaves open: adding
// `txt`, or `mdc`, to the set above reopened rounds three and five at rc=0 with
// all 45 pins green. That is because an extension the tree DOES have passes the only
// assertion guarding the list. So the extensions this branch has already
// established are documents are named once, and the acceptance refuses their
// appearance in the blocklist.
//
// THIS LIST DOES NOT HAVE TO BE COMPLETE, which is the whole reason it is not
// the allowlist rounds one to five kept failing to finish one extension at a
// time. An extension in NEITHER list still defaults to DOCUMENT -- the
// inversion is untouched. This floor only refuses writing a KNOWN document
// extension into the blocklist, so it can never be the thing that has to be
// exhaustive. Its members are exactly the extensions the earlier rounds closed:
// `.MD` and `.txt`, then `.rst`, then the eight-format widening, then `.mdc`.
const NEVER_NOT_A_DOCUMENT = [
  'md', 'mdc', 'markdown', 'mdown', 'mkd', 'txt', 'text',
  'rst', 'rest', 'mdx', 'adoc', 'asciidoc', 'org',
]

const PATH_RE = /[A-Za-z0-9_./-]+\.[A-Za-z0-9]+\b/g

// A DESTINATION WITH NO EXTENSION. Round four and round five both stated this as
// a limit and I twice guessed its cost wrong -- "every backticked word in the
// corpus" was the guess; the measurement is ONE. Three of the tree's extensionless
// files are data a policy sentence can name, and the corpus cites one of them:
//
//   extensionless data files             LICENSE, NOTICE, VERSION
//   cited by a policy file               VERSION, from brief-citations.md
//
// So the route closes for three names, bounded by the tree the same way
// NOT_A_DOCUMENT is, and the same dead-weight assertion covers both. A bare word
// only reaches this at all if it IS a tracked file, so ordinary prose cannot
// trip it: `docs` and `tests` are directories and fail the tracked lookup.
const BARE_RE = /(?<![A-Za-z0-9_./-])[A-Za-z0-9_/-]{2,}(?![A-Za-z0-9_./-])/g
const NOT_A_DOCUMENT_NAME = new Set(['LICENSE', 'NOTICE', 'VERSION'])

// A `.txt` in THIS tree is data -- the two claim files, `requirements-ci`, the
// round-2 and wave-5 dumps -- while `.txt` is a document format elsewhere. That
// is the one extension whose answer depends on WHERE it sits, which is why the
// exclusion is a directory prefix rather than another extension list, and why
// `.txt` is the only extension this predicate treats as location-dependent.
const ALWAYS_A_DOCUMENT = /\.(?!txt$)[A-Za-z0-9]+$/i

const corpusExcluded = (rel) =>
  CORPUS_EXCLUDED.has(rel) ||
  GENERATED_PREFIX.some((p) => rel.startsWith(p)) ||
  (!ALWAYS_A_DOCUMENT.test(rel) && CORPUS_EXCLUDED_PREFIX.some((p) => rel.startsWith(p) || rel.startsWith(canon(p))))

// THE ESCAPE THIS CLOSES. `corpus_tokens` sums the CAPPED files, so prose moved
// into a file that has no cap leaves the corpus and buys headroom in every cap
// at once. Measured: 40 lines of CLAUDE.md into a new `docs/POLICY-NOTES.md`
// freed 644 tokens across all four with zero deletion. Also, `coverage` misses it
// because `docs/` is not a policy directory. `.claude/rules/ratchet-budgets.md`
// asserts "only a deletion lowers it", and without this that sentence is false.
//
// The move has to stay REACHABLE to be worth making, so the corpus must name
// its destination. Any `.md` the corpus names, that is tracked and has no cap
// and is not excluded above, is that hole. Extracted
// so the acceptance can drive the SCAN, which is the half that had no
// witness: reverting `path.posix.normalize` here left every pin green while
// `./docs/NOTES.md` went unreported. `matchAll` builds its own regex from this
// one, so the shared `g` flag carries no `lastIndex` between calls -- driven in
// the acceptance rather than trusted, because a stateful global regex would
// silently skip every file after the first.
function namedDocMatches(text) {
  return [...text.matchAll(PATH_RE)]
    .map((m) => path.posix.normalize(m[0]))
    .filter((rel) => !NOT_A_DOCUMENT.has(rel.split('.').pop().toLowerCase()))
}

// The bare pass is a SEPARATE function with a separate contract, and keeping
// them apart is not tidiness. `namedDocMatches` returns candidates that are
// documents by extension, and the acceptance drives it with synthetic paths that
// are not tracked -- so it cannot filter on the tree. A bare token cannot be
// judged that way: every word in every policy file matches, and only
// `tracked.has` in the caller separates `VERSION` from `and`. Folding the two
// made `namedDocMatches` return ["see", "and", "and"], which its own over-fire
// assertion refused -- the assertion doing exactly what it was written for.
// CASE-FOLDED, and it has to be, because `resolveCited` folds. With the filter
// case-sensitive and the resolution not, the ordinary English words " version "
// and " notice' " in `brief-citations.md` prose resolved to the tracked files
// `VERSION` and `NOTICE` and were reported as uncapped documents. Those were two findings
// on a healthy tree, caught by the null control in the run that introduced them.
// The three files are data whatever case a sentence spells them in.
const notADocumentName = (n) => NOT_A_DOCUMENT_NAME.has(n.split('/').pop().toUpperCase())

function bareNameCandidates(text) {
  return [...text.matchAll(BARE_RE)].map((m) => m[0]).filter((n) => !notADocumentName(n))
}

// A CITATION BY BASENAME IS A CITATION, and reading it as anything else was the
// last way out of the corpus. `tracked.has` compares WHOLE PATHS, so
// `POLICY-NOTES.md` -- prose moved into `docs/POLICY-NOTES.md` and cited the way
// `CLAUDE.md` cites all thirty documents it indexes, the way this branch's own
// `brief-citations.md` calls a resolvable citation -- matched no tracked path
// and was dropped BEFORE any exclusion ran. Measured by the round-six review:
// the same prose reported rc=0 cited as `POLICY-NOTES.md` and rc=1 cited as
// `docs/POLICY-NOTES.md`, with 77 tokens leaving each of the five caps in
// silence. The extension axis was closed while this one stood open.
//
// CASE-INSENSITIVELY, for the same reason round four put `/i` on the extension
// test and round seven's review measured the half that was left. Here `namedDocMatches`
// lowercases an extension before judging it, so `POLICY-NOTES.MD` survives the
// scan. Then, resolved case-SENSITIVELY against `git ls-files` it matched
// nothing and was dropped. Measured: `docs/POLICY-NOTES.md` cited as
// `POLICY-NOTES.md` reported rc=1 and the same file cited as `POLICY-NOTES.MD`
// reported rc=0 with TOTAL 0. Folding decides which files COLLIDE; what a
// collision then resolves to is `resolveCited`'s business, and it resolves to
// all of them.
function lowerBaseMap(listing) {
  if (!listing._byBaseLower) {
    const m = new Map()
    for (const f of listing.set) {
      const b = path.posix.basename(f).toLowerCase()
      if (!m.has(b)) m.set(b, [])
      m.get(b).push(f)
    }
    listing._byBaseLower = m
  }
  return listing._byBaseLower
}

// AN AMBIGUOUS BASENAME RESOLVES TO ALL OF THEM, NOT TO NOTHING, and resolving
// it to nothing was a ONE-FILE escape rather than the two-file one the #615 body
// claimed. The second file never had to be planted: it is the policy file
// itself. Measured on that branch's head -- a new tracked `docs/X.md`, cited
// from `CLAUDE.md` by basename:
//
//   docs/COMMON.md        cited as `COMMON.md`        0 findings   ESCAPED
//   docs/fixer.md         cited as `fixer.md`         0            ESCAPED
//   docs/gate-scoping.md  cited as `gate-scoping.md`  0            ESCAPED
//   docs/Zednotes.md      cited as `Zednotes.md`      1            reported
//
// Any destination named after a capped policy file left every cap in silence.
//
// WHY IT COSTS NOTHING HERE AND NOT BEFORE. Driven this way on the base tree it
// reported seventeen extra findings, all `tools/audit/round2/**`: sixteen
// through the generic names `REPORT.md` and `BASELINE.md`, and a seventeenth --
// `round2/JUDGE.md` -- through `judge.md` and the case fold. Both counts are
// measured on `e4a388a`, the tree whose body wrote sixteen: an EXACT-CASE
// resolve-to-all reports 16 there, the FOLDED one 17, and the one finding
// between them is `round2/JUDGE.md`. So sixteen is the count from before the
// fold -- which `e4a388a` itself carries -- and not a number #616 moved. Those
// were never false positives -- they were frozen evidence documents that
// genuinely had no cap and no exclusion, and the honest fix was to classify
// them, which this commit does by deleting the tree. So the check is widened in
// the same change that removes its cost, and the caller's own filter does the
// rest. A candidate that is capped AND measured, or excluded, is dropped, so an
// ambiguous basename reports only the destination that is neither.
// ONE LOOKUP, NOT TWO. #616 gave the exact-case map precedence so a UNIQUE
// exact match would win over a folded collision. Resolving an ambiguous
// basename to ALL of its candidates makes that precedence dead. That is because the
// folded map is a superset of the exact one and the caller filters both the
// same way. Driven: with the exact branch emptied, every pin stayed green and
// the tree stayed at TOTAL 0 -- a branch with no witness left, which inside a
// check reads exactly like a property. Removed rather than pinned.
function resolveCited(token, listing) {
  if (listing.set.has(token)) return [token]
  return lowerBaseMap(listing).get(path.posix.basename(token).toLowerCase()) || []
}

// The SCAN AND ITS RESOLUTION, extracted so the acceptance can drive them with
// a SYNTHETIC listing. That seam is not tidiness either: with the resolution
// inlined in `unmeasuredNamedDocs`, the bare pass could be deleted at its call
// site with every pin still green. That is because `VERSION`, `LICENSE` and `NOTICE`
// are data, and no extensionless file the corpus cites is an uncapped document.
// So the bare route has NO true positive on a healthy tree and therefore no
// witness there. A synthetic listing supplies the one the tree cannot.
function citedTrackedPaths(text, listing) {
  const l = listing || trackedFiles()
  const out = []
  for (const m of [...namedDocMatches(text), ...bareNameCandidates(text)]) {
    for (const rel of resolveCited(m, l)) if (!out.includes(rel)) out.push(rel)
  }
  return out
}

function unmeasuredNamedDocs(budget) {
  const b = budget !== undefined ? budget : policyBudgets()
  if (!b) return []
  const capped = new Set(Object.keys(b.files || {}))
  // A cap is not enough, and reading it as enough was the escape: a cap on a
  // file outside POLICY_GLOBS is compared against nothing. Both, so the budget
  // still drives the check -- which is where its witness comes from -- while a
  // capped-but-unmeasured destination stays a finding.
  const measured = new Set(policyFiles())
  const listing = trackedFiles()
  const out = new Map()
  for (const src of policyFiles()) {
    const raw = read(src)
    if (raw == null) continue
    // Case-insensitive, and past `.md`. The scan saw only lowercase `.md`, so
    // `docs/NOTES.MD` and `docs/NOTES.txt` each carried the same prose out of
    // the corpus in silence -- measured by the #615 review at about 1189
    // tokens through either. Any extension NOT_A_DOCUMENT lacks: a destination that is not
    // a document is not this check's subject, and widening it to every
    // tracked extension would report data files a brief legitimately cites. `namedDocMatches`
    // normalised its matches and `resolveCited` resolves them
    // against `git ls-files`, which is normalised too -- a RAW `./docs/NOTES.md`
    // failed the tracked lookup and went unreported everywhere.
    for (const rel of citedTrackedPaths(raw, listing)) {
      if ((capped.has(rel) && measured.has(rel)) || corpusExcluded(rel)) continue
      if (!out.has(rel)) out.set(rel, src)
    }
  }
  return [...out].map(([rel, src]) => ({ rel, src }))
}

// A named doc with no cap is its OWN check, not another arm of `coverage`. Here
// `coverage` is driven by an injected file list in the acceptance, and folding a
// second property into it made that probe measure both and fail on the wrong one. One
// function, one property. Wired
// through a NAMED wrapper that ignores the loop's argument, exactly as
// `coverageOverTree` is. Wiring `checkNamedDocs` directly made `CORPUS_CHECKS`'
// `fn(all)` pass the FILE LIST as the budget: `b.files` was undefined, every
// named document read as uncapped, and the production run reported ten. That is
// attack G from #614 -- a wrapper forwarding the loop's argument -- reproduced
// in the same file hours after it was fixed. That is the clearest evidence I
// have for the root-cause seat's thesis: the model that writes the assertion
// also writes the proof, so the proof inherits the model's blind spot.
let namedDocsBudgetSource = () => undefined

function namedDocsOverTree() {
  return checkNamedDocs(namedDocsBudgetSource())
}

function checkNamedDocs(budget) {
  return unmeasuredNamedDocs(budget).map(({ rel, src }) => ({
    severity: 'error',
    check: 'named-docs',
    where: rel,
    message: `is named by ${src} but has no cap in ${BUDGET_FILE}, so prose moved into it leaves the corpus and buys headroom in every cap at once. Bring it under a POLICY_GLOBS pattern so a cap on it is actually compared, or exclude it with a reason in ${CORPUS_EXCLUDED_DATA}'s \`excluded\` -- not in this file's CORPUS_EXCLUDED, which a pull request's CI run grades with the base's copy of, so an entry only this branch writes there is never read (#2609, #2916). A cap alone does not do it: a cap on a file no glob matches is refused by checkOrphanCaps precisely because it measures nothing.`,
  }))
}

// ---------------------------------------------------------------------------
// citation-presence. THE OTHER DIRECTION OF A CITATION, and until this check it
// was a measured clean zero. `checkCitations` above asks whether a citation
// RESOLVES; `checkNamedDocs` asks whether a cited document is CLASSIFIED. Both
// read the citation that is in front of them, so both are silent about a
// citation that is no longer there. #1058 drove all four arms and published the
// table: with the ADR removed and the citation left, rc is non-zero; with the
// `CORPUS_EXCLUDED` line removed, rc is non-zero; with THE CITATION REMOVED and
// the ADR left, `TOTAL: 0 error(s)`. The comment on the 0010 entry above said so
// at the site -- "Nothing detects the citation being REMOVED again" -- and #1079
// counted the sentence three times before it was closed here.
//
// WHAT IS PINNED, and it is deliberately not "every citation in the corpus". A
// citation deleted along with the sentence that carried it is ordinary
// editing, and a check that refused it would refuse every deletion pass this
// corpus runs -- the caps exist to make seats delete. What is pinned is the
// much smaller set of citations that BOUGHT something: an entry in
// CORPUS_EXCLUDED under the rule the 0010 comment states, "the line is owed the
// moment a capped file names it". That exclusion is EARNED by the citation, and
// when the last citation goes the earning goes with it, leaving an unearned
// exclusion. That is what the `deadExcluded` pin already calls "a destination waiting
// to be used", the same defect one axis over. So the declaration is the pin, and
// an ADR that nobody cites needs no line here, exactly as it needs none there.
//
// ANY POLICY FILE SATISFIES IT, not the recorded one. The recorded citer is
// carried for the MESSAGE only: a citation moved from one policy file to
// another is a legitimate edit with the same content, and keying on the
// recorded file would report it as rot. Driven both ways in `assertAcceptance`,
// because a check keyed on the recorded citer passes every arm that does not
// move one.
const EXCLUDED_BECAUSE_CITED = new Map([
  // #1041's merge-method record. Its CORPUS_EXCLUDED line was paid because
  // `dev/governance/roles/orchestrator.md` cites it; that is the citation whose
  // disappearance nothing saw.
  ['docs/decisions/0010-merge-commits-on-main.md', 'tools/audit/briefs/orchestrator.md'],
  // The author-identity record. Its CORPUS_EXCLUDED line was paid for a
  // citation by `dev/governance/roles/fixer.md`; when the briefs came to say
  // "decision 0011" in prose the path went, and the line's comment went on
  // claiming two citers for weeks (PROC-3's review), because nothing read it.
  ['docs/decisions/0011-app-authored-identity.md', 'tools/audit/briefs/fixer.md'],
])

// Injectable for the reason `uncoveredPolicyFiles` states about itself: this
// check's property is FALSE on a healthy tree, so the tree gives it no witness
// and it would be deletable in silence. Pairs rather than a file list, so an
// arm can move a citation from one policy file to another without writing to
// the working tree.
let citationPresenceSource = () => undefined

function corpusCitationTexts() {
  return policyFiles().map((f) => [f, read(f) ?? ''])
}

function citationPresenceOverTree() {
  return checkCitationPresence(citationPresenceSource())
}

function checkCitationPresence(pairs) {
  const entries = pairs !== undefined ? pairs : corpusCitationTexts()
  const listing = trackedFiles()
  const cited = new Set()
  for (const [, raw] of entries) {
    for (const rel of citedTrackedPaths(raw, listing)) cited.add(rel)
  }
  const out = []
  // THE REMEDY IS DERIVED, NOT WRITTEN DOWN, because its last clause depends on
  // how many entries are left. "Delete both lines" is the whole remedy while a
  // second entry survives. On the LAST entry the same two deletions leave a
  // wired check over an empty map, which `policy_lint_mutants.mjs` refuses as
  // DELETABLE IN SILENCE. That turns `governance.yml`'s mutation step red for a seat
  // that followed the message literally. So the message carries the rest of the
  // withdrawal exactly when it is owed, and `assertAcceptance` refuses the
  // half-done state as well, so neither a seat that skips the message nor one
  // that skips the acceptance lands a vacuous check.
  const lastOne = EXCLUDED_BECAUSE_CITED.size === 1
  const retire = lastOne
    ? ` This is the LAST entry, so those two deletions RETIRE THE CLASS and are not the whole remedy: in the same commit also remove \`citationPresenceOverTree\` from \`CORPUS_CHECK_NAMES\` and from the \`CORPUS_CHECKS\` push, and the \`citation-presence\` rows from \`CHECKS\` and from \`NEVER_SUPPRESSED\`. A wired check over an empty map measures nothing, and \`policy_lint_mutants.mjs\` refuses it.`
    : ''
  for (const [rel, recorded] of EXCLUDED_BECAUSE_CITED) {
    if (cited.has(rel)) continue
    out.push({
      severity: 'error',
      check: 'citation-presence',
      where: rel,
      message: `no policy file cites it any more. Its CORPUS_EXCLUDED line in policy_lint.mjs was earned by the citation in ${recorded}, and an excluded document nobody cites is a destination waiting to be used -- prose moved into it leaves the corpus and buys headroom in every cap at once, with no diff to policy_lint.mjs for a reviewer to see. Restore the citation, or delete BOTH this entry and the exclusion line in the same commit.${retire} Any policy file satisfies this check, so a citation moved to another one is not a failure; ${recorded} is named here because it is where the line was paid, not because the check reads it.`,
    })
  }
  return out
}

// A cap recorded for a file no glob matches is compared against nothing, and
// its bytes are outside `corpus_tokens`. That made "give it a cap" (the
// remedy `checkNamedDocs` used to print) a way OUT of the corpus rather than
// into it. Measured on this branch, 40 lines moved from CLAUDE.md into a named,
// capped, tracked file bought 483 tokens of headroom in all five caps with zero
// deletion. And 1189 tokens of new prose written into it afterwards raised
// `corpus_tokens` by nothing. The branch had already used the door itself, on
// `.github/PULL_REQUEST_TEMPLATE.md`, whose recorded cap of 38 sat unenforced
// while the file measured 539 lines in the reviewer's probe.
//
// Found by the fix review of #615, not by this file's own acceptance: the
// escape ran through a remedy the check recommends, which no mutation of the
// check can reach.
const FIXTURE_CAP_PREFIX = '.claude/workflows/fixtures/'

let orphanCapBudgetSource = () => undefined

function orphanCapsOverTree() {
  return checkOrphanCaps(orphanCapBudgetSource())
}

// The live required-context set (#957), in the counts class: the derivation is
// an API away rather than a tree artifact, so it is fetched here (memoized in
// counts.mjs). Two things are policed against it -- the corpus's literals
// and the recorded-shape fixture. See counts.mjs for why a fetch failure is a
// printed skip and never a finding, and why the derivation reads the branch
// endpoint AND the ruleset objects.
//
// THE SITE LIST is the files that assert the merge boundary's state: the
// workflow comments, the plan of record, the decision records, the handover. It
// is a list and not a registry -- a file nobody lists here is unmeasured by
// this check. That is the same residual the corpus list above carries, and for the
// same reason: nothing inside a program can pin its own coverage.
const REQUIRED_CONTEXT_FIXTURE = '.claude/workflows/fixtures/required-contexts.json'
const REQUIRED_CONTEXT_SITE = /^(?:\.github\/workflows\/[A-Za-z0-9_.-]+\.yml|docs\/plan-[A-Za-z0-9-]+\.md|docs\/decisions\/[0-9]{4}-[A-Za-z0-9-]+\.md|docs\/HANDOVER\.md)$/

let requiredContextsSource = null
let requiredContextsFixtureSource = null
let requiredContextsSitesSource = null

function requiredContextsOverTree() {
  // The fixture FIRST, unconditionally: a missing or unparseable baseline is a
  // tree defect regardless of whether the API answered, and ordering the fetch
  // first would hide it behind the skip whenever both fail at once.
  const fixtureRaw = requiredContextsFixtureSource ? requiredContextsFixtureSource() : read(REQUIRED_CONTEXT_FIXTURE)
  if (fixtureRaw == null) {
    return [{
      severity: 'error',
      check: 'required-contexts',
      where: REQUIRED_CONTEXT_FIXTURE,
      message: 'is missing. The recorded shape of the required-context set is this check\'s baseline; deleting it deletes the comparison, and a check whose baseline vanished reading exactly like one that passed is the shape this refuses.',
    }]
  }
  let fixture = null
  try {
    fixture = JSON.parse(fixtureRaw)
  } catch {
    return [{
      severity: 'error',
      check: 'required-contexts',
      where: REQUIRED_CONTEXT_FIXTURE,
      message: 'does not parse. The recorded shape of the required-context set is this check\'s baseline; re-record it from the API (branch endpoint and ruleset objects, agreeing).',
    }]
  }
  const live = requiredContextsSource ? requiredContextsSource() : liveRequiredContexts()
  if (live == null) {
    // `policy-docs` is itself a required context: an unreachable or
    // rate-limited API must not block every merge. UNCHECKED, said out loud --
    // a check that skips without saying so reads exactly like one that passed.
    console.log(`  skip     required-contexts     the GitHub API is unreachable (${liveRequiredContextsWhy()}); the live required-context set is UNCHECKED this run, not confirmed`)
    return []
  }
  const sites = requiredContextsSitesSource ? requiredContextsSitesSource() : trackedFiles().list.filter((f) => REQUIRED_CONTEXT_SITE.test(f)).sort()
  return [
    ...requiredContextsDrift(REQUIRED_CONTEXT_FIXTURE, fixture, live),
    ...sites.flatMap((rel) => checkRequiredContexts(rel, read(rel), live)),
  ]
}


function checkOrphanCaps(budget) {
  const b = budget !== undefined ? budget : policyBudgets()
  if (!b) return []
  // Against the TREE's policy files, never against a caller's list: the
  // acceptance drives `checkBudgets` with the rot fixtures, and comparing the
  // recorded caps against that list would report all 33 real files as orphans.
  const measured = new Set(policyFiles())
  // Both per-file tables: a deletion that drops a file's line cap and keeps
  // its token cap leaves the second measuring nothing just the same.
  return ['files', 'files_tokens'].flatMap((table) => Object.keys(b[table] ?? {})
    // A rot fixture is an input to the acceptance and never a member of the
    // corpus; `budgets.md` is capped at 1 so the fixture drive can produce an
    // "exceeds its cap" finding at all. Exempting the directory is what keeps
    // this check from refusing the harness that pins it.
    .filter((k) => !measured.has(k) && !k.startsWith(FIXTURE_CAP_PREFIX))
    .map((k) => ({
      severity: 'error',
      check: 'budgets',
      where: k,
      message: `has a cap in ${BUDGET_FILE}'s ${table} but is matched by no POLICY_GLOBS pattern, so the cap is compared against nothing and the file's bytes are outside corpus_tokens. Add a glob, or delete the cap -- a cap that measures nothing reads exactly like one that holds.`,
    })))
}

function checkCoverage(files = null) {
  return uncoveredPolicyFiles(files).map((f) => ({
    severity: 'error',
    check: 'coverage',
    where: f,
    message: `sits in a policy directory and matches no POLICY_GLOBS pattern, so no check in this file has ever read it. Widen the glob, or exclude it deliberately.`,
  }))
}

function policyFiles() {
  const { list } = trackedFiles()
  return list.filter((f) => POLICY_GLOBS.some((re) => re.test(f))).sort()
}

// ---------------------------------------------------------------------------
// RULE BINDING. Which paths load which rule, derived from the tree.
//
// WHY THIS EXISTS. `.claude/rules/*.md` reaches a seat only when the harness
// loads it, and the harness loads it when the seat reads a file matching one of
// its `paths:` globs -- CLAUDE.md, "The project policies, loaded when they
// bind". Nothing measured that. Four `## Friction` entries across #1058, #1061
// and #1062 made one complaint in different words, and #1062's names it
// outright: "no instrument answers `is rule X loaded on path Y`". The binding
// model itself was already load-bearing before this check -- `roleTokens`
// charges a role for exactly the rules whose globs match what it opens -- so
// the model was being trusted for a budget while never being audited.
//
// It reuses `rulePaths` and `globToRe` rather than parsing frontmatter again:
// a second implementation of the binding would measure a binding nothing loads.
//
// WHAT IT CANNOT ANSWER, stated rather than implied. It measures BINDING and
// nothing else. It does not measure whether a rule's sentences are unique
// (`checkDuplicates` is the only instrument on that, over 12-grams). Nor does it measure whether a
// bound rule is read, obeyed, or even relevant to the file that loads it, or
// whether the RIGHT rule binds a path -- only that at least one does. The gap
// that remains after this check is a capped file bound by some rule while the
// rule that governs its subject is not among them. Deciding that needs a
// rule-to-subject mapping no artifact in this tree carries, and inventing one
// here would be a hand-kept list, which is the shape this check exists to
// replace. Named so the next seat does not read a green run as more than it is.
//
// OVER-BREADTH IS REPORTED AND NOT REFUSED. `--rule-binding` prints each rule's
// share of the tracked tree, because a glob that loads on nearly every change
// spends a seat's context on every change. No cap is applied: the honest
// threshold between "governs a large surface" and "over-broad" is a judgement,
// and a number chosen here would be one seat's opinion enforced on every later
// one. A report a seat reads is what that is worth; a gate check is not.
let ruleBindingSource = () => null
// The rule every carry destination must bind, and what is not a destination:
// a frozen roster or carry under dev/archive/, or a linter's own fixture.
const CARRY_RULE = '.claude/rules/finding-propagation.md'
const CARRY_HOME_EXCLUDE = /^(dev\/archive\/|tools\/policy\/fixtures\/)/

function ruleBindingOverTree() {
  return checkRuleBinding(ruleBindingSource())
}

// The model, so the acceptance can drive the check against a synthetic tree
// without touching the real one. `null` -- and anything else `??` discards --
// means the tracked tree, on the same terms as `coverageFileSource`.
function liveRuleBinding() {
  const corpus = policyFiles()
  return {
    tracked: trackedFiles().list,
    corpus,
    rules: corpus.filter((f) => RULE_FILE.test(f)).map((f) => ({ file: f, globs: rulePaths(f) })),
  }
}

function checkRuleBinding(model = null) {
  const { tracked, corpus, rules } = model ?? liveRuleBinding()
  const findings = []
  const bound = new Map(corpus.map((f) => [f, []]))
  for (const rule of rules) {
    // `rulePaths` returns null for a missing frontmatter block and an empty
    // list for a frontmatter with no `paths:` key. These
    // are one defect here: either way the harness has no path on which to load the rule, so
    // it is loaded in every session instead and charged to `always_loaded_tokens`. An
    // unscoped rule is not refused because it is large; it is refused because the
    // question this check answers has no answer for it.
    if (!rule.globs || !rule.globs.length) {
      findings.push({
        severity: 'error',
        check: 'rule-binding',
        where: rule.file,
        message: `declares no \`paths:\` globs, so no path loads it: the harness charges it to every session instead, which is what \`always_loaded_tokens\` caps. Give it the paths it governs, or move the prose into CLAUDE.md, which is the artifact that is meant to be always loaded.`,
      })
      continue
    }
    // `tracked` is spelt at the old path (`canon`). A glob of the new path
    // matches the file `locate` reads, which is where the harness opens it.
    const boundNames = tracked.flatMap((f) => [f, locate(f)])
    for (const g of rule.globs) {
      const re = globToRe(g)
      if (boundNames.some((f) => re.test(f))) continue
      findings.push({
        severity: 'error',
        check: 'rule-binding',
        where: rule.file,
        message: `has \`paths:\` glob "${g}", which matches no tracked file, so that entry loads the rule for nobody. Either the path was renamed or deleted under it, or the glob never matched; point it at what it governs, or delete it.`,
      })
    }
    for (const f of corpus) {
      if (rule.globs.some((g) => globToRe(g).test(f))) bound.get(f).push(rule.file)
    }
  }
  // CARRY HOMES. finding-propagation says what a carry must hold and where it
  // goes, so a seat editing a carry destination must load it. Every tracked
  // roster or carry file outside the archive and the linters' fixtures is a live
  // destination, whichever directory holds it: web-fix-wave's `groupsFile` under
  // `.claude/workflows/`, the round's roster under `dev/programme/rosters/`
  // (roster_lib.py), a carry under `dev/programme/carries/`. Derived from the
  // tree, not from the rule's own globs, because #2408's first head dropped
  // `.claude/workflows/*.json` while `wave-3l-groups.json` was still live there
  // and every other arm stayed green: a glob that still matches something is
  // not a dead glob.
  const carryRule = rules.find((r) => r.file === CARRY_RULE)
  // At the path `locate` reads, where the harness opens the file: a glob that
  // matches only a moved file's old spelling loads the rule for nobody.
  for (const real of tracked.map((f) => locate(f))) {
    const base = path.posix.basename(real)
    if (!ROSTER_FILE_RE.test(base) && !CARRY_FILE_RE.test(base)) continue
    if (CARRY_HOME_EXCLUDE.test(real)) continue
    if (carryRule?.globs?.some((g) => globToRe(g).test(real))) continue
    findings.push({
      severity: 'error',
      check: 'rule-binding',
      where: real,
      message: `is a live carry destination that \`${CARRY_RULE}\` does not bind: a seat editing it never loads the rule that says what a carry holds. Add its directory to that rule's \`paths:\` (canon under dev/governance/rules/, then rules_sync.mjs), or archive it under dev/archive/.`,
    })
  }
  // The corpus, not the tree: these are the files that already have a cap and a
  // seat-facing purpose, so a capped policy file no rule binds is a file whose
  // editor is told nothing at the moment they edit it. Against the whole tree
  // this would report nine hundred source files and mean nothing.
  for (const [f, rs] of bound) {
    if (rs.length) continue
    findings.push({
      severity: 'error',
      check: 'rule-binding',
      where: f,
      message: `is a measured policy file that no \`.claude/rules/*.md\` binds: editing it loads no project rule, so the caps and conventions that govern it reach the seat only if it opens CLAUDE.md's index by hand. Add it to the \`paths:\` of the rule that governs it.`,
    })
  }
  return findings
}

// The report half. The checks above refuse three shapes; this prints the whole
// matrix, which is the thing #1062 asked for and which no failure can be
// written for: "which paths load rule X" has an answer on a healthy tree too.
function cmdRuleBinding() {
  const { tracked, corpus, rules } = liveRuleBinding()
  console.log(`rule bindings, derived from \`git ls-files\` (${tracked.length} tracked file(s), ${corpus.length} in the measured policy corpus)\n`)
  for (const rule of rules.slice().sort((a, b) => a.file.localeCompare(b.file))) {
    const globs = rule.globs ?? []
    const all = new Set()
    console.log(rule.file.replace(/^\.claude\/rules\//, ''))
    if (!globs.length) console.log('    (no paths: globs -- loaded in every session)')
    for (const g of globs) {
      const re = globToRe(g)
      const hits = tracked.filter((f) => re.test(f))
      hits.forEach((f) => all.add(f))
      console.log(`    ${g.padEnd(42)} ${String(hits.length).padStart(4)} tracked${hits.length <= 3 && hits.length ? `  ${hits.join(', ')}` : ''}`)
    }
    const inCorpus = corpus.filter((f) => all.has(f))
    console.log(`    => ${all.size} tracked file(s), ${(100 * all.size / tracked.length).toFixed(1)}% of the tree; ${inCorpus.length} of them policy`)
  }
  console.log('\npolicy corpus file -> the rules a seat loads when it edits that file\n')
  for (const f of corpus) {
    const rs = rules.filter((r) => (r.globs ?? []).some((g) => globToRe(g).test(f))).map((r) => path.posix.basename(r.file))
    console.log(`  ${rs.length ? ' ' : '!'} ${f.padEnd(44)} ${rs.join(', ') || '(none)'}`)
  }
  console.log('\nThis measures BINDING only: that a rule is loaded on a path, never that its sentences are unique, that it is read, or that the rule which governs a file\'s subject is among the ones bound to it. The share column is reported and not capped; no threshold is applied.')
}


// ---------------------------------------------------------------------------
// no-gh. The seats run in a container with no `gh` binary; web-fragments.md
// carries the MCP mapping and is the one place the string may appear.

const GH_RE = /\bgh\s+(pr|issue|run|api|release|secret|workflow)\b/g
const GH_ALLOWED = /^\.claude\/workflows\/web-fragments\.md$/

// AND ONE COMMAND IS REFUSED EVERYWHERE, the mapping table included, because it
// answers a different question from the one it is offered for. `gh pr checks`
// prints the LATEST run per check, so a check that failed and then succeeded
// reads as never-red. The pull request #625 merged with a `pr-contract` failure at its head and
// a body saying `## Red checks: none`. The body was not lying about what its
// author saw. A seat writing that section must read
// `/repos/<owner>/<repo>/commits/<sha>/check-runs`, which returns every run. The
// mapping table is not exempt: it is where a seat with no `gh` binary looks
// up what to run, so an exemption there is the hole rather than an escape from
// it.
const GH_LOSSY = /\bgh\s+pr\s+checks\b/g

function checkNoGh(rel, text) {
  const out = []
  text.split('\n').forEach((line, i) => {
    GH_LOSSY.lastIndex = 0
    if (GH_LOSSY.test(line)) {
      out.push({
        severity: 'error',
        check: 'no-gh',
        where: `${rel}:${i + 1}`,
        message: 'names `gh pr checks`, which prints only the LATEST run per check, so a check that failed and then succeeded reads as never-red. Read /repos/<owner>/<repo>/commits/<sha>/check-runs, which returns every run.',
      })
    }
  })
  if (GH_ALLOWED.test(rel)) return out
  text.split('\n').forEach((line, i) => {
    GH_RE.lastIndex = 0
    let m
    while ((m = GH_RE.exec(line))) {
      out.push({
        severity: 'error',
        check: 'no-gh',
        where: `${rel}:${i + 1}`,
        message: `names \`gh ${m[1]}\`; no gh binary exists in the seat environment. Use the MCP mapping in .claude/workflows/web-fragments.md.`,
      })
    }
  })
  return out
}

// ---------------------------------------------------------------------------
// citations. Paths, path:line and named symbols, resolved with brief_lint's
// own resolvers so there is one implementation of "does this resolve".

const CODEFENCE = /^\s*(?:```|~~~)/
// A markdown indented code block. Every fenced-or-indented block in this corpus
// is a command, and a command's arguments are not citations: fixer.md's own
// `cat "$D/scope.txt"` is a shell variable, not a path that should resolve.
const INDENTED_CODE = /^ {4,}\S/

function checkCitations(rel, text) {
  const out = []
  const lines = text.split('\n')
  const refs = tagRefsIn(text)
  const atSomeRef = (fn) => refs.some((r) => fn(r))
  const prose = []
  let inFence = false
  lines.forEach((line, i) => {
    if (CODEFENCE.test(line)) {
      inFence = !inFence
      return
    }
    if (inFence || INDENTED_CODE.test(line)) return
    prose.push(line)
    const where = `${rel}:${i + 1}`

    // path:line and path:start-end. A line number is the citation form most
    // likely to rot without the path rotting: brief-citations.mdc's own GOOD
    // example had drifted 1,577 lines by the time this audit measured it.
    const pathLineSpans = []
    const pathLines = []
    for (const re of [PATHLINE_RE, MDC_PATHLINE_RE]) {
      re.lastIndex = 0
      let hit
      while ((hit = re.exec(line))) {
        pathLineSpans.push([hit.index, hit.index + hit[0].length])
        pathLines.push(hit)
      }
    }
    for (const pl of pathLines) {
      const tok = pl.groups.pth
      if (NEGATION_RE.test(line.slice(0, pl.index))) continue
      const resolved = resolvePathToken(tok)
      if (!resolved) {
        if (atSomeRef((r) => pathAtRef(r, tok))) continue
        out.push({
          severity: 'error',
          check: 'citations',
          where,
          message: `path \`${tok}\`: not in the tree, and no tag SHA is cited alongside it`,
        })
        continue
      }
      // A bare basename can name several files (`README.md` names four here),
      // and resolvePathToken hands back whichever the listing yielded. Measuring
      // the line number against that one is arbitrary: it invents a failure when
      // the cited file is the longer sibling. So the citation is out of range
      // only when it is out of range for EVERY candidate -- which keeps the
      // check on ambiguous names instead of dropping it.
      const cands = candidatesFor(tok)
      const lengths = cands
        .map((c) => fileLines(c))
        .filter(Boolean)
        .map((b) => Math.max(1, b.length - (b[b.length - 1] === '' ? 1 : 0)))
      if (!lengths.length) continue
      const last = Math.max(...lengths)
      const want = Number(pl.groups.end || pl.groups.start)
      if (want > last) {
        out.push({
          severity: 'error',
          check: 'citations',
          where,
          message: `line citation \`${tok}:${pl.groups.start}${pl.groups.end ? '-' + pl.groups.end : ''}\` runs past ${cands.length > 1 ? `every file named ${path.posix.basename(tok)}, the longest of which has` : `${resolved}, which has`} ${last} lines. Cite a quoted phrase or a symbol; a line number rots on the next edit.`,
        })
      }
    }
    const inPathLine = (idx) => pathLineSpans.some(([a, b]) => idx >= a && idx < b)

    // Plain path tokens, plus `.mdc` -- brief_lint's extension list has no
    // `mdc` because a wave roster never cites one, and half of THIS corpus's
    // citations are `.cursor/rules/*.mdc`.
    for (const re of [PATH_TOKEN_RE, MDC_PATH_RE]) {
      re.lastIndex = 0
      let m
      while ((m = re.exec(line))) {
        const tok = m[0]
        if (inPathLine(m.index)) continue
        if (NEGATION_RE.test(line.slice(0, m.index))) continue
        if (tok === path.posix.basename(rel) || tok === rel) continue
        // `mock.patch`, `foo.out`: a bare word.word with an ambiguous extension
        // is a dotted symbol (module.attr), which the symbol pass already covers.
        if (!tok.includes('/') && /\.(patch|out|txt)$/.test(tok)) continue
        // A glob (`wave-*-groups.json`) leaves a fragment after the star. The
        // pattern is the citation; the fragment never resolves and never should.
        if (/[*?][A-Za-z0-9_.-]{0,12}$/.test(line.slice(0, m.index))) continue
        if (resolvePathToken(tok)) continue
        if (atSomeRef((r) => pathAtRef(r, tok))) continue
        out.push({
          severity: 'error',
          check: 'citations',
          where,
          message: `path \`${tok}\`: not in the tree, and no tag SHA is cited alongside it`,
        })
      }
    }

    METRIC_LITERAL_RE.lastIndex = 0
    const isExample = /\b(?:always an error|# ?BAD|EXAMPLE BAD)\b/i.test(line)
    let m
    while ((m = METRIC_LITERAL_RE.exec(line))) {
      if (!resolveMetricName(m[1])) continue
      if (isExample) continue
      out.push({
        severity: 'error',
        check: 'citations',
        where,
        message: `metric literal \`${m[0].trim()}\`: a budget value is always re-measured at the seat's merge base, never quoted`,
      })
    }
  })

  // The MCP mapping table names tools that live outside this repository; that
  // is its whole job, so the symbol pass would report every row.
  if (GH_ALLOWED.test(rel)) return out

  // Named symbols: backticked identifiers that look like code. Reported once
  // per file per symbol, because a contract repeats its own nouns.
  const seen = new Set()
  // Prose only. Reading the whole file meant a shell variable inside a fenced
  // command was a "symbol", while the path pass in the same function skipped
  // exactly those lines -- two passes over one file disagreeing about what
  // counts as text.
  const backticked = prose.join('\n').match(/`[^`\n]{2,60}`/g) || []
  for (const b of backticked) {
    const inner = b.slice(1, -1)
    if (/[\s/]/.test(inner)) continue
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(inner)) continue
    if (!symbolCandidates(inner).length) continue
    if (seen.has(inner)) continue
    seen.add(inner)
    // symbolInTree greps the whole tracked tree, and the file being linted IS
    // tracked. So a symbol invented in a policy file resolved against its own
    // citation. brief_lint is immune only because rosters live under the
    // `.claude/` prefix its exclude list already carries.
    if (symbolElsewhere(inner, rel)) continue
    if (atSomeRef((r) => symbolAtRef(r, inner))) continue
    out.push({
      severity: 'error',
      check: 'citations',
      where: rel,
      message: `symbol \`${inner}\`: not found in the tracked tree, and no tag SHA is cited in this file`,
    })
  }
  // Quoted output lines (I5, round 9): a backticked `TAG: text` span claims a
  // tool prints that line. The symbol pass above skips every span holding a
  // space, so a misquoted mode line passed it; it is resolved here against the
  // tracked sources, a `<placeholder>` or a number standing for an interpolation.
  for (const b of backticked) {
    const inner = b.slice(1, -1)
    if (!QUOTED_LINE_RE.test(inner) || seen.has(inner)) continue
    seen.add(inner)
    if (printedPattern(inner).test(printerSource())) continue
    out.push({
      severity: 'error',
      check: 'citations',
      where: rel,
      message: `quoted line \`${inner}\`: no tracked tool prints it -- quote the line the tool prints, placeholders as <name>`,
    })
  }
  return out
}

const QUOTED_LINE_RE = /^[A-Z][A-Z-]+(?: [A-Z-]+)*: \S/
let _printerSource = null
function printerSource() {
  if (_printerSource == null) {
    const policy = new Set(policyFiles())
    _printerSource = canonList(git(['ls-files', '--', '*.py', '*.mjs', '*.js', '*.sh', ':!tools/audit/round*', ':!dev/audit/rounds', ':!.cursor']).split('\n'))
      .filter((f) => f && !policy.has(f) && !f.startsWith('.claude/workflows/fixtures/') && !f.startsWith('tools/audit/round') && !f.startsWith('dev/audit/rounds/'))
      .map((f) => read(f) ?? '').join('\n')
  }
  return _printerSource
}
function printedPattern(span) {
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  return new RegExp(span.split(/(<[^>]+>|\d+)/).filter(Boolean).map((part) =>
    /^(<[^>]+>|\d+)$/.test(part) ? '(?:\\{[^}]*\\}|\\$\\{[^}]*\\}|%\\w|\\S+?)' : part.split(' ').map(esc).join('\\s+')).join(''))
}

// ---------------------------------------------------------------------------
// budgets. One-sided caps: a policy file may shrink freely, never grow past
// its cap. Deliberately NOT the two-sided ratchet tests/structure.py uses --
// an "improved and not yet recorded" refusal on prose would punish deletion,
// which is the behaviour this audit wants.

const BUDGET_FILE = 'dev/governance/config/policy_budgets.json'

function policyBudgets() {
  const raw = read(BUDGET_FILE)
  return raw ? JSON.parse(raw) : null
}

function countLines(raw) {
  if (raw === '') return 0
  const n = (raw.match(/\n/g) || []).length
  return raw.endsWith('\n') ? n : n + 1
}

function sizes(files) {
  const rows = []
  for (const f of files) {
    const raw = read(f)
    if (raw == null) continue
    // `split('\n').length` counts the empty string after a file's final
    // newline, so every cap read one line higher than `wc -l` on the same file. A
    // seat that cuts until `wc -l` matches its cap was still refused, and the
    // error named a number no local command produced. It was reported on #612 by a
    // reviewer who noticed the control print 320 where `wc -l` said 319. Count
    // what `wc -l` counts: newline-terminated lines, plus a trailing partial.
    rows.push({ file: f, lines: countLines(raw), bytes: Buffer.byteLength(raw), always: isAlwaysLoaded(f) })
  }
  return rows
}

// `budget` is injectable for ONE reason: the acceptance. Every comparison below
// is against the recorded caps, and on a healthy corpus every comparison is
// FALSE. So none of them has a witness, and each was independently deletable
// in silence. For example, `if (b.corpus_tokens != null && corpusTokens > b.corpus_tokens)`
// turned into `if (false)` left TOTAL 0, FIXTURE ok and exit 0. So did the same
// edit to the floor and the per-role loop. A rot fixture cannot reach them either,
// because the caps are recorded per real file. Driving the real function with a
// deliberately impossible budget is what gives each comparison a witness. The
// working band, and why only the five aggregates get one. A cap re-recorded
// to the measured value every time leaves zero headroom, so the NEXT pull
// request is refused by whatever it adds. The refusal is not about that
// pull request's prose, it is about the previous seat's arithmetic. Measured on
// this corpus: twenty consecutive commits at exactly zero corpus headroom, and
// zero headroom refused no accretion over that window. What it did produce is a
// confiscation edit. That is a one-line change to `corpus_tokens` with no corpus file
// in the commit at all. There is also a two-branch collision where main and a branch
// re-record the same line over different bases, where neither number is right after
// the merge and the deltas do not add (#1122).
//
// So the five aggregate caps are compared against `cap + band`. The recorded
// cap stays the honest LAST MEASUREMENT, which is what makes a re-record
// meaningful; the band is the room a seat works in without touching it. The
// ratchet still bites, one band later, and that is the property the null
// control pins: a brief-sized addition is still refused.
//
// The per-file caps deliberately get NO band. They are a per-document ratchet a
// seat pays one document at a time, the payment is small and local, and a band
// there would buy silent growth in every one of 39 files at once.
//
// Absent or malformed, the band is 0 and every comparison is what it was. Not
// `Number(_band)`: that coerced "1e12", " 1e12", [1e12] and "0x1000000" into a
// band that lifted every aggregate cap with rc 0 (#1595's review). The band is
// a cap like the rest, so it passes capProblem or it is 0 -- and checkBudgets
// refuses a present, malformed one as a finding rather than reading it as 0.
function bandOf(b) {
  const v = b ? b._band : undefined
  return capProblem(v) === null && v > 0 ? v : 0
}

// The recorded-number barrier: the JS half of tests/structure.py's
// cap_problem (#1583's review). JSON.parse refuses a NaN literal but reads
// 1e999 as Infinity, and every comparison below coerces. So `lines > 'abc'` is
// `lines > NaN`, which is false. So is `lines > {}`; `true` is 1; and an aggregate
// that was null or absent was skipped by its `!= null` guard. Each was an
// unlimited raise. A cap is a whole, finite, non-negative number or it is
// refused, before anything is compared against it.
function capProblem(value) {
  if (value === undefined) return 'is absent, so the comparison it guards would be skipped'
  if (typeof value !== 'number') return `is ${value === null ? 'null' : Array.isArray(value) ? 'an array' : `a ${typeof value}`} (${JSON.stringify(value)}), not a number`
  if (!Number.isFinite(value)) return `is ${value}: nothing exceeds Infinity and every comparison against NaN is false, so this cap would be an unlimited raise`
  if (!Number.isInteger(value)) return `is ${value}, not a whole number`
  // Parity with cap_problem's 2**53 bound: past it a JSON integer is no longer
  // the number written, so a comparison with a measurement means nothing.
  if (!Number.isSafeInteger(value)) return `is ${value}, past the largest integer a double holds exactly`
  if (value < 0) return `is ${value}, below zero`
  return null
}

function checkBudgets(files, budget) {
  const b = budget !== undefined ? budget : policyBudgets()
  if (!b) return []
  const out = []
  // Refuses a malformed cap as a finding at `where` and says whether it did,
  // so the comparison it would have made is skipped rather than coerced.
  const refused = (where, key, value) => {
    const p = capProblem(value)
    if (p) out.push({ severity: 'error', check: 'budgets', where, message: `${key} in ${BUDGET_FILE} ${p}. Restore the recorded value; a cap is refused rather than compared unless it is a whole, finite, non-negative number.` })
    return !!p
  }
  if (b._band !== undefined) refused('(working band)', '_band', b._band)
  const band = bandOf(b)
  const ceiling = (cap) => cap + band
  // What the seat is told it exceeded: the ceiling it actually hit, and the two
  // numbers it is made of, so nobody reads a stale-looking cap as the refusal.
  const capPhrase = (cap) => (band ? `${ceiling(cap)} (the recorded ${cap} plus the working band of ${band})` : `${cap}`)
  const rows = sizes(files)
  const tokenCaps = b.files_tokens !== null && typeof b.files_tokens === 'object' && !Array.isArray(b.files_tokens) ? b.files_tokens : null
  if (tokenCaps == null) out.push({ severity: 'error', check: 'budgets', where: '(per-file token caps)', message: `files_tokens in ${BUDGET_FILE} is ${JSON.stringify(b.files_tokens)}: with no table, no file's size is compared, only its line count.` })
  for (const r of rows) {
    const cap = b.files[r.file]
    if (cap == null) {
      out.push({
        severity: 'error',
        check: 'budgets',
        where: r.file,
        message: `no line cap recorded in ${BUDGET_FILE}. A new policy file is classified deliberately or not at all.`,
      })
      continue
    }
    if (refused(r.file, `files["${r.file}"]`, cap)) continue
    if (r.lines > cap) {
      out.push({
        severity: 'error',
        check: 'budgets',
        where: r.file,
        message: `${r.lines} lines exceeds its cap of ${cap}. Cut, or state the case for a higher cap in the pull request body.`,
      })
    }
    // The size beside the line count (D11-s2-01, class I3). A line cap alone
    // let a file grow in prose at a constant line count -- 600 bytes joined
    // onto an existing line stayed green in all 7 files the finder grew. Compared
    // exactly, like the line cap, and in the unit the aggregates use.
    if (tokenCaps == null) continue
    const tcap = tokenCaps[r.file]
    if (tcap === undefined) {
      out.push({ severity: 'error', check: 'budgets', where: r.file, message: `no token cap recorded in ${BUDGET_FILE}'s files_tokens. A capped file carries both caps, or its prose can grow at a constant line count.` })
    } else if (!refused(r.file, `files_tokens["${r.file}"]`, tcap) && Math.round(r.bytes / 4) > tcap) {
      out.push({
        severity: 'error',
        check: 'budgets',
        where: r.file,
        message: `about ${Math.round(r.bytes / 4)} tokens across its lines exceeds its cap of ${tcap} tokens (files_tokens). Cut, or state the case for a higher cap in the pull request body.`,
      })
    }
  }
  const alwaysTokens = rows.filter((r) => r.always).reduce((n, r) => n + Math.round(r.bytes / 4), 0)
  if (!refused('(always-loaded set)', 'always_loaded_tokens', b.always_loaded_tokens) && alwaysTokens > ceiling(b.always_loaded_tokens)) {
    out.push({
      severity: 'error',
      check: 'budgets',
      where: '(always-loaded set)',
      message: `about ${alwaysTokens} tokens exceeds the cap of ${capPhrase(b.always_loaded_tokens)}. Every seat pays this before its first productive read.`,
    })
  }

  // The floor is not the cost. `always_loaded_tokens` measures a session that
  // opens nothing, so moving prose out of `CLAUDE.md` into a `paths:`-scoped
  // rule lowers it without deleting a line. Measured across the index split,
  // the floor fell 6800 -> 3198 while the corpus moved 57398 -> 57325, a 53%
  // drop against 0.13% of actual deletion. Recording that drop as the ratchet
  // would hand a later pull request headroom nobody earned, and would price a
  // scoped rule at zero however far it grew. Two more one-sided caps close it:
  // the corpus, which a move does not change, and the per-role load, which is
  // what a seat that opens a file actually pays.
  const corpusTokens = rows.reduce((n, r) => n + Math.round(r.bytes / 4), 0)
  if (!refused('(whole corpus)', 'corpus_tokens', b.corpus_tokens) && corpusTokens > ceiling(b.corpus_tokens)) {
    out.push({
      severity: 'error',
      check: 'budgets',
      where: '(whole corpus)',
      message: `about ${corpusTokens} tokens exceeds the cap of ${capPhrase(b.corpus_tokens)}. Moving prose between policy files does not change this number, which is why it is here: cut it, or raise the cap in the diff a reviewer reads.`,
    })
  }

  if (b.roles === null || typeof b.roles !== 'object' || !Object.keys(b.roles).length) {
    out.push({ severity: 'error', check: 'budgets', where: '(role table)', message: `roles in ${BUDGET_FILE} is ${JSON.stringify(b.roles)}: with no role recorded, no per-role cap is compared at all.` })
  }
  for (const [role, spec] of Object.entries(b.roles || {})) {
    if (refused(`(role ${role})`, `roles.${role}.cap`, spec && spec.cap)) continue
    // `roleTokens` matches globs against the spelling, not where `locate`
    // resolves it, so a sample path the tree no longer has keeps charging the
    // rules of its old home and none of the file that replaced it. A move must
    // re-point the sample, and `read` would follow the move and pass it.
    const gone = (spec.opens || []).filter((o) => locate(o) !== o || !fs.existsSync(path.join(ROOT, o)))
    if (gone.length) {
      out.push({ severity: 'error', check: 'budgets', where: `(role ${role})`, message: `opens ${gone.map((o) => (locate(o) !== o ? `${o} (moved to ${locate(o)})` : o)).join(', ')}, absent from the tree: re-point each to the file that now serves that surface, or drop it.` })
    }
    const t = roleTokens(rows, spec.opens)
    if (t > ceiling(spec.cap)) {
      out.push({
        severity: 'error',
        check: 'budgets',
        where: `(role ${role})`,
        message: `about ${t} tokens exceeds the cap of ${capPhrase(spec.cap)}. This is what the seat loads once it opens ${spec.opens.join(', ')} -- the floor in always_loaded_tokens is what it pays before that.`,
      })
    }
  }
  return out
}

// A rule's `paths:` globs decide when the harness loads it, so a role's real
// load is the floor plus every rule whose globs match a file that role opens. `opens`
// is a representative file per surface, not an exhaustive list: the cap
// is a ratchet on a fixed sample, and changing the sample is a visible edit to
// the budget file rather than a silent re-measurement.
function globToRe(g) {
  const re = g
    .replace(/[.+^${}()|[\]\\]/g, '\\$&')
    .replace(/\*\*\//g, '\u0000')
    .replace(/\*\*/g, '\u0000')
    .replace(/\*/g, '[^/]*')
    .replace(/\?/g, '[^/]')
    .replace(/\u0000/g, '.*')
  return new RegExp('^' + re + '$')
}

// D11-s1-71: `rules_sync.mjs` kept its OWN paths-extraction regex,
// `/^\s*-\s*"([^"]+)"\s*$/gm` run over the whole frontmatter block rather than
// under the `paths:` key. So it disagreed with the reader below on two of
// the six legal shapes the sweep drove. One is a trailing `# comment` on a path line
// (its `\s*$` anchor rejects the line. The block-scoped reader here does not
// care). The other is a list item under a DIFFERENT frontmatter key preceding `paths:`
// (its whole-frontmatter scan picks the item up as if it were a path; this
// reader looks only inside the block that follows `paths:\n`). One implemen-
// tation, exported, is what `tests/README.md`'s no-copies section calls for
// between two governance readers of the same artifact; `rules_sync.mjs`
// imports this rather than keeping its own.
function pathsFromFrontmatterBody(fmBody) {
  // The frontmatter capture stops BEFORE the closing `\n---`, so the last
  // `paths:` entry has no trailing newline. A block pattern that requires one
  // per line therefore drops it, and a rule with a single path matched zero
  // lines and read as unscoped -- silently, because the run still printed a
  // number. Restore the newline before matching.
  const block = /^paths:\n((?:[ \t]*-[ \t]*.*\n)+)/m.exec(fmBody + '\n')
  if (!block) return []
  return [...block[1].matchAll(/-\s*"([^"]+)"/g)].map((m) => m[1])
}

function rulePaths(rel) {
  const raw = read(rel)
  if (raw == null) return null
  const fm = /^---\n([\s\S]*?)\n---/.exec(raw)
  if (!fm) return null
  return pathsFromFrontmatterBody(fm[1])
}

// Exported so `rules_sync.mjs` reads a rule's frontmatter through the same
// paths extraction as every role/budget calculation above, rather than a
// second regex over the same bytes (D11-s1-71; carried to F11.4's agreement
// lane per this PR's body).
export function parseRuleFrontmatter(raw, rel = '<rule>') {
  const m = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/.exec(raw)
  if (!m) throw new Error(`${rel}: no frontmatter`)
  const [, fm, body] = m
  const desc = /^description:\s*(.+)$/m.exec(fm)
  if (!desc) throw new Error(`${rel}: no description`)
  return { description: desc[1].trim(), paths: pathsFromFrontmatterBody(fm), body }
}

function roleTokens(rows, opens) {
  let total = 0
  for (const r of rows) {
    if (r.always) { total += Math.round(r.bytes / 4); continue }
    if (!RULE_FILE.test(r.file)) continue
    const globs = rulePaths(r.file)
    if (!globs) continue
    if (globs.some((g) => opens.some((o) => globToRe(g).test(o)))) total += Math.round(r.bytes / 4)
  }
  return total
}

// ---------------------------------------------------------------------------
// index. CLAUDE.md is the only auto-loaded file, so it is the index. Checked
// in BOTH directions: every policy file it names exists, and every policy file
// in the tree is named. The audit found a role-contract row pointing at a file
// that had never existed, and a first draft naming 8 of 24 policy documents.

function checkIndex(files, indexRel = 'CLAUDE.md') {
  const text = read(indexRel)
  if (text == null) return []
  const out = []
  const named = new Set()
  for (const re of [PATH_TOKEN_RE, MDC_PATH_RE]) {
    re.lastIndex = 0
    let m
    while ((m = re.exec(text))) {
      named.add(m[0])
      // ...and its basename. PATH_TOKEN_RE cannot begin with a dot, so a path
      // the index writes as `.claude/skills/steward/SKILL.md` is captured with
      // the leading dot shorn off and matches neither the full path nor the
      // bare-filename pattern below. The index would then report a file it
      // plainly names as unnamed. Recording the basename is right on its own
      // terms as well: naming `a/b.md` is naming `b.md`.
      named.add(path.posix.basename(m[0]))
    }
  }
  // Also catch bare brief names in the role-contract tables ("fixer.md").
  for (const b of text.match(/`[A-Za-z0-9_.-]+\.(?:md|mdc)`/g) || []) named.add(b.slice(1, -1))

  for (const tok of named) {
    if (!/\.(md|mdc)$/.test(tok)) continue
    if (resolvePathToken(tok)) continue
    out.push({
      severity: 'error',
      check: 'index',
      where: indexRel,
      message: `names \`${tok}\`, which is not in the tree. A seat sent to a file that does not exist cannot comply.`,
    })
  }
  for (const f of files) {
    if (f === indexRel) continue
    const base = path.posix.basename(f)
    if (named.has(f) || named.has(base)) continue
    out.push({
      severity: 'error',
      check: 'index',
      where: indexRel,
      message: `does not name \`${f}\`. The index is the only way a seat finds a policy file; an unnamed one binds nobody.`,
    })
  }
  return out
}

// ---------------------------------------------------------------------------
// duplicates. A 12-word run shared by two policy files is one obligation
// stated twice; the audit measured 263 obligations with two or more copies and
// eight that had drifted into disagreeing. Quotations are exempt.

const SHINGLE = 12

function normalise(line) {
  return line
    .replace(/`[^`]*`/g, ' ')
    .replace(/[^A-Za-z0-9 ]+/g, ' ')
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)
}

function checkDuplicates(files) {
  const seen = new Map()
  const out = []
  for (const f of files) {
    const text = read(f)
    if (text == null) continue
    let inFence = false
    text.split('\n').forEach((line, i) => {
      if (CODEFENCE.test(line)) {
        inFence = !inFence
        return
      }
      if (inFence || /^\s*>/.test(line)) return
      const w = normalise(line)
      for (let k = 0; k + SHINGLE <= w.length; k++) {
        const key = w.slice(k, k + SHINGLE).join(' ')
        const prev = seen.get(key)
        if (prev && prev.file !== f) {
          out.push({
            severity: 'error',
            check: 'duplicates',
            where: `${f}:${i + 1}`,
            message: `repeats 12 words from ${prev.where}. State an obligation once and link to it; two copies drift apart.`,
          })
          return
        }
        if (!prev) seen.set(key, { file: f, where: `${f}:${i + 1}` })
      }
    })
  }
  return out
}

// ---------------------------------------------------------------------------
// THE LOOP MODES. Everything above measures the corpus as it stands. These
// three measure whether the process around it is still turning: dispositions
// recorded, friction counted, rules retired. All three read merged history.
// That is why the `record` job in .github/workflows/governance.yml runs on
// push and schedule and never on `pull_request`. A pull request's merge
// commit does not exist yet, so `<ref>..origin/main` measured from one describes
// a history the branch is not in.

// A squash merge's subject ends `(#N)`. `main` no longer produces one -- it
// takes a pull request as a merge commit, subject `Merge pull request #N from
// <branch>`, per dev/governance/decisions/0010-merge-commits-on-main.md. So
// `resolvePrFromCommit` tries this pattern second, after the one below.
// tools/release/stamp.py has a PR_RE for
// the same job -- `\(#(\d+)\)`, unanchored -- and it is deliberately NOT reused
// here. Measured over v6.3.18..origin/main, it collects two numbers from two of
// the fifteen subjects, e.g.
//
//     tests(#303): the pinned stub-free typing ruler, and guard 4 ... (#596)
//
// where 303 is the issue the change is for and 596 is the pull request. That
// over-collection is harmless where stamp.py uses it (release notes keyed by a
// superset of numbers still name every merged PR, which is all rule 4 asks). It is
// wrong here, where every number extracted is then asserted to carry a
// disposition. It would demand a plan row for an issue that was merely cited in
// a Conventional-Commit scope. Anchored to end of subject instead.
const MERGE_SUBJECT_RE = /\(#(\d+)\)\s*$/

// GitHub's own merge-commit template, unambiguous unlike the squash suffix
// above: `\(#(\d+)\)$` cannot be reused for the per-commit gap below, because
// dev/governance/decisions/0010 moved main off squash and this shape never appears at
// end of line. "Merge pull request #N from <branch>" is generated by GitHub
// itself for every merge commit, so extracting N from it carries none of the
// over-collection risk MERGE_SUBJECT_RE's own comment measured for a Conven-
// tional-Commit scope number. Anchored at the start and bounded after the
// number, not on ` from `: the grammar stamp.py's MERGE_SUBJECT_RE and
// delivery_status.py's MERGE_SUBJECT read (agreement.mjs, merge-subject-pr). A
// hand merge given a custom subject, `Merge pull request #2379
// (R10-SENSOR-PAYLOAD)` (5756f2b1) and #2401's (07a09406), carries no ` from `,
// and the narrower form read neither while both Python readers did.
const MERGE_COMMIT_SUBJECT_RE = /^Merge pull request #(\d+)\b/

// D13-s1-01: `/repos/<slug>/commits/<sha>/pulls` answered `[]` for 52 of 253
// window merges that were real merged pull requests. That was association-endpoint
// lag on GitHub's side, not "not a pull request". And `fetchPullsBySha`
// silently dropped every one, which `enumerateMerges` then can't tell apart
// from a stamp or any other non-PR first-parent commit. Recover the number
// from the merge commit's own subject before giving up on it; a commit whose
// subject is not that shape either (a stamp, a direct push) still drops. So
// this is strictly narrower than falling back to subject mode for the whole
// window. `source` is what lets the two modes' claims be told apart, per this
// file's own "two modes must print different words" rule.
function resolvePrFromCommit(subject, rows) {
  if (rows.length) return { pr: String(rows[0].number), source: 'api' }
  // Both shapes, as stamp.py's pr_from_subject and delivery_status.py's
  // subject_number read them (agreement.mjs, merge-subject-pr).
  const m = MERGE_COMMIT_SUBJECT_RE.exec(String(subject)) || MERGE_SUBJECT_RE.exec(String(subject))
  return m ? { pr: m[1], source: 'subject-gap' } : null
}

// Where a disposition may live. CLAUDE.md's programme-tracking section names
// exactly these two: the Delivery-status table in the plan of record, and the
// living handover. #3394 (#201 before it) is deliberately NOT one of them -- it is the volatile
// half of the split. It is free to post at any moment and not in the tree, so a check
// that accepted it would be satisfiable by something no later seat can read
// from a checkout.
const DISPOSITION_FILES = ['dev/programme/plan-2026-09-open-issues.md', 'dev/programme/HANDOVER.md']

// AND ONE FILE PER PULL REQUEST, `docs/delivery/<N>.md` -- the owner's choice on
// #201 (comment 5704121269) of the countermeasure costed in 5704098870. Every
// branch appended its row at the same seam of one table, so each merge left
// every open branch DIRTY: 31 row-only conflicts over 40 merges. A file per
// number shares no seam with any other. A file speaks for <N> only through a
// line anchoring <N> itself (`rowAnchor`), so a misnamed file dispositions nobody.
const ROW_DIR = 'dev/programme/delivery'
// The listing is swappable, as `rowFreezeSource` is, so the acceptance drives
// `rowFiles` and `recordRegionOverTree` themselves: emptying either, or dropping
// `rowFiles()` from the region, refuses every row file and survived #1081's review.
let rowFileSource = () => {
  return listDir(ROW_DIR).map((n) => [n, () => read(`${ROW_DIR}/${n}`) ?? ''])
}
function rowFiles() {
  return Object.fromEntries(rowFileSource().flatMap(([n, text]) => (/^\d+\.md$/.test(n) ? [[n.slice(0, -3), text()]] : [])))
}
function recordRegionOverTree() {
  return recordRegion(read(DISPOSITION_FILES[0]) ?? '', read(DISPOSITION_FILES[1]) ?? '', rowFiles())
}

// The table stops growing. What it held when the files began stays a valid
// disposition. So do the rows four open branches (#1068 two, #1073, #1074,
// #1077) had already written. Past these counts a new row is refused before it
// merges and belongs in a file. One-sided, like a budget: moving rows out is free.
const ROW_FREEZE = { rows: 41, anchors: 354 }
// A corpus check, so it runs pre-merge on every pull request and the mutation
// lane empties it; the source is swapped by the acceptance, as coverage's is.
let rowFreezeSource = () => read(DISPOSITION_FILES[0]) ?? ''
function rowFreezeOverPlan() {
  return checkRowFreeze(rowFreezeSource())
}
function checkRowFreeze(planText, freeze = ROW_FREEZE) {
  let inside = false
  let table = 0 // 0 before the section's first table, 1 inside it, 2 after
  const n = { rows: 0, anchors: 0 }
  for (const line of planText.split('\n')) {
    const h2 = /^##\s+(.*?)\s*$/.exec(line)
    if (h2) { inside = h2[1] === RECORD_SECTION; continue }
    if (!inside) continue
    if (table < 2 && line.startsWith('|')) { table = 1; if (!/^\|[\s|:-]+\|\s*$/.test(line)) n.rows++ }
    else if (table === 1) table = 2
    if (rowAnchor(line)) n.anchors++
  }
  return Object.keys(freeze).filter((k) => n[k] > freeze[k]).map((k) => ({
    severity: 'error',
    check: 'row-freeze',
    where: DISPOSITION_FILES[0],
    message: `\`## ${RECORD_SECTION}\` holds ${n[k]} ${k === 'rows' ? 'rows in its first table' : 'anchored pull-request rows'}, over the ${freeze[k]} frozen when rows moved to one file per pull request. Write the row as ${ROW_DIR}/<N>.md, anchored \`- [#N](.../pull/N)\`, and take it out of the table: a row at the table's end conflicts with every other open branch.`,
  }))
}

function mainRef() {
  const ok = git(['rev-parse', '--verify', '--quiet', 'origin/main'], { allowFail: true }).trim()
  return ok ? 'origin/main' : 'HEAD'
}

function mergedSubjects(since) {
  const out = git(['log', '--format=%s', `${since}..${mainRef()}`], { allowFail: true })
  return out ? out.split('\n').filter(Boolean) : []
}

function mergedPRs(subjects) {
  const seen = new Set()
  const rows = []
  for (const s of subjects) {
    const m = resolvePrFromCommit(s, [])
    if (!m || seen.has(m.pr)) continue
    seen.add(m.pr)
    rows.push({ pr: m.pr, subject: s })
  }
  return rows
}

// First-parent commits in the record window. `--first-parent` is load-bearing
// on a history that is not squash-only: a merge commit's second parent is
// another pull request's branch, and asking the API for that SHA would
// double-count. It WAS the same set either way while `main` was squash-only;
// it is not since 2026-09-14 (dev/governance/decisions/0010-merge-commits-on-main.md),
// so this flag is now load-bearing in fact and not only in principle.
function firstParentCommits(since) {
  const out = git(
    ['log', '--first-parent', '--format=%H%x09%s', `${since}..${mainRef()}`],
    { allowFail: true },
  )
  if (!out) return []
  const rows = []
  for (const line of out.split('\n')) {
    if (!line) continue
    const tab = line.indexOf('\t')
    if (tab < 0) continue
    rows.push({ sha: line.slice(0, tab), subject: line.slice(tab + 1) })
  }
  return rows
}

// THE ENUMERATOR. Pure over its two inputs so the acceptance can drive the
// two shapes #677 named — a suffix-less subject, and a suffix that names an
// issue — without a network. `pullsBySha` present is API mode: the number
// comes from the commit-to-PR map, and a commit with no entry is a stamp
// (or any other first-parent that is not a pull request) and is skipped. `pullsBySha`
// null is the offline fallback: the subject's own number, in both
// merge shapes, by the reader the gap recovery uses. The two modes must print
// different words. A reader who cannot tell them apart is the same defect
// as `MODE: SCOPED` against `MODE: FULL`.
function enumerateMerges(commits, pullsBySha, carried = []) {
  const mode = pullsBySha ? 'api' : 'subject'
  const seen = new Set()
  const prs = []
  for (const { sha, subject } of commits) {
    if (pullsBySha) {
      const raw = pullsBySha.get(sha)
      if (raw == null || raw === '') continue
      const list = Array.isArray(raw) ? raw.map(String).filter(Boolean) : [String(raw)]
      if (!list.length) continue
      const carrier = list[0]
      for (let i = 0; i < list.length; i += 1) {
        const pr = list[i]
        if (seen.has(pr)) continue
        seen.add(pr)
        prs.push(i === 0 ? { pr, subject, sha } : { pr, subject, sha, carrier })
      }
    } else {
      const m = resolvePrFromCommit(subject, [])
      if (!m) continue
      if (seen.has(m.pr)) continue
      seen.add(m.pr)
      prs.push({ pr: m.pr, subject, sha })
    }
  }
  for (const row of carried) {
    const pr = String(row.pr ?? '')
    if (!pr || seen.has(pr)) continue
    seen.add(pr)
    prs.push({ pr, subject: row.subject ?? '', sha: row.sha ?? '', carrier: String(row.carrier ?? '') })
  }
  return { mode, prs }
}

// Reconcile enumerated first-parent merges against an API list of merged pull
// requests for the window (#5425): any merged PR missing from `enumerated.prs`
// whose merge_commit_sha lands at an enumerated commit via `landingBySha` is
// appended as a carried row naming its carrier PR.
export function reconcileCarried(enumerated, mergedPrs, landingBySha) {
  const prs = [...enumerated.prs]
  const seen = new Set(prs.map((r) => String(r.pr)))
  const bySha = new Map()
  for (const r of prs) {
    if (r.sha && !bySha.has(r.sha)) bySha.set(r.sha, String(r.pr))
  }
  const carried = []
  for (const item of mergedPrs ?? []) {
    const pr = String(item.number ?? item.pr ?? '')
    if (!pr || seen.has(pr)) continue
    const mc = item.merge_commit_sha ?? item.mergeCommit?.oid ?? ''
    const land = landingBySha?.get(mc)
    const carrier = land ? bySha.get(land) : null
    if (!carrier) continue
    const row = { pr, subject: String(item.title ?? ''), sha: land, carrier }
    prs.push(row)
    carried.push(row)
    seen.add(pr)
  }
  return { ...enumerated, prs, carried }
}

// A recovered number is only a claim until the pull request's own
// merge_commit_sha equals the commit it was read from (record_row.py
// `attribute_merge`). Three answers, because two of them were one (#4507): the
// pull request merged at ANOTHER commit is a fact about this commit, which is no
// merge of it; a pull request nobody could READ is no fact at all. `get` is a
// parameter so the acceptance drives it offline.
function attributeGapMerge(sha, pr, get = ghGet, slug = repoSlug()) {
  const res = get(`/repos/${slug}/pulls/${pr}`)
  const merge = res.ok && res.data ? res.data.merge_commit_sha : null
  if (!merge) return 'unread'
  return merge === sha ? 'confirmed' : 'other-merge'
}

// Stamp commits (tools/release/stamp.py STAMP_SUBJECT_RE) are direct commits,
// never PR merges, even when the release-note summary ends with `(#N)` (e.g.
// 62a4f29c3d, v10.4.10). Skip them when `/commits/<sha>/pulls` returns `[]`
// instead of passing them to subject-gap confirmation and aborting the window.
const STAMP_SUBJECT_RE = /^v\d+\.\d+\.\d+: stamp\b/

// `get` and `slug` are parameters, as `attributeGapMerge`'s are, so the acceptance
// drives the enumeration (and its refusal) offline.
//
// A window with no commit asks nothing: `requireSince` proved its ref resolves,
// so that zero is measured, with or without a GitHub remote.
function fetchPullsBySha(commits, get = ghGet, slug = repoSlug()) {
  if (!commits.length) return { ok: true, map: new Map(), gapShas: [], otherMerges: [] }
  if (!slug) return { ok: false, why: 'no github remote on origin' }
  const map = new Map()
  const gapShas = []
  const otherMerges = []
  for (const { sha, subject } of commits) {
    const res = get(`/repos/${slug}/commits/${sha}/pulls`)
    if (!res.ok) return { ok: false, why: res.why }
    const rows = Array.isArray(res.data) ? res.data : []
    if (!rows.length && STAMP_SUBJECT_RE.test(String(subject))) continue
    const resolved = resolvePrFromCommit(subject, rows)
    if (!resolved) continue
    if (resolved.source === 'subject-gap') {
      const cause = attributeGapMerge(sha, resolved.pr, get, slug)
      if (cause === 'unread') return { ok: false, why: `commit ${sha.slice(0, 7)} names #${resolved.pr} in its subject, and /pulls/${resolved.pr} could not be read (HTTP error or rate limit) or names no merge commit` }
      if (cause === 'other-merge') {
        otherMerges.push(`${sha.slice(0, 7)} #${resolved.pr}`)
        continue
      }
      gapShas.push(sha)
    }
    map.set(sha, resolved.pr)
  }
  return { ok: true, map, gapShas, otherMerges }
}

// THE WINDOW CACHE (dev/audit/rca/install-ratelimit.md, M1). Governance's
// `record` job runs `--record`, `--stats` and `--sunset` over one window on one
// push, and each walked it from scratch through `ghGet`: 3W + 6P reads of the
// repository's GITHUB_TOKEN bucket where W + 3P carry the same data. With
// `--window-cache <file>` the first mode to read a part of the window writes it
// and the later modes read it back. So the job's cost is one walk, and one more on
// the weekly schedule and a dispatch, whose histogram reads a window of its own.
//
// Keyed on the two resolved SHAs, so a file left from another window or another
// head is ignored rather than trusted. ONLY A COMPLETE READ SERVES: a failed
// enumeration writes nothing. An aborted per-PR fetch writes its empty map over the cached reads,
// so the next mode retries exactly as it did before the cache existed. Every
// failure marker (`enumSkipLine`, the stats fetch guard, the sunset `no
// friction data`) keeps its meaning. Without the flag nothing is read or
// written. Each mode prints `windowCacheLine`, so the job's log says whether the
// share happened rather than leaving it to a count of calls nobody sees.
function windowKey(since) {
  const rev = (r) => git(['rev-parse', '--verify', '--quiet', `${r}^{commit}`], { allowFail: true }).trim()
  return `${rev(since)}..${rev(mainRef())}`
}

function readWindowCache(file, since) {
  if (!file) return {}
  let cache
  try {
    cache = JSON.parse(fs.readFileSync(file, 'utf8'))
  } catch {
    return {}
  }
  return cache && cache.key === windowKey(since) ? cache : {}
}

function writeWindowCache(file, since, part) {
  if (!file) return
  fs.writeFileSync(file, JSON.stringify({ ...readWindowCache(file, since), ...part, key: windowKey(since) }))
}

// `fetchPullsBySha` through the window cache. The fetcher is a parameter so the
// acceptance drives the cache with a counting stand-in, offline in every clone.
function pullsByShaShared(commits, since, cacheFile, fetch = fetchPullsBySha) {
  const cached = readWindowCache(cacheFile, since).pullsBySha
  if (cached) return { ok: true, map: new Map(cached.map), gapShas: cached.gapShas, otherMerges: cached.otherMerges ?? [], fromCache: true }
  const fetched = fetch(commits)
  if (fetched.ok) writeWindowCache(cacheFile, since, { pullsBySha: { map: [...fetched.map], gapShas: fetched.gapShas, otherMerges: fetched.otherMerges } })
  return { ...fetched, fromCache: false }
}

function mergedPRsFromWindow(since, cacheFile = null) {
  const commits = firstParentCommits(since)
  const fetched = pullsByShaShared(commits, since, cacheFile)
  const read = commits.length ? null : 'nothing (no commit in the window, no API asked)'
  if (fetched.ok) return { ...enumerateMerges(commits, fetched.map), why: null, gapShas: fetched.gapShas, otherMerges: fetched.otherMerges, read, fromCache: fetched.fromCache }
  return { ...enumerateMerges(commits, null), why: fetched.why, gapShas: [], otherMerges: [], read, fromCache: false }
}

// The commits whose number came from the subject, and those skipped because the
// pull request their subject names merged at another commit. One printer for both
// modes; a skip is never silent.
function gapLine({ gapShas, otherMerges, carried = [] }) {
  return `GAP: ${gapShas.length} merge(s) recovered from the commit's own "Merge pull request #N" subject after /commits/<sha>/pulls answered []; ${otherMerges.length} commit(s) skipped, whose subject names a pull request that merged at another commit${otherMerges.length ? ` (${otherMerges.join(', ')})` : ''}; ${carried.length} carried PR(s) added`
}

// What a mode took from the window cache, one line per mode: `parts` is
// [name, served-by-the-file] for each read the mode makes.
function windowCacheLine(file, parts) {
  if (!file) return 'WINDOW_CACHE: off -- no --window-cache, so this mode fetched the window itself'
  return `WINDOW_CACHE: ${parts.map(([name, hit]) => `${name} ${hit ? 'served by' : 'fetched, not served by'}`).join('; ')} ${file}`
}

// THE LOUD HALF OF THE ENUMERATION GUARD (#957's dead-fetch discipline; the
// in-file precedent is `required-contexts`' skip line). `mergedPRsFromWindow`
// falls back to subject mode when `/commits/<sha>/pulls` will not answer. What the
// fallback lists is a COUNT, never a population: no number in it was confirmed, so
// no mode reads a pull request, a friction id or a disposition over it. Measured at
// fdd30fa over v6.5.0..origin/main, before the marker: a dead fetch printed as
// `STATS: 0 merged pull request(s)`, and friction_issues.mjs filed nothing, green
// (#1043 review, comment 5673472536, residual 2).
//
// rc=0 STAYS acceptable on this path -- the stats step is deliberately
// `|| true`, and this skip is a fetch failure rather than a measured clean
// window. So reddening it would block on a transient API outage. So the line
// is the whole guard: unmissable, `UNCHECKED this run, not confirmed`, the same
// words the required-contexts skip uses. Pure over its `why` so the acceptance
// drives it offline, and listed in LOOP_CHECK_NAMES so emptying it is a
// mutation the mutants lane refuses rather than a silent string change.
export function enumSkipLine(why) {
  return `  skip     merge-enumeration     the commit-to-PR map could not be fetched (${why}); the window's merged pull requests are UNCHECKED this run, not confirmed -- numbers read from subjects are unconfirmed and nothing was judged over them`
}

// The record's SEARCH REGION, and the reason it is not the whole file.
//
// `#<pr>` tested against the whole plan plus the handover is satisfied by
// any mention at all: a carried finding that says "found by #639's first
// review" dispositions #639. Likewise a standing rule that names a pull request as
// an example dispositions it too. The check could not tell its subject from its
// prose, so it passed on text written before the merge it was accepting.
//
// The anchor is the SECTION, not the line and not the link. A row format was
// the obvious fix and is the wrong one: it would refuse the dispositions
// this repository actually writes inside Delivery-status TABLE CELLS. It would also pin a
// shape the next lane must copy rather than a property it must satisfy. Measured
// before choosing, and the count moves with the window
// rather than being carried. At `e4f34c7` all 42 merged pull requests in the
// window were linked from `## Delivery status` and from nowhere else, and EVERY
// ONE still is at every head this has been re-derived at. The size of the window
// is deliberately not restated: it grows with every merge on `main`, and three
// copies of it went stale inside this one branch before the number was dropped. What
// is stable is the property, not the count.
//
// AND THE HANDOVER IS NOT DEMOTED, which has a consequence worth stating rather
// than leaving to be discovered. It contributes ALL of itself, so a pull request
// named anywhere in it -- a trap citation, a correction -- is dispositioned by
// that mention. At `cc2efc9` #621 was, and would be again. That is the price of
// `DISPOSITION_FILES` naming both files and the error message promising both;
// narrowing the handover too is a policy change about what that document is
// for, and belongs to the owner rather than to a linter.
//
// The plan contributes that one section; the handover contributes all of
// itself, because the handover IS the record and has no other job. If the
// section is missing the region is empty, and that is reported as its own
// failure rather than as one error per merge in the window. A renamed heading is a different
// defect from an unrecorded merge and reads nothing like it.
const RECORD_SECTION = 'Delivery status'

function recordRegion(planText, handoverText, files = {}) {
  const out = []
  let inside = false
  for (const line of planText.split('\n')) {
    const h2 = /^##\s+(.*?)\s*$/.exec(line)
    if (h2) inside = h2[1] === RECORD_SECTION
    else if (inside) out.push(line)
  }
  const rows = Object.entries(files).flatMap(([n, text]) => text.split('\n').filter((l) => rowAnchor(l) === n))
  return { region: [...out, ...rows].join('\n') + '\n' + handoverText, sectionFound: out.length > 0 }
}

// --record. Pure over its two inputs so the acceptance can hand it a fixture
// history and a fixture disposition text without a git repository or a network.
//
// The message puts the class first and the pull-request number PAST the
// 60-character truncation keyOf applies. That is deliberate: every
// undispositioned merge then collapses into ONE ledger entry carrying a count,
// which is the behaviour keyOf's own comment describes and wants. A per-PR key
// would mean a new ledger entry for every merge that lands undispositioned. It would mean a
// stale one for every merge that ages out of the `--since` window, so the ledger
// would churn on the calendar rather than on the defect.
//
// A DISPOSITION IS NOT A MENTION, and the region alone could not tell them apart
// (#752). `#N` tested against the whole region is satisfied by a sentence inside
// somebody else's row, including one that says in terms it is NOT dispositioning
// that number. On `main` the single occurrence of #741 was "#741 stays #745's",
// written inside #748's row. And `record` reported zero without a disposition
// while #741 had no row at all. The control that showed the check was not simply
// inert: at the same head it correctly reported #749, which no text mentioned.
//
// So one shape is subtracted and one only: a line that ANCHORS a pull request --
// `- [#M](.../pull/M)`, the governance-queue row format -- speaks for #M, and a
// different number named inside it is that row's prose. Everything else in the
// region still counts, which is the whole reason the predicate is this narrow
// rather than a row anchor.
//
// WHY NOT A ROW ANCHOR, which is the obvious shape and was measured before being
// rejected rather than argued away. Swept over every first-parent head on `main`
// in v6.3.16..origin/main, rebuilding each head's window the way governance.yml
// does and enumerating through the API: `^- [#N]` newly refuses eleven pull
// requests. Ten of them legitimate dispositions written as table cells, as rows
// anchored to an ISSUE number, or in the handover's prose. Extending the anchor
// to table rows newly refuses five, four of them legitimate. The predicate below
// newly refuses exactly one, #741, which is the gap. The counts are the sweep's
// and move with the window; the harness is in the pull request that added this. All
// three shapes the sweep cleared are pinned in `assertAcceptance`.
//
// THE COST, stated rather than left to be discovered. This cannot tell "this
// dispositions #746", written inside #748's row, from "#741 stays #745's"
// written in the same place. It refuses both, so a merge dispositioned ONLY from
// inside another pull request's row is now reported -- and the remedy is the row
// the rule asks for in the first place, which the error message already names. Over
// the swept range that cost nothing: every pull request dispositioned
// inside another's row also had a row of its own. Re-run the sweep rather than
// trusting that sentence at a later head.
//
// THE ANCHOR MUST NAME ITS OWN PULL REQUEST. `[#M](...)` with a link that does
// not resolve to `/pull/M` is not read as a row: the plan writes rows anchored to
// ISSUE numbers. Their cells disposition the pull request that closed them, and
// suppressing those is the four-false-refusal arm above.
const ROW_ANCHOR_RE = /^\s*[-*]\s+\[#(\d+)\]\((?:[^()\s]*\/pull\/)(\d+)\)/

// The pull request a line SPEAKS FOR, or null when it speaks for nobody and
// every number on it is therefore a disposition, as before.
function rowAnchor(line) {
  const m = ROW_ANCHOR_RE.exec(line)
  return m && m[1] === m[2] ? m[1] : null
}

// AND THE SAME HOLE IN THE OTHER ROW FORMAT. The list-anchor above subtracts
// `- [#M](.../pull/M)`, and the Delivery-status rows this repository actually
// writes are TABLE rows. `| ... | **in review -- PR [#M](.../pull/M) ...** |`
// That regex cannot match them, because it is anchored at the start of the
// line and a table row starts with a pipe. So the same defect survived in the
// format carrying most of the record. Measured on `main` at 434cd5f, #1065's
// only occurrence anywhere in the region at the time was a sentence inside the
// plan's table row for #1074, and `--record` reported it dispositioned. Same
// class as #752, one row format over.
//
// WHY THIS IS NOT THE REJECTED "EXTEND THE ANCHOR TO TABLE ROWS". That option
// read a table row's FIRST cell as its anchor and refused every other number in
// it, which the #752 sweep measured as five new refusals, four legitimate. The
// plan's rows are anchored to an ISSUE number and disposition the pull request
// that closed it in a later cell. And the wave rows disposition from a cell with
// no anchor at all. The rule below reads the row's PULL-REQUEST LINKS instead,
// all of them, and a row that links none speaks for nobody. So both of those
// shapes are untouched. They are the two null controls in `assertAcceptance`
// directly beneath the arm that fires.
//
// A ROW MAY SPEAK FOR SEVERAL, which is the difference from the list form and is
// deliberate. A status cell naming two pull requests is one row dispositioning
// both. The set is every link on the line whose anchor text and target
// agree -- the same identity test as above, for the same reason. `[#M](.../pull/N)`
// with M and N different is ambiguous. So it makes the row speak for neither and
// the row falls back to dispositioning everything on it.
//
// THE COST, on the same terms #752 stated its own. A row that links pull request
// M and dispositions N in prose now refuses N, and cannot tell that from a row
// that merely mentions N. The remedy is the one the error message already names
// and the one #1081 landed the mechanism for: `dev/programme/delivery/N.md`, N's own row. Re-measured
// over `v6.5.0..origin/main` in the pull request that added this;
// the sweep and its result are in that body, and the figure moves with the
// window, so re-run it rather than quoting it.
const TABLE_PULL_LINK_RE = /\[#(\d+)\]\((?:[^()\s]*\/pull\/)(\d+)\)/g

// The set of pull requests a line speaks for, or null when it speaks for nobody.
function speaksFor(line) {
  const anchored = rowAnchor(line)
  if (anchored) return new Set([anchored])
  if (!/^\s*\|/.test(line)) return null
  const set = new Set()
  for (const m of line.matchAll(TABLE_PULL_LINK_RE)) if (m[1] === m[2]) set.add(m[1])
  return set.size ? set : null
}

// ---------------------------------------------------------------------------
// THE RECORD-CLASS PREDICATE. A merge is record-class by its three-dot diff
// (its first parent .. the merge commit). For a pull-request merge that diff is
// exactly `git diff <merge>^1 <merge>`. The merge is record-class when it touches ONLY:
// delivery rows, the wave carry ledgers, and the plan of record. Both consumers
// of record's row bar -- this mode and the release stamp's rule "rows" -- were
// hitting the same recursion on every stamp: the record pull request merges to
// add the window's delivery rows. Then it ITSELF stands unrowed in the window
// it just closed. So `--record` reported it and every stamp had to buy its way
// past rule "rows" with --allow-rowless (measured: v6.7.9 for the merges
// #1730 closed over, and v6.7.10 for #1749, each time deferring the row to the
// NEXT record pull request, which re-created the debt forever). A record-class
// merge disposes of itself: it IS the record being written, so demanding its
// row demands a record to record the record.
//
// THE PATH CLASSES ARE THE WHOLE PREDICATE, and every one of the three is
// exact, not a prefix. A stray file under dev/programme/delivery that is not a row
// (`1746.md.bak`), a `docs/plan.md` with no wave suffix, or a
// `.claude/workflows/carry.json` without the dash breaks the class. ANY other
// path (a line of code, a test, a closure measurement) breaks it. That is
// the null control that keeps this from becoming a blanket carve-out. A pull
// request that adds one code file beside its delivery row is an ordinary merge
// and owes its row exactly as before.
//
// IT FAILS CLOSED. An empty diff (a merge that changed nothing readable) and a
// diff git will not answer for classify as NOT record-class and keep demanding
// the row. A carve-out that cannot read its own evidence must refuse to
// carve, never carve blindly -- the same direction as every guard in this file.
//
// WHERE IT LIVES. Pure over the path list, so the acceptance drives it with no
// git object and no network (`recordClassPaths`). `mergeRecordClass` is the
// thin git wrapper the mode calls, and it is deliberately NOT where the
// decision could hide: emptying `recordClassPaths` breaks the wrapper too. And
// the wiring arm in `assertAcceptance` holds that the mode reaches the wrapper
// before it counts a merge as unrowed. The stamp carries its own ~10-line copy
// of the same regexes (`tools/release/stamp.py`, `RECORD_CLASS_RES`): node
// and python with no import between them. A shared source file would
// need a new tracked file classified into a measured closure for ten lines. The
// acceptance arm names the copy, so the two drifting apart is visible.
const RECORD_CLASS_RES = [
  /^docs\/delivery\/[^/]+\.md$/,
  /^dev\/programme\/delivery\/[^/]+\.md$/,
  /^\.claude\/workflows\/carry-[^/]+\.json$/,
  /^dev\/programme\/carries\/carry-[^/]+\.json$/,
  /^docs\/plan-[^/]+\.md$/,
  /^dev\/programme\/plan-[^/]+\.md$/,
]

// True when every changed path is one of the three record classes above, and
// there is at least one. Pure over its input: the acceptance hands it fixture
// path lists both ways, and the stamp's copy is pinned to agree with it.
function recordClassPaths(paths) {
  const list = (paths ?? []).filter(Boolean)
  if (!list.length) return false
  return list.every((p) => RECORD_CLASS_RES.some((re) => re.test(p)))
}

// The git-backed half: a merge's own diff, read from the object database with
// no network. A merge the diff cannot be read for (a shallow clone that
// grafts the parents away, a rewritten object) is NOT record-class, which
// leaves it under the ordinary row bar -- the fail-closed direction, stated
// above.
//
// `mergeDiffSource` is swappable for the same reason `rowFileSource` and
// `rowFreezeSource` are: every piece above is pure and correct while the
// wrapper never reads git at all, which is exactly the mutation that returns
// the recursion with the acceptance green. The acceptance drives it with
// fixture diffs, both ways, and puts the production default back.
let mergeDiffSource = null

// The body of the first top-level function named `name` in `src`: from its
// header to the next top-level `function` (JS) or `def` (python) header.
function fnBody(src, header, next) {
  const at = src.indexOf(header)
  if (at < 0) return ''
  const end = src.indexOf(next, at + header.length)
  return end < 0 ? src.slice(at) : src.slice(at, end)
}

// '' when mergeRecordClass and stamp.py's merge_is_record_class both diff a
// merge with --no-renames inside their own bodies, else the reason (#2406).
function recordDiffParity(policySrc, stampSrc) {
  const js = fnBody(policySrc, '\nfunction mergeRecordClass(', '\nfunction ')
  const py = fnBody(stampSrc, '\ndef merge_is_record_class(', '\ndef ')
  if (js.includes("git(['diff', '--no-renames', '--name-only', `${sha}^1`, String(sha)]")
      && py.includes('run("git", "diff", "--no-renames", "--name-only", f"{sha}^1", sha)')) return ''
  return "the stamp's merge_is_record_class and mergeRecordClass must both diff with --no-renames in their own bodies; the two commands must move together"
}

function mergeRecordClass(sha) {
  const out = mergeDiffSource
    ? mergeDiffSource(sha)
    : git(['diff', '--no-renames', '--name-only', `${sha}^1`, String(sha)], { allowFail: true })
  if (!out) return false
  return recordClassPaths(canonList(out.split('\n')))
}

// The human title of a merged pull request, which is not in its subject: a
// merge subject names a BRANCH, and GitHub puts the pull request's title on
// the first non-blank line of the commit body. It is the same convention
// `tests/delivery_status.py`'s `subject_title` reads for the pending list, so
// the two listings name a merge the same way.
function mergeTitle(sha, subject) {
  const body = git(['log', '-1', '--format=%b', String(sha)], { allowFail: true })
  for (const line of String(body).split('\n')) if (line.trim()) return line.trim()
  return subject
}

function checkRecord(prs, dispositionText) {
  const out = []
  const lines = String(dispositionText ?? '').split('\n')
  for (const { pr, subject } of prs) {
    const re = new RegExp(`#${pr}(?![0-9])`)
    if (lines.some((l) => re.test(l) && (speaksFor(l)?.has(pr) ?? true))) continue
    out.push({
      severity: 'error',
      check: 'record',
      where: DISPOSITION_FILES[0],
      message: `no disposition in the plan of record or the living handover for merged pull request #${pr} (${subject.slice(0, 90)}). Write its row as ${ROW_DIR}/${pr}.md. A merge nobody recorded is a merge no later seat can resume from.`,
    })
  }
  return out
}

// ---------------------------------------------------------------------------
// table. A blank line between two rows of one markdown table ends the table
// there. Every row after it renders as literal text, pipes and all,
// while the source still looks like a table to whoever is editing it. Found
// when a row of the plan's Delivery-status table was left FIVE cells wide in a
// three-column table and the reviewer went looking for why nobody had noticed:
// the row was not in a table at all. Measured through GitHub's own /markdown
// endpoint at 7d8d271, the section rendered as one table of 11 rows plus 104
// literal pipe characters loose in paragraphs. With the blank line removed it
// renders as one table of 37 rows and no loose pipes.
//
// This runs in the RECORD mode rather than over the corpus because the two
// documents it reads are the record's own, and `docs/` is not a policy
// directory -- no corpus check has ever opened either of them.
//
// The one legitimate shape it must not refuse is two tables in a row, where the
// blank line is the separator between them. That is told apart by looking one
// line further: a new table's header is followed by a delimiter row, and a
// continuation row is not.
function checkTableSplit(rel, text) {
  const out = []
  const lines = text.split('\n')
  const isRow = (l) => typeof l === 'string' && l.startsWith('|')
  const isDelim = (l) => typeof l === 'string' && /^\|[\s|:-]+\|\s*$/.test(l)
  for (let i = 1; i < lines.length - 1; i++) {
    if (lines[i].trim() !== '') continue
    if (!isRow(lines[i - 1]) || !isRow(lines[i + 1])) continue
    if (isDelim(lines[i + 2])) continue // a new table starts here, not a split
    out.push({
      severity: 'error',
      check: 'table',
      where: `${rel}:${i + 1}`,
      message:
        'a blank line sits between two rows of one table, which ends the table here. Every row below renders as literal text with its pipes visible, while the source still reads as a table. Delete the blank line, or give the second half its own header and delimiter row.',
    })
  }
  return out
}

// --record, fourth output. The two disposition documents are read as source
// by every other class; this walks the rendered token stream and compares
// structure back to the source. The library markdown-it lives in render_md.mjs so this
// file's signature stays the single-line form the mutation lane rewrites.
function checkRender(rel, text) {
  return inspectRender(text).findings.map((f) => ({
    severity: 'error',
    check: 'render',
    where: `${rel}:${f.line}`,
    message: f.message,
  }))
}

// --stats. The verdict vocabulary is READ from the wave script rather than
// re-listed here, so the histogram cannot classify against a grammar the
// reviewers were never given. It cannot be imported: web-fix-wave.js is a
// workflow script whose top level destructures `args` and throws without them,
// so `import` would execute it. The string literals in the prompt that tells a
// reviewer what to write are the source of truth, and they are extracted.
const WAVE_SCRIPT = '.claude/workflows/web-fix-wave.js'
const VERDICT_LITERAL_RE = /"Fix review:\s+([a-z]+)/g

// The one verdict class that means the process WORKED, read from the same file. There,
// mergePrompt requires `the newest "Fix review:" comment says merge` before a
// merge agent will merge, so that word is the terminal-success class by
// definition rather than by anyone's opinion here. It is excluded from the
// would-open list because friction is REWORK. Measured on this repository's own
// window, ten successful merges over fifteen pull requests cleared the threshold
// of three and would have opened an issue titled "recurring friction: merge". That
// is an issue saying the process working is a problem. The histogram still prints
// it; only the issue proposal is withheld. If the extraction fails the exclusion
// is dropped rather than guessed, so the mode over-reports instead of hiding a
// class it could not name.
const PASSING_VERDICT_RE = /"Fix review:"\s+comment says\s+([a-z]+)/

function passingVerdict(text = read(WAVE_SCRIPT)) {
  const m = text == null ? null : text.match(PASSING_VERDICT_RE)
  return m ? m[1] : null
}

function verdictClasses(text = read(WAVE_SCRIPT)) {
  if (text == null) return null
  const set = new Set()
  VERDICT_LITERAL_RE.lastIndex = 0
  let m
  while ((m = VERDICT_LITERAL_RE.exec(text))) set.add(m[1])
  return set.size ? [...set].sort() : null
}

// THE OTHER HALF OF THE SAME GRAMMAR (#1240, D13-03). `verdictClasses` reads
// the verdict WORDS the reviewer prompt teaches (`merge`, `blocked`); the wave
// script also teaches the BLOCK CLASSES -- VERDICT_CLASSES -- that say WHY
// a review blocked. The histogram used to print only the two words as
// "the verdict grammar" while keying every blocked verdict on the one word
// `blocked`. There were 0 block-class rows over 30 blocked verdicts at the round-5
// baseline. That instrument could not compute the block-class metric the
// D13 brief asks for. Read from the same single source as the words, with the
// same fail-loud posture: unreadable yields null and the caller withholds
// rather than classifying against a list typed here.
const BLOCK_CLASS_LITERAL_RE = /const VERDICT_CLASSES = \[([^\]]*)\]/g
export function blockClasses(text = read(WAVE_SCRIPT)) {
  if (text == null) return null
  BLOCK_CLASS_LITERAL_RE.lastIndex = 0
  const m = BLOCK_CLASS_LITERAL_RE.exec(text)
  if (!m) return null
  const words = [...m[1].matchAll(/'([a-z][a-z0-9-]*)'/g)].map((x) => x[1])
  return words.length ? words : null
}

// Non-canonical verdict block-class aliases (P838), read from the wave
// script's single VERDICT_ALIASES literal. Sole extractor: check-wave-script.mjs
// imports this function and bus.sh / review_strength.py call `--verdict-aliases`.
// Returns null when missing, empty, or containing duplicate keys.
const BLOCK_CLASS_ALIASES_LITERAL_RE = /const VERDICT_ALIASES = \{([^}]*)\}/
export function blockClassAliases(text = read(WAVE_SCRIPT)) {
  if (text == null) return null
  const m = BLOCK_CLASS_ALIASES_LITERAL_RE.exec(text)
  if (!m) return null
  const body = m[1].replace(/\/\/[^\n]*/g, '')
  const out = {}
  for (const p of body.matchAll(/'([a-z][a-z0-9-]*)'\s*:\s*'([a-z][a-z0-9-]*)'/g)) {
    if (Object.prototype.hasOwnProperty.call(out, p[1])) return null
    out[p[1]] = p[2]
  }
  return Object.keys(out).length ? out : null
}

// THE MATCHER IS THE WAVE'S OWN GRAMMAR, NOT A SECOND ONE (#1472, D13-02). The
// histogram built its matcher from the two words above -- `^Fix review:\s*
// (blocked|merge)\b`, case-insensitive -- while the header line asserted it had
// read the grammar "from .claude/workflows/web-fix-wave.js". It had read half of
// it, and the halves diverged on four axes, every one one-directional: no space
// after the colon, case, an abbreviated head, and no head at all. The wave
// refuses all four (`\s+`, no `i`, `[0-9a-f]{40}`, and a SHA required on both
// arms). The histogram counted them, and the merge arm took a SHA-less line
// while the blocked arm in the same function sent its own to `unclassified`. That
// asymmetry is also what a rework round is measured against -- a verdict
// naming no head is no evidence of a moved one -- so the looser grammar did not
// merely over-count, it moved the rework figure. The reader now classifies with
// the wave's `VERDICT_RE` itself, read out of that file the way `verdictClasses`
// reads the words. So a line the wave throws on lands in `unclassified` where
// the drift shows. The extraction technique is `check-wave-script.mjs`'s, which
// builds the same regex from the same literal to check the reviewer contracts'
// own examples. Unreadable yields null and the caller withholds, as with the
// words and the block classes.
const VERDICT_RE_LITERAL_RE = /const VERDICT_RE = new RegExp\(\n([\s\S]*?)\n\)/

export function waveVerdictRe(text = read(WAVE_SCRIPT)) {
  if (text == null) return null
  const m = VERDICT_RE_LITERAL_RE.exec(text)
  if (!m) return null
  try {
    // eslint-disable-next-line no-new-func -- the literal is the wave script's
    // own, from this repository, and building it is how check-wave-script.mjs
    // reads the same grammar.
    return new Function('VERDICT_CLASSES', `return new RegExp(${m[1]})`)(blockClasses(text) ?? [])
  } catch {
    return null
  }
}

// A `## Friction` section names, per entry, the rule id that cost the seat
// time. The key is the `<rule_id>` of the template's grammar, read by the SAME
// parser `checkPrBody` refuses with (`frictionEntries`), so a body the contract
// accepted is a body this histogram can classify. It was not: this read the
// first backticked span of 2-80 characters on a LIST-MARKED line and called
// any other marked line unlabelled, while the contract read `<rule_id>:
// <class>: <evidence>`, marker optional, backticks tolerated. Over the 156
// pull requests merged in v6.4.0..cb30d98 the contract had passed 54 entries.
// This saw the 21 that carried a marker and none of the 33 that did not. Of the 21,
// it keyed 6 on their rule id and 7 on a fragment (a command quoted in
// the evidence, or the entry's own prefix cut at an inner backtick). It
// also bucketed 8 as unlabelled because the whole entry sat inside one backtick
// pair longer than 80 characters or wrapped onto a second line. The one key
// the cron then filed on was that bucket. An entry that parses under no
// grammar is still counted under one bucket rather than dropped: an unparsed
// entry is friction that happened, and discarding it biases the histogram
// toward "no friction". Merged bodies are never re-checked by the contract,
// so this bucket is where a body that predates a refusal, or was edited after
// it ran, still shows.
const FRICTION_UNLABELLED = '(unlabelled friction bullet)'

// KEY NORMALIZATION. The id is whatever a seat typed, and the histogram used to
// key on it verbatim, so one rule reached the filer as several keys and several
// rules reached it as none. Measured at 598ad6d over `--since v6.5.1`:
// `gate-scoping` 5 and `gate-scoping.md` 3 filed #1095 and #1093 for one rule
// file. The pair `finding-propagation` 4 and `finding-propagation.md` 3 did the same;
// and `defect-root-cause` 1 + `defect-root-cause.md` 2, and `steward` 2 +
// `steward-S10` 1, each summed to the threshold while neither half reached it. So
// two rules with recurring friction surfaced nowhere at all.
//
// THE RULE, in one sentence: the key is the POLICY FILE the entry names, when
// it names one, and the id verbatim when it does not. So the key is always a
// path `git ls-files` confirms, which is what a disposer opens. And the
// normalization is never a guess. An id that resolves to nothing is left
// exactly as typed rather than folded into something that looks close.
//
// Four steps, each with the thing it must NOT do:
//   1. A `#fragment` names a section of a document, not a second document, so
//      it is dropped: `CLAUDE.md#budgets` and `CLAUDE.md#rule-4` are CLAUDE.md.
//   2. The id, then the id without a trailing `.md`, is looked up.
//   3. `<name>-step-<N>` is looked up as `<name>.md`: a step is a section of the
//      contract, never the seat.
//   4. Failing these, the longest `-`-delimited PREFIX that resolves is used --
//      `steward-S10` is the steward skill, because a suffix that is not itself
//      a policy file is a section pointer. `fixer-dispatch` stays verbatim: the
//      bare `fixer` is a seat and is not claimed below. Prefixes
//      are tried LONGEST FIRST and only against files that exist, so
//      `defect-root-cause` resolves at step 2 and never walks down to
//      `root-cause`, which is a different policy file; the two stay two keys.
//
// An id claimed by more than one policy file resolves to NONE of them. `README`
// is claimed by three, and merging three documents under one key is exactly the
// silent merge this rule exists to refuse, so ambiguity is left unresolved and
// the id stays verbatim.
const BRIEF_FILE = /^dev\/governance\/(?:roles|dimensions)\//
// Where a policy file is READ. `locate` answers the legacy spelling while a file
// is still there, and `.claude/rules/` holds generated copies, so the spelling
// asked about is denied and a moved or lifted file answers its destination
// (#4512, D13-s2-04). Every other path answers itself.
const livePath = (p) => locate(p, (q) => (q === p ? undefined : fs.statSync(path.join(ROOT, q), { throwIfNoEntry: false })))
let POLICY_KEY_INDEX = null
function policyKeyIndex(files = null) {
  const claims = new Map()
  const claim = (cand, p) => {
    if (!cand) return
    if (!claims.has(cand)) claims.set(cand, new Set())
    claims.get(cand).add(p)
  }
  for (const spelled of files ?? policyFiles()) {
    // The key is the live path; the legacy spelling stays a candidate for it.
    const p = livePath(spelled)
    claim(spelled, p)
    claim(p, p)
    const skill = /^\.claude\/skills\/([^/]+)\/SKILL\.md$/.exec(p)
    if (skill) {
      // A skill is named by its DIRECTORY; every skill's basename is
      // `SKILL.md`, so claiming that would make one ambiguous candidate and
      // resolve nothing.
      claim(skill[1], p)
      continue
    }
    const base = p.slice(p.lastIndexOf('/') + 1)
    claim(base, p)
    // A ROLE CONTRACT'S BARE NAME IS NOT CLAIMED, and this is the same
    // ambiguity guard as the `README` one below, not an exception to
    // it. `dev/governance/roles/*.md` are what CLAUDE.md calls "Role contracts --
    // open the one you are", so `orchestrator` names a SEAT as readily as that
    // seat's contract, and a seat also writes the dispatch briefs it hands out. Measured
    // over `v6.5.1..origin/main` at c71c53c: the bare key
    // `orchestrator` held 4 entries across 2 pull requests and every one of
    // them records friction with a DISPATCH brief. Examples are "the dispatch brief named
    // the lease tool tools/audit/gate_lock.py", "the plan's G3 test cannot pass
    // on the stock house", "the plan's G4 brief gives the derate range as
    // 0.3-1.0", "the brief said the claim files stay untouched". Meanwhile the
    // separate key `orchestrator.md`, 2 entries across 2 pull requests, names
    // the contract by section ("in section 13, rule 4 means stamp.py's notes
    // rule"). Resolving the first onto the second files the contract for
    // something it does not govern. `fixer-dispatch` measured the same way:
    // both its entries are about a dispatch. The template offers one field,
    // `<rule_id>`, and there is no field for a brief, which is why the two
    // subjects arrive under one shape.
    //
    // So a role or dimension document resolves only from an id that names it as a
    // FILE -- `orchestrator.md`, or its path -- or a numbered step of it,
    // `fixer-step-5` (`frictionKey`), which no seat name spells. A bare or
    // otherwise suffixed name stays verbatim, and a verbatim key blames nobody.
    //
    // `.claude/rules/` and `.claude/skills/` are NOT carved out, and the same
    // measurement is why: there is no "gate-scoping seat", and all three
    // `steward` entries in that window name S9 and S10, sections of the skill
    // document itself.
    if (!BRIEF_FILE.test(p)) claim(base.replace(/\.md$/, ''), p)
  }
  const index = new Map()
  for (const [cand, set] of claims) if (set.size === 1) index.set(cand, [...set][0])
  return index
}

function frictionKey(id) {
  if (id === FRICTION_UNLABELLED) return id
  const raw = String(id ?? '').trim()
  // canon() (#2221, D13-s2-51): the index is built from the corpus's CANONICAL
  // spellings, so an id naming a moved file where it lives now is canonicalised
  // first, or a contract's friction splits across its two paths.
  const bare = canon(raw.replace(/^`+|`+$/g, '').replace(/#.*$/, ''))
  if (!bare) return raw
  POLICY_KEY_INDEX ??= policyKeyIndex()
  if (POLICY_KEY_INDEX.has(bare)) return POLICY_KEY_INDEX.get(bare)
  const noExt = bare.replace(/\.md$/, '')
  if (POLICY_KEY_INDEX.has(noExt)) return POLICY_KEY_INDEX.get(noExt)
  const step = /^(.+)-step-\d+$/.exec(noExt)
  if (step && POLICY_KEY_INDEX.has(`${step[1]}.md`)) return POLICY_KEY_INDEX.get(`${step[1]}.md`)
  const parts = noExt.split('-')
  for (let n = parts.length - 1; n >= 1; n -= 1) {
    const stem = parts.slice(0, n).join('-')
    if (POLICY_KEY_INDEX.has(stem)) return POLICY_KEY_INDEX.get(stem)
  }
  return bare
}

// THE ID VOCABULARY IS THE KEYER'S (#3766). An id is accepted only when
// `frictionKey` resolves it to a policy file, so the word a seat writes is one
// the histogram files under a document a disposer opens; an id it leaves
// verbatim (`frictionKey`'s no-guess rule). Such an id would be counted under a key no
// file closes, which was 105 of 174 entries in the round-11 D13 window.
function frictionResolves(id) {
  POLICY_KEY_INDEX ??= policyKeyIndex()
  return new Set(POLICY_KEY_INDEX.values()).has(frictionKey(id))
}

function frictionIds(body) {
  const section = sections(String(body ?? '')).get('Friction') ?? ''
  return frictionEntries(section).map((e) => frictionKey(e.id ?? FRICTION_UNLABELLED))
}

// The plan's threshold: three or more of one key inside the window opens a
// `[policy] recurring friction:` issue. This mode PRINTS what it would open and
// opens nothing -- CLAUDE.md's "fix it; if you cannot, verify it independently;
// only then file it". That makes filing the last resort of a seat that has measured,
// not something a cron job does on a count.
const FRICTION_THRESHOLD = 3

// THE THRESHOLD'S UNIT IS THE PULL REQUEST, not the entry. "Recurring" is a
// claim about recurrence, and a key written three times inside one body has
// happened once: it is one seat, one session, one occasion. Measured at 598ad6d
// over `--since v6.5.1`, `orchestrator` reached 4 entries from 2 pull requests,
// 3 of them in a single body, and that is what filed #1094. The rule `gate-scoping` over
// the same window reached its count from 4 separate pull requests and fires
// under either rule. Both counts are kept and both are printed -- the entry
// count is still the volume of friction -- but only the distinct-PR count is
// compared against the threshold.

// THE FAMILY MAP (#1825). A blocked class the reviewer vocabulary never taught
// keys its own raw histogram row, so one recurring friction splits across
// sibling rows that no single id reaches on its own. That was measured in the
// since-v6.7.14 window: mutation 2, mutation-vacuous 1, mutation-survivor 1.
// The family was at 4 distinct pull requests over the threshold of 3 while every
// exact id sits below it and the counter opens nothing. The same fragmentation
// already hid a second family: environment / seat-environment. That one
// lives in the OTHER map. Both `environment` and `seat-environment` are FRICTION
// RULE IDS, written in bodies' `## Friction` sections, not verdict classes a
// reviewer blocked with (the since-v6.7.13 sweep shows no `environment` verdict
// row and a 4/5 `environment` id row). The map is therefore folded over BOTH
// histograms, each on its own kind: a family name composes the same sibling
// friction wherever the words were written. A family folds its members for the
// THRESHOLD only -- exact-id rows and CENSUS lines are the raw record and stay
// byte-shape-identical (`friction_issues.mjs` re-measures them); the family
// rows are additive beside them, keyed `<name> (family)`. Four
// standing rules a new entry must obey, pinned in assertAcceptance: the
// members are DISTINCT-PULL-REQUEST unions, never a sum of rows (one pull
// request blocked by two siblings is one occasion, not two). An occasion a
// member's own would-open line already counts is not counted again by its
// family (#2410). No family may contain the passing verdict, or the family arm
// opens rework as friction. A family must be measured in a real window
// before it is declared -- the declaration is a claim about where the friction
// actually split. The mutation family's last four words are #2561 section 5's
// measured synonyms of the mutation obligation (v7.0.0..df6ca4bc: test-vacuous
// on 2 pull requests, the other three on 1 each). The
// last three mutation members are v7.0.4..7e8939d38's spellings of the same
// obligation: mutation-unpinned 2 pull requests, unpinned-site 2, mutation-survivors
// 1, five that no other member holds (R10-RCA-MUTATION-VACUOUS.md, #2942).
const FRICTION_FAMILIES = [
  { name: 'mutation', members: ['mutation', 'mutation-vacuous', 'mutation-survivor', 'test-vacuous', 'vacuous-test', 'vacuous-check', 'mutant-survives', 'mutation-unpinned', 'unpinned-site', 'mutation-survivors'] },
  { name: 'environment', members: ['environment', 'seat-environment'] },
  // One obligation under three class words (#2437, R10-RCA-FRICTION-RESIDUE
  // section 5): the root-cause check the fix reviewer enforces, split by what
  // went wrong with the body's answer. Measured v7.0.4..origin/main: 5, 6 and
  // 12 pull requests under the three words. `red-checks` is the fourth
  // spelling of the same unanswered-body block: #3252 twice (the body's
  // `## Red checks` names none of the head's concluded reds), v7.1.5..origin/main
  // (R10-RCA-OTHER-UNTAUGHT.md section 3, R10-RCA-FRICTION-OTHER-FAMILY-P2.md).
  { name: 'root-cause', members: ['root-cause-unanswered', 'root-cause-detectable', 'root-cause-unrecorded', 'red-checks'] },
]

// THE DERIVED FAMILY (#2436, R10-RCA-FRICTION-RESIDUE section 4). The reviewer
// may write any class word and the wave routes an untaught one to `other`, so
// the obligation's unit is the spelling and a spelling that moves never reaches
// the threshold. This family is every VERDICT histogram key that
// VERDICT_CLASSES does not teach, other than the passing verdict, computed at
// read time so no list of words can go stale. It is additive like the declared
// families: the #2410 subtraction applies, every taught row prints
// byte-identically, and a window with no untaught word prints no row.
export const UNTAUGHT_FAMILY = 'other (untaught)'

// The fold itself, pure over any histogram cell map (the verdict classes or
// the friction rule ids): one row per declared family with at least one member
// present in the window. A family with no member present produces no row at
// all, so a window with no family hits prints byte-identically to the
// pre-fold counter -- the exact-id record is the raw record. The fold
// adds to it, never edits it. THE
// FAMILY COUNTS ONLY WHAT NO MEMBER FILES (#2410). A member at or over the
// threshold fires its own would-open line, so the family's `prs` leave out
// every pull request such a member holds, and its `entries` are the other
// members' entries on the pull requests left. Over v7.0.0..df6ca4bc the union
// read 7 while mutation-vacuous filed its own line at 5 of those 7: five
// occasions filed twice, and the 2 left were below the threshold. `filed`
// names the members that filed, `union` is the count before they are taken
// out, so the table can show both. The
// one place the derived family's input is built: the would-open lines
// (`statsFindings`) and the `--stats` table (`cmdStats`) both call it, and the
// wiring pin below holds `cmdStats` to the call.
export const derivedInput = (blocks, passing) => (blocks ? { taught: blocks, passing } : null)
function statsFamilies(hist, derived = null) {
  const out = []
  const declared = [...FRICTION_FAMILIES]
  if (derived?.taught?.length) {
    const taught = new Set(derived.taught)
    const members = [...hist.keys()].filter((k) => !taught.has(k) && k !== derived.passing)
    declared.push({ name: UNTAUGHT_FAMILY, members })
  }
  for (const { name, members } of declared) {
    const cells = members.map((m) => hist.get(m)).filter(Boolean)
    if (!cells.length) continue
    const filed = members.filter((m) => (hist.get(m)?.prs.size ?? 0) >= FRICTION_THRESHOLD)
    const taken = new Set(filed.flatMap((m) => [...hist.get(m).prs]))
    const union = new Set(cells.flatMap((c) => [...c.prs]))
    const prs = new Set([...union].filter((p) => !taken.has(p)))
    let entries = 0
    for (const c of cells) for (const p of prs) entries += c.byPr.get(p) ?? 0
    out.push({ name, entries, prs, union: union.size, filed })
  }
  return out
}
const bump = (hist, key, pr) => {
  if (!hist.has(key)) hist.set(key, { entries: 0, prs: new Set(), byPr: new Map() })
  const cell = hist.get(key)
  cell.entries += 1
  cell.prs.add(pr)
  cell.byPr.set(pr, (cell.byPr.get(pr) ?? 0) + 1)
}

// THE SAME KEYING, ONE GRAMMAR (#1240, D13-03; #1304; #1472, D13-02). The
// blocked arm used to key every blocked verdict on the word `blocked` -- one
// constant key, because the grammar read was only the two verdict words. It keys
// the CLASS WORD the wave's own parser captures now: a taught word as itself and an
// untaught word as its own row, never folded into `other`. The reason is that a class the
// grammar does not have is the drift signal, not noise. A bare
// `blocked <sha>` routes to `other`, where web-fix-wave.js routes it (#1239). The
// continuation after the head was this file's own reconstruction of the
// wave's until #1472. It once matched a class word with no colon (which
// VERDICT_RE REFUSES, #1304). It also required a SHA on the blocked arm alone
// while the merge arm took a SHA-less line. Both are gone with
// BLOCKED_SHAPE_RE -- one matcher, the wave's, so a line the wave refuses is
// reported outside the grammar on EITHER arm rather than blessed as a row here. The
// merge arm stays keyed on the word alone: the passing verdict is not rework
// IN ITS OWN ROW however it is spelled, so that arm only withholds, and the
// rework that row cannot see is keyed separately below.
//
// THE REWORK THE PASSING VERDICT HIDES (#1405, D13-01). `merge` is the verdict
// the wave requires before it merges, so the exclusion above prints it and
// counts rework nowhere -- and the rework this programme pays takes exactly
// that shape. A head that moves under a review is re-verified and re-merged,
// spelled `merge <new head>`; `fix-review.md` step 12 leaves re-measuring to
// the reviewer, so the `blocked <sha> head-moved` that class exists for was
// never written. Measured over v6.6.0..e336cc2c, all 11 rework rounds named a
// moved head and `head-moved` held 0 verdicts. So a second-or-later parseable
// verdict that follows a `merge` verdict and names a different head is a
// re-verification of a moved head, counted on the REWORK row below. That is a row
// outside the verdict table, so the `merge` row keeps the verdict that landed
// there and the table still partitions the window's verdicts. KEYED
// AGAINST THE VERDICT BEFORE IT, NOT THE FIRST (#1549, D13-s1-01). Keyed
// against the first verdict's head, the row also took a repair after a block
// and a verdict repeating the previous head: over the round-8 window it read 19,
// of which 15 were re-verifications. Every round after a pull request's first
// is now one of three parts by the verdict before it -- `reverify`, `repair`,
// `repeat` -- and the rework row is the first part, whatever word the
// reviewer wrote on that round. Every
// parseable verdict names a full head -- the wave's grammar requires one
// on both arms. So there is no missing side to infer from: a `Fix review:`
// line with no head is outside the grammar and reaches the rework arm never. The
// key is the wave's own word -- a class the wave stops teaching is a key
// nothing routes on, which the extraction check in tests/entities.py refuses by
// name. ONE
// DEFINITION PER ROW (#2221, D13-s2-02). The verdict table's `head-moved`
// row counts only the blocked verdicts whose class word a reviewer wrote. The
// rework row is `rounds.reverify` itself under REWORK_KEY, suffixed like a
// family row so the census and the filer never see one key on two rows. Until
// #2221 the round was bumped into the verdict map under the bare word, and
// that row read 133 entries over v6.7.16..17f1c55fad1b against 4 such verdicts.
export const REWORK_CLASS = 'head-moved'
export const REWORK_KEY = `${REWORK_CLASS} (rework)`

// WHICH ENDPOINT A VERDICT ARRIVED ON (#1471, D13-01). A verdict is an issue
// comment or a pull-request review, and `fetchWindow` asked only for
// `/issues/<n>/comments` -- so a review-posted verdict was not merely
// unweighted, the pull request read as one that carried none. Both endpoints are
// fetched now. Every verdict carries the one it came from, so the census
// line beside the coverage line can say which endpoint a window's verdicts
// arrived on rather than leaving a zero to be read as "none were written".
const VERDICT_ENDPOINTS = [
  { origin: 'issue comment', field: 'comments', at: 'created_at', path: '/issues/<n>/comments' },
  { origin: 'review', field: 'reviews', at: 'submitted_at', path: '/pulls/<n>/reviews' },
]

// The verdict walk, over both endpoints, in the order the two were WRITTEN: the
// bodies carry no shared sequence number. So the timestamps are the only
// ordering the API gives (comments oldest-first, reviews by `submitted_at`; both
// ISO-8601, so a string compare is the compare). A payload with no timestamps --
// both loop fixtures, and the round-6 window fixture -- keeps the order it was
// written in, which is `Array.prototype.sort`'s stability on equal keys.
function verdictWalk(f) {
  const rows = []
  for (const { origin, field, at } of VERDICT_ENDPOINTS) {
    for (const c of f[field] ?? []) rows.push({ body: c.body, at: c[at], origin })
  }
  return rows.sort((a, b) => String(a.at ?? '').localeCompare(String(b.at ?? '')))
}

export function statsHistogram(prs, fetched, classes) {
  const verdicts = new Map()
  const part = () => ({ entries: 0, prs: new Set() })
  const rounds = { firstMerge: 0, oneRound: 0, reverify: part(), repair: part(), repeat: part() }
  const friction = new Map()
  const unclassified = []
  const endpoints = new Map()
  const re = waveVerdictRe()
  const aliases = blockClassAliases() ?? {}
  for (const { pr } of prs) {
    const f = fetched.get(pr)
    if (!f) continue
    // The head each parseable verdict names, in the order the verdicts were
    // written. The rework arm after the walk compares against the first of
    // these. (`classes` stays in this signature because every caller passes the
    // words the reviewer prompt teaches and `statsFindings` keys its arms on
    // them; the matcher below no longer needs them, because the grammar it reads
    // carries both words itself.)
    const heads = []
    let prevSig = null
    for (const { body, origin } of verdictWalk(f)) {
      // THE EXTRACTION IS THE WAVE'S OWN, not only the matcher (#1480 review,
      // class-open). `web-fix-wave.js`'s `parseVerdict` does
      // `String(...).trim().split('\n')[0]` -- TRIM THE BODY, then take its
      // first line -- and this read did the opposite: take the first line, then
      // trim it. The two differ for exactly two shapes of body, and each moves
      // a verdict in the direction the other one does not. A body whose verdict
      // line ends in whitespace has its trailing space REMOVED here and KEPT
      // there. So a line the wave throws on counted as a verdict. And a body
      // opening with a blank line has `''` as its first line here. That fails
      // the `Fix review:` gate below and was neither counted nor reported,
      // while the wave reads the verdict on the second line. The `## Figures`
      // harness could not see either: it enumerates `Fix review:` FIRST LINES,
      // where the two extractions coincide by construction. Trim first, as the
      // wave does, and both directions close.
      const trimmed = String(body ?? '').trim()
      const lines = trimmed.split('\n')
      const first = lines[0]
      if (!/^Fix review:/i.test(first)) {
        // A verdict further down is one the wave does not act on (#4509): reported
        // with its line, never counted.
        const low = lines.findIndex((l) => /^Fix review:/i.test(l))
        if (low > 0) unclassified.push(`#${pr} (${origin}, line ${low + 1}): ${lines[low].slice(0, 70)}`)
        continue
      }
      const m = re == null ? null : re.exec(first)
      if (!m) {
        // A verdict that says "Fix review:" and then something the wave script
        // refuses to parse. Reported rather than bucketed, with the endpoint it
        // arrived on: it is the grammar drifting, and a histogram that quietly
        // absorbed it would hide exactly that.
        unclassified.push(`#${pr} (${origin}): ${first.slice(0, 70)}`)
        continue
      }
      // #5410: skip an identical consecutive double-posted verdict (same first
      // line and first 400 characters of the trimmed body) so it neither
      // depresses one-round yield nor inflates repeat.
      const sig = `${first}\n${trimmed.slice(0, 400)}`
      if (sig === prevSig) continue
      prevSig = sig
      const rawWord = m[1] ? m[1] : m[5] ? m[5].toLowerCase() : 'other'
      const word = !m[1] && m[5] && Object.prototype.hasOwnProperty.call(aliases, rawWord)
        ? aliases[rawWord]
        : rawWord
      // The head the wave's grammar captured: arm 2 for `merge`, arm 4 for
      // `blocked`, both required to be 40 hex by that grammar.
      heads.push({ head: (m[1] ? m[2] : m[4]).toLowerCase(), passed: Boolean(m[1]), word })
      bump(verdicts, word, pr)
      bump(endpoints, origin, pr)
    }
    // THE REWORK ARM (#1405; #1549; #2221): each round after the first, by the
    // verdict before it (see REWORK_CLASS above).
    if (heads.length && heads[0].passed) rounds.firstMerge += 1
    if (heads.length === 1 && heads[0].passed) rounds.oneRound += 1
    for (let i = 1; i < heads.length; i += 1) {
      const prev = heads[i - 1]
      const cur = heads[i]
      const kind = !prev.passed ? 'repair' : cur.head !== prev.head ? 'reverify' : 'repeat'
      rounds[kind].entries += 1
      rounds[kind].prs.add(pr)
    }
    for (const id of frictionIds(f.body)) bump(friction, id, pr)
  }
  // THE HISTOGRAM'S COVERAGE (#1406, D13-02). The verdict table's population is
  // the pull requests that CARRIED a parsable verdict -- `verdicts`' cells --
  // and `--stats` printed that population's size as the window's, because the
  // only count it printed was the merge total. A merge carrying none (an
  // automation-authored merge with no `Fix review:` comment is the common case;
  // one whose body or comments could not be fetched is the same gap with a
  // different cause) then left the denominator silently. Both counts are
  // derived from the SAME walk that built the table rather than by re-scanning
  // `prs`, so the line cannot disagree with the rows above it. The window is
  // `prs.length` -- the merges the window contains -- not the cells' union.
  const verdictPrs = new Set()
  for (const cell of verdicts.values()) for (const p of cell.prs) verdictPrs.add(p)
  const all = prs.map(({ pr }) => pr)
  const noVerdict = all.filter((pr) => !verdictPrs.has(pr))
  const unfetched = all.filter((pr) => !fetched.has(pr))
  // ...split by the pull request's class (#2220, D13-s1-01), so a merge the
  // rules exempt from review and one that skipped it are not one list.
  const byClass = new Map()
  for (const pr of all) {
    const k = prClass(fetched.get(pr))
    if (!byClass.has(k)) byClass.set(k, { window: [], noVerdict: [] })
    byClass.get(k).window.push(pr)
    if (!verdictPrs.has(pr)) byClass.get(k).noVerdict.push(pr)
  }
  return {
    verdicts,
    friction,
    unclassified,
    endpoints,
    rounds,
    rework: new Map(rounds.reverify.entries ? [[REWORK_KEY, rounds.reverify]] : []),
    coverage: { window: prs.length, verdictPrs, noVerdict, unfetched, byClass },
  }
}

// A pull request's class is its title's conventional type, `type(scope)!:`,
// lowercased -- `record: delivery rows` is `record`, the class the record beat
// writes and delivery-status-tracking.md exempts from review. A title that opens
// with a roster group id (`R12-GOV-metrics: ...`) is `group` (#4510). A title with no
// type and a pull request never fetched are classes of their own, not guesses.
function prClass(f) {
  if (!f) return '(unfetched)'
  if (/^R\d+-[A-Z0-9]/.test(String(f.title ?? ''))) return 'group'
  return /^([a-z]+)(?:\([^)]*\))?!?:/i.exec(String(f.title ?? ''))?.[1].toLowerCase() ?? '(untyped)'
}

// The D13 brief's four lanes over those classes. A class in none is `other`.
const LANES = [
  ['fix and feature', ['fix', 'feat', 'group']],
  ['record and chore', ['record', 'chore']],
  ['bot cycles', ['ci', 'build', 'deps']],
]
const laneOf = (cls) => LANES.find(([, members]) => members.includes(cls))?.[0] ?? 'other'

// THE YIELD, UNDER THE RULE EACH NAME STATES (#1549, D13-s1-01). A merge whose
// first verdict was `merge` and whose head then moved was reviewed again, so
// the share of first verdicts that passed is not the share merged on one
// review. The second was measured by nobody and a first-pass label read the
// first as it. Both print, each named for its rule, over the verdict table's
// own denominator, with the three parts of every later round beside them.
// Pure over `statsHistogram`'s return, like the coverage line.
export function statsRoundsLine({ rounds, coverage }) {
  const n = coverage.verdictPrs.size
  const share = (k) => `${k}/${n}${n ? ` = ${(k / n).toFixed(3)}` : ''}`
  const { reverify, repair, repeat } = rounds
  const later = reverify.entries + repair.entries + repeat.entries
  return `STATS ROUNDS: over the ${n} merged pull request(s) carrying a parsable verdict (posted verdicts only; numbered verdict refs not read here), first-verdict yield ${share(rounds.firstMerge)} (the first verdict was \`merge\`), one-round yield ${share(rounds.oneRound)} (merged on that one verdict, no later parsable one). Of the ${later} parsable verdict(s) after a pull request's first, by the verdict before each: ${reverify.entries} re-verified a head that moved after a \`merge\` (${reverify.prs.size} PR(s), the "${REWORK_KEY}" row), ${repair.entries} repaired after a \`blocked\`, ${repeat.entries} repeated the previous verdict's head. A \`Fix review:\` line outside the grammar is in none of these; each is reported below.`
}

// WHICH ENDPOINT THE WINDOW'S VERDICTS ARRIVED ON (#1471, D13-01), printed
// beside the coverage line. The population it counts is the walk's own. It is the
// parseable verdicts `endpoints` was bumped with inside the same loop that
// builds the table. So it cannot disagree with the rows above it, and a
// refused line stays visible with its endpoint in the `outside the grammar`
// report rather than being folded in here. Both endpoints are named with the
// path the reader asks for, because the finding is that one of them was never
// asked for. A census whose reviews row is zero over a reader that does ask
// means "none were posted", which is a fact about the window.
export function statsEndpointLine(endpoints) {
  const rows = VERDICT_ENDPOINTS.map(({ origin, path }) => {
    const cell = endpoints.get(origin)
    return `${path} (${origin}): ${cell ? cell.entries : 0}`
  })
  return `STATS ENDPOINTS: parsable verdict(s) by the endpoint they arrived on -- ${rows.join('; ')}. Both endpoints are read, so a verdict posted as a review is counted rather than read as a merge that carried none. Only a body's first line is counted; a \`Fix review:\` further down is reported below with its line.`
}

// The line `--stats` prints beside `STATS:` so the window's merge count and the
// histogram's own verdict population are readable side by side (#1406, D13-02). Pure
// over `statsHistogram`'s `coverage` -- the counts the table above it used,
// not a second count taken here -- so the acceptance drives it offline and it
// cannot drift from the rules that produced the table. BOTH numbers print: the
// finding is that a window holding merges the histogram could not classify read
// as a smaller denominator, and one count alone cannot show the gap. The pull
// request list is capped so a large window grows the line by a constant.
const COVERAGE_LIST_CAP = 10
export function statsCoverageLine({ window: total, verdictPrs, noVerdict, unfetched }) {
  const seen = verdictPrs.size
  const missing = noVerdict.length
  const shown = noVerdict.slice(0, COVERAGE_LIST_CAP).map((p) => `#${p}`).join(' ')
  const more = missing > COVERAGE_LIST_CAP ? ` +${missing - COVERAGE_LIST_CAP} more` : ''
  const gap = missing ? `; ${missing} carried none${shown ? ` (${shown}${more})` : ''}` : ''
  const unf = unfetched.length ? `, ${unfetched.length} of them never fetched` : ''
  return `STATS COVERAGE: ${seen} of ${total} merged pull request(s) in the window carried a parsable verdict${gap}${unf}; the histogram's verdict denominator is ${seen}, not the window's merge count`
}

// The coverage gap by class (#2220, D13-s1-01), pure over the same `coverage`:
// per class, the merges carrying none of that class's window, most first.
const coverageCell = ([k, { window: w, noVerdict: n }]) => {
  const more = n.length > COVERAGE_LIST_CAP ? ` +${n.length - COVERAGE_LIST_CAP} more` : ''
  return `${k} ${n.length} of ${w.length}${n.length ? ` (${n.slice(0, COVERAGE_LIST_CAP).map((p) => `#${p}`).join(' ')}${more})` : ''}`
}
export function statsCoverageClassLine({ byClass }) {
  const rows = [...byClass].sort((a, b) => b[1].noVerdict.length - a[1].noVerdict.length || a[0].localeCompare(b[0]))
  return `STATS COVERAGE BY CLASS: merged pull request(s) carrying no parsable verdict, of each class's window, by the title's type -- ${rows.map(coverageCell).join('; ')}`
}
export function statsCoverageLaneLine({ byClass }) {
  const lanes = new Map([...LANES.map(([name]) => name), 'other'].map((name) => [name, { window: [], noVerdict: [] }]))
  for (const [cls, cell] of byClass) for (const part of ['window', 'noVerdict']) lanes.get(laneOf(cls))[part].push(...cell[part])
  return `STATS COVERAGE BY LANE: the same merges under the D13 brief's lanes -- ${[...lanes].map(coverageCell).join('; ')}`
}

// Findings are severity `info`: the acceptance counts every finding by class, so
// these are pinned like any other check, while main() only ever exits non-zero
// on `error`. That is how a reporting mode is made undeletable without being
// made able to fail a job.
export function statsFindings({ prs, fetched, fetchError, classes, blocks = blockClasses(), passing = passingVerdict() }) {
  if (fetchError) {
    return [{
      severity: 'info',
      check: 'stats',
      where: '(github api)',
      message: `could not fetch pull-request bodies and comments: ${fetchError}. Printing no histogram rather than a histogram of zeroes -- a zero meaning "no data" and a zero meaning "no friction" are opposite claims, and only one of them is a reason to relax.`,
    }]
  }
  const { verdicts, friction, rework, unclassified } = statsHistogram(prs, fetched, classes)
  const out = []
  // THE VERDICT ARM IS A TAUTOLOGY ONLY WHEN THE GRAMMAR COLLAPSES TO ONE
  // NON-PASSING KEY (#1041, and #1240's correction). The words the reviewer
  // prompt teaches are two (`merge`, `merge` withheld as passing), but the
  // blocked arm keys on the BLOCK CLASSES the wave script teaches, so the arm
  // informs whenever those classes read. The exclusion survives for the one
  // degraded case that recreates the old shape: VERDICT_CLASSES unreadable,
  // every blocked verdict falling back to `other`, one key, a constant over
  // any active window. The histogram still PRINTS the class and its count
  // either way; only the issue proposal is withheld.
  const nonPassing = [...new Set([
    ...classes.filter((c) => !(passing && c === passing)),
    ...(blocks ?? []),
  ])]
  const verdictArmInforms = nonPassing.length > 1
  for (const [kind, hist] of [['verdict class', verdicts], ['rework', rework], ['friction rule id', friction]]) {
    for (const [k, cell] of [...hist.entries()].sort((a, b) => b[1].prs.size - a[1].prs.size)) {
      const n = cell.prs.size
      if (n < FRICTION_THRESHOLD) continue
      if (kind === 'verdict class' && passing && k === passing) {
        out.push({
          severity: 'info',
          check: 'stats',
          where: '(window)',
          message: `not opened: verdict class "${k}" at ${n} pull request(s) is the passing verdict ${WAVE_SCRIPT} requires before a merge, so this row counts rework nowhere -- a merge verdict re-verifying a head that moved after a \`merge\` is counted on the "${REWORK_KEY}" row, and a repair after a block is on the STATS ROUNDS line. Friction is rework.`,
        })
        continue
      }
      if (kind === 'verdict class' && !verdictArmInforms) {
        out.push({
          severity: 'info',
          check: 'stats',
          where: '(window)',
          message: `not opened: verdict class "${k}" at ${n} pull request(s) is the only non-passing key the grammar can yield -- verdict words ${JSON.stringify(classes)} read from ${WAVE_SCRIPT}, and its block-class half (VERDICT_CLASSES) ${blocks == null ? 'is unreadable, so every blocked verdict collapses onto one key' : `yields only ${JSON.stringify(blocks)}`} -- so any active window clears the threshold. A constant is not a measurement; it is printed and proposes nothing. A readable VERDICT_CLASSES with more than one word makes this arm informative again.`,
        })
        continue
      }
      out.push({
        severity: 'info',
        check: 'stats',
        where: '(window)',
        message: `would open "[policy] recurring friction: ${k}" -- ${kind} at ${n} in this window, threshold ${FRICTION_THRESHOLD}. Counted as DISTINCT pull requests (${cell.entries} entr${cell.entries === 1 ? 'y' : 'ies'} in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.`,
      })
    }
  }
  // THE FAMILY ARM (#1825). Keyed on families AS WELL AS ids, over BOTH maps
  // (see FRICTION_FAMILIES: the mutation siblings are verdict classes, the
  // environment siblings are friction rule ids). The exact-id arms above stay,
  // and a family whose distinct-PR union reaches the threshold fires beside
  // them, keyed `<name> (family)` with the map in the kind, so the filing
  // lane's exact-title match never collides with an id row. At most one line
  // per family per map, on the occasions no member's own line counts
  // (statsFamilies): a member already over threshold fires its id line above. And
  // the family neither doubles it nor reaches the threshold by re-counting
  // it (#2410). Also, one pull request blocked by two siblings is one occasion. The
  // message shape is the one `friction_issues.mjs`'s WOULD_OPEN_RE parses:
  // kind, count, threshold.
  for (const [kind, hist] of [['verdict family', verdicts], ['friction family', friction]]) {
    for (const fam of statsFamilies(hist, kind === 'verdict family' ? derivedInput(blocks, passing) : null)) {
      const n = fam.prs.size
      if (n < FRICTION_THRESHOLD) continue
      out.push({
        severity: 'info',
        check: 'stats',
        where: '(window)',
        message: `would open "[policy] recurring friction: ${fam.name} (family)" -- ${kind} at ${n} in this window, threshold ${FRICTION_THRESHOLD}. The family folds the sibling keys the exact ids split across (FRICTION_FAMILIES), counted as DISTINCT pull requests across them (${fam.entries} entr${fam.entries === 1 ? 'y' : 'ies'} in all)${fam.filed.length ? `, less the ${fam.union - n} that ${fam.filed.join(', ')} already file${fam.filed.length === 1 ? 's' : ''} on ${fam.filed.length === 1 ? 'its' : 'their'} own line` : ''}; it fires once, whatever its members do alone. Not opened here: a seat measures and files, a report does not.`,
      })
    }
  }
  for (const u of unclassified) {
    out.push({
      severity: 'info',
      check: 'stats',
      where: '(window)',
      message: `verdict comment outside the grammar in ${WAVE_SCRIPT} (${classes.join(', ')}): ${u}`,
    })
  }
  return out
}

// --sunset. Three ways a rule outlives its reason, and one guard that is more
// important than any of them.
const REFUSED_BY_RE = /REFUSED BY\s+`?([A-Za-z0-9_./-]+)`?/g
const SUNSET_MARKER_RE = /SUNSET:\s*(\d{4}-\d{2}-\d{2})/g
const HONOUR_RE = /HONOUR:\s*`?([A-Za-z0-9_.:#-]+)`?/g
// A detector is a script something can run. A rule that names one is not prose.
const DETECTOR_TOKEN_RE = /(?<![\w./-])((?:tests|tools|\.claude|\.github)\/[A-Za-z0-9_./-]+\.(?:py|mjs|js|sh|yml))\b/g

function detectorExists(token, rel) {
  if (resolvePathToken(token)) return true
  return !token.includes('/') && symbolElsewhere(token, rel)
}

// THE MARKER CENSUS (#1469, D11-03), printed beside the corpus count. All three
// arms of this class fire on a MARKER a rule declares for itself -- `REFUSED BY
// <detector>`, `SUNSET: <date>`, `HONOUR: <id>`. So the class can name a rule
// that has outlived its reason. It names none where no rule declares one. No
// policy file in this corpus carries any of the three, and `proposed (0) held
// (0)` on its own then prints in the shape of a measurement over a swept corpus. A
// reader cannot tell "no rule has expired" from "this class has nothing to
// read". This line states what the zero is a zero OF and moves the moment a
// marker lands, which is what makes it a census rather than a caption. The count
// is taken over the same rows `checkSunset` walks, with the same three regexes,
// so the two cannot disagree about what a marker is.
const SUNSET_MARKERS = [
  ['REFUSED BY', REFUSED_BY_RE],
  ['SUNSET:', SUNSET_MARKER_RE],
  ['HONOUR:', HONOUR_RE],
]

export function sunsetMarkerLine(rows) {
  let declared = 0
  const counts = SUNSET_MARKERS.map(([name, re]) => {
    let n = 0
    for (const { text } of rows) {
      // matchAll clones the regex WITH its lastIndex, so it must be reset here:
      // these three are shared with `checkSunset` and are left mid-walk there.
      re.lastIndex = 0
      n += [...String(text ?? '').matchAll(re)].length
    }
    declared += n
    return `${name} ${n}`
  })
  const reading = declared
    ? `${declared} marker(s) declared, so this class has a population in these files`
    : 'no marker is declared in these files, so the (0) counts below are the PARTICIPATION zero -- this class has nothing to read here, which is not the same as a corpus swept clean'
  return `SUNSET MARKERS: ${rows.length} policy file(s) scanned; ${counts.join(', ')} -- ${reading}`
}

// `frictionIds` null means the friction data could not be fetched. Every class
// that argues FROM ABSENCE is then withheld -- "no friction recorded" and "no
// friction measurable" are the same opposite-claims pair --record guards
// against, and proposing a sunset on the second would retire a live rule.
function checkSunset(rows, { friction, fires, today }) {
  const out = []
  const day = today.toISOString().slice(0, 10)
  for (const { file, text } of rows) {
    const lines = String(text ?? '').split('\n')
    lines.forEach((line, i) => {
      const where = `${file}:${i + 1}`

      // 1. Prose whose REFUSED BY names a detector that exists. The detector is
      //    the enforcement; the prose is a second copy of it, and two copies of
      //    one obligation drift apart -- the same argument the duplicates check
      //    makes within the corpus.
      REFUSED_BY_RE.lastIndex = 0
      let m
      while ((m = REFUSED_BY_RE.exec(line))) {
        if (!detectorExists(m[1], file)) continue
        out.push({
          severity: 'info', check: 'sunset', propose: true, where,
          message: `prose rule is REFUSED BY \`${m[1]}\`, which exists. Cut the prose and keep the detector; a rule enforced twice is a rule that will disagree with itself.`,
        })
      }

      // The detector guard, applied to the two classes below. A rule that names
      // a detector with no recorded fire is NOT proposed for sunset. A detector
      // that never fired may be working, and retiring it is how the defect it
      // was written for comes back with nothing left to catch it.
      DETECTOR_TOKEN_RE.lastIndex = 0
      const named = [...line.matchAll(DETECTOR_TOKEN_RE)].map((d) => d[1])
      const quiet = named.filter((d) => !fires.has(d))

      // 2. An explicit SUNSET: marker whose date has passed.
      SUNSET_MARKER_RE.lastIndex = 0
      while ((m = SUNSET_MARKER_RE.exec(line))) {
        if (m[1] >= day) continue
        if (quiet.length) {
          out.push({
            severity: 'info', check: 'sunset', propose: false, where,
            message: `held past its SUNSET: ${m[1]} marker: it names \`${quiet[0]}\`, a detector with zero recorded fires. A detector that never fired may be working, so it is not proposed for sunset on silence alone.`,
          })
          continue
        }
        out.push({
          severity: 'info', check: 'sunset', propose: true, where,
          message: `past its SUNSET: ${m[1]} marker (today ${day}). The rule named its own expiry; honour it or move the date deliberately.`,
        })
      }

      // 3. An honour rule -- one nothing mechanical checks -- with no friction
      //    and no incident reference over the window.
      HONOUR_RE.lastIndex = 0
      while ((m = HONOUR_RE.exec(line))) {
        const id = m[1]
        if (friction == null) {
          out.push({
            severity: 'info', check: 'sunset', propose: false, where,
            message: `honour rule \`${id}\` not evaluated: no friction data for this window, and absence of data is not absence of friction.`,
          })
          continue
        }
        // Through the same normalization the histogram keys with: the friction
        // map is now keyed on the policy FILE an entry names, so an honour rule
        // written as a bare rule id would otherwise miss its own friction. It would
        // be proposed for sunset while the window was recording it.
        if (friction.has(id) || friction.has(frictionKey(id))) continue
        if (/#\d+/.test(line)) continue
        if (quiet.length) {
          out.push({
            severity: 'info', check: 'sunset', propose: false, where,
            message: `held honour rule \`${id}\`: it names \`${quiet[0]}\`, a detector with zero recorded fires. A detector that never fired may be working.`,
          })
          continue
        }
        out.push({
          severity: 'info', check: 'sunset', propose: true, where,
          message: `honour rule \`${id}\` recorded no friction and cites no incident over this window. It costs every seat a read and refuses nothing measurable.`,
        })
      }
    })
  }
  return out
}

// ---------------------------------------------------------------------------
// The GitHub read. Nothing derived from a pull-request title, body or comment is
// ever interpolated into a command: every one of those is a JSON value parsed
// out of curl's stdout. URL interpolations are the repository slug, commit SHAs from git
// and pull-request numbers already matched as `\d+`, and execFileSync passes argv directly with no
// shell between it and curl. The token goes in on stdin as a curl -K config
// rather than in argv, where any process on the runner can read it.

function repoSlug() {
  const url = git(['remote', 'get-url', 'origin'], { allowFail: true }).trim()
  const m = url.match(/github\.com[:/]([^/\s]+)\/(.+?)(?:\.git)?$/)
  return m ? `${m[1]}/${m[2]}` : null
}

// The credential is a PARAMETER rather than a second read of `GITHUB_TOKEN`,
// because the red-history walk below reads through `ghCredential()`. A gate
// that predicts one credential while the fetch uses another refuses a read it
// had already announced as available. Defaulted, so every caller that predates
// the parameter keeps exactly today's source and today's message.
//
// ONE FAILED READ IN SEVERAL HUNDRED VOIDED A WINDOW (#4508), so a curl failure
// or a 5xx is asked once more after a pause; a 4xx is an answer and is not. The
// count prints on the STATS line, so a window that needed it says so. What a
// caller may stand in for is the program run, never its sorted answer: a fixture
// that hands over `transient` pins the retry and not the rule that sets it.
const GH_RETRY_PAUSE_MS = 2000
let ghRetries = 0
const pauseMs = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms)
function ghGet(pathname, token = process.env.GITHUB_TOKEN, run = execFileSync, pause = pauseMs) {
  if (!token) return { ok: false, why: 'GITHUB_TOKEN is not set' }
  const first = curlGet(pathname, token, run)
  if (!first.transient) return first
  ghRetries += 1
  pause(GH_RETRY_PAUSE_MS)
  return curlGet(pathname, token, run)
}

function curlGet(pathname, token, run) {
  let raw
  try {
    raw = run('curl', ['-sS', '-w', '\n%{http_code}', '-K', '-', 'https://api.github.com' + pathname], {
      input:
        `header = "Authorization: Bearer ${token}"\n` +
        'header = "Accept: application/vnd.github+json"\n' +
        'header = "X-GitHub-Api-Version: 2022-11-28"\n',
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
    })
  } catch (e) {
    return { ok: false, transient: true, why: `curl failed (${String(e.message).slice(0, 120)})` }
  }
  const cut = raw.lastIndexOf('\n')
  const code = raw.slice(cut + 1).trim()
  if (code !== '200') return { ok: false, transient: /^5\d\d$/.test(code), why: `HTTP ${code} from ${pathname}` }
  try {
    return { ok: true, data: JSON.parse(raw.slice(0, cut)) }
  } catch {
    return { ok: false, why: `unparseable JSON from ${pathname}` }
  }
}

// Returns {fetched, fetchError}. ANY failure aborts into fetchError rather than
// yielding a partial map: a histogram over the pull requests that happened to
// answer is a claim about the window that the window did not make.
//
// BOTH ENDPOINTS A VERDICT CAN ARRIVE ON (#1471, D13-01). The reviewer contract
// defines a verdict as a comment OR a review, and this read asked for the pull
// request and its issue comments only. So a verdict posted as a review was
// invisible rather than unweighted. And `statsCoverageLine` reported that merge
// as one that carried none. `/pulls/<n>/reviews` is fetched here, and the two
// lists reach the walk as one stream. The cost is one request per pull request
// per window, counted by endpoint class in the D13 harness that drove this read.
//
// EXPORTED for one reason, the same one `statsCoverageLine` carries: the read is
// the half no assertion over `statsHistogram` can reach. So a check drives this
// with a stub `curl` first on PATH and reads the ledger it leaves. That is
// how the finding measured it.
export function fetchWindow(prs) {
  const slug = repoSlug()
  if (!slug) return { fetched: new Map(), fetchError: 'no github remote on origin' }
  const fetched = new Map()
  for (const { pr } of prs) {
    const body = ghGet(`/repos/${slug}/pulls/${pr}`)
    if (!body.ok) return { fetched: new Map(), fetchError: body.why }
    const comments = ghGet(`/repos/${slug}/issues/${pr}/comments?per_page=100`)
    if (!comments.ok) return { fetched: new Map(), fetchError: comments.why }
    const reviews = ghGet(`/repos/${slug}/pulls/${pr}/reviews?per_page=100`)
    if (!reviews.ok) return { fetched: new Map(), fetchError: reviews.why }
    fetched.set(pr, {
      body: body.data?.body ?? '',
      title: body.data?.title ?? '',
      comments: Array.isArray(comments.data) ? comments.data : [],
      reviews: Array.isArray(reviews.data) ? reviews.data : [],
    })
  }
  return { fetched, fetchError: null }
}

// `fetchWindow` through the window cache: a cached read serves only when it
// holds every pull request asked for. A failed fetch writes its empty map over it.
function fetchWindowShared(prs, since, cacheFile, fetch = fetchWindow) {
  const cached = readWindowCache(cacheFile, since).prReads
  if (cached && prs.every(({ pr }) => Object.hasOwn(cached, pr))) {
    return { fetched: new Map(prs.map(({ pr }) => [pr, cached[pr]])), fetchError: null, fromCache: true }
  }
  const out = fetch(prs)
  writeWindowCache(cacheFile, since, { prReads: Object.fromEntries(out.fetched) })
  return { ...out, fromCache: false }
}

// A detector "fires" if the ledger records a defect naming it, or the window's
// friction does. That is a deliberately generous reading: it errs toward keeping
// a rule, and the guard it feeds is one-sided by design.
function detectorFires(friction) {
  const fires = new Set()
  for (const e of knownBad().entries ?? []) {
    const key = typeof e === 'string' ? e : e.key
    DETECTOR_TOKEN_RE.lastIndex = 0
    for (const m of String(key).matchAll(DETECTOR_TOKEN_RE)) fires.add(m[1])
  }
  for (const id of friction?.keys() ?? []) {
    DETECTOR_TOKEN_RE.lastIndex = 0
    for (const m of String(id).matchAll(DETECTOR_TOKEN_RE)) fires.add(m[1])
  }
  return fires
}

// ---------------------------------------------------------------------------
// The known-bad list. This linter lands on a corpus that already fails it, so
// today's failures are recorded once and suppressed. Two properties make that
// a ratchet rather than an amnesty. A finding NOT on the list is an error, so
// the corpus can never get worse. And an entry that no longer fires is an
// error too, so a fix must delete its entry and the list can only shrink.
// `ledger-growth` refuses a key or a count the merge base's ledger did not hold.

const KNOWN_BAD_FILE = 'dev/governance/config/policy_known_bad.json'

function knownBad() {
  const raw = read(KNOWN_BAD_FILE)
  return raw ? JSON.parse(raw) : { entries: [] }
}

// #361 fixed exactly this defect in `tests/structure.py`: a re-record only ever
// happens on a branch, and a branch commit is rewritten by the next amend and
// deleted by the squash that lands it. So a HEAD stamp names a commit no later
// reader can resolve. The countermeasure written for it -- an AST pin in
// `tests/features.py` -- was aimed at THAT FILE rather than at the property, so
// it did not travel, and this file reproduced the defect with the fix already in
// the tree. The committed value was `513a4c1`, a branch head that reached main
// in no form.
//
// The merge base is the fix in both files. It is on `origin/main` while the
// branch is open and stays on it after the squash, which is the whole property:
// a provenance SHA a reader can resolve.
function recordedAtSha() {
  return git(['merge-base', 'origin/main', 'HEAD'], { allowFail: true }).trim() || null
}

// Reachability from `origin/main`, not from HEAD. From HEAD is the assertion
// that cannot fail at the moment the defect is made: a HEAD stamp is trivially
// reachable from the HEAD that wrote it, and only stops resolving later, on
// somebody else's clone. From main it fails on the pull request that stamped it.
let provenanceShaSource = () => {
  const raw = read(KNOWN_BAD_FILE)
  return raw == null ? null : JSON.parse(raw).recorded_at
}

function checkProvenance() {
  const sha = provenanceShaSource()
  if (sha === null) return []
  const f = (message) => [{ severity: 'error', check: 'provenance', where: KNOWN_BAD_FILE, message }]
  if (!sha) return f('no `recorded_at`, so the ledger records no state it was measured against')
  // A clone with no `origin/main` cannot answer, and answering "unreachable"
  // there would refuse every pull request for the checkout's shape rather than
  // for the file's content. Said out loud rather than returning silently: a
  // check that skips without saying so reads exactly like one that passed.
  if (!git(['rev-parse', '--verify', '--quiet', 'origin/main'], { allowFail: true }).trim()) {
    console.log(`  skip     provenance             origin/main is not in this clone, so ${sha.slice(0, 7)} cannot be resolved`)
    return []
  }
  // EXIT 1 IS THE ANSWER; ANYTHING ELSE IS THE ABSENCE OF ONE. `--is-ancestor`
  // exits 1 for "no" and 128 when it cannot look -- an object the clone does
  // not have, which is what a shallow clone reports for a perfectly good SHA. A
  // bare catch read both as "no" and turned every shallow clone with an
  // origin/main ref into a false refusal.
  try {
    execFileSync('git', ['merge-base', '--is-ancestor', sha, 'origin/main'], { cwd: ROOT, stdio: 'ignore' })
    return []
  } catch (e) {
    // EXIT 1 IS THE ANSWER ONLY IN A CLONE THAT CAN WALK THE WHOLE GRAPH. The
    // env-matrix's first CI run found the case the arm below did not cover: a
    // clone holding every object but marked shallow at a commit AT OR ABOVE
    // origin/main. There, the walk from origin/main stops at the boundary before
    // reaching a perfectly good SHA and answers 1 -- "no" -- rather than 128. Where
    // the boundary lands is the whole difference, not the git version: CI
    // checks out the pull request's merge commit, whose first parent IS
    // origin/main. So the matrix's HEAD~1 graft sits exactly there. A branch
    // tip's HEAD~1 sits above origin/main and the walk succeeds. One git, both
    // shapes, opposite answers -- reproduced on this box from a synthetic merge
    // commit. So shallowness is asked on BOTH error paths: a "no" git could not
    // have established is not a refusal, and rule 5 of decisions/0003 says to
    // say so rather than go silent or -- worse -- refuse.
    const shallowOnNo = e.status === 1 && git(['rev-parse', '--is-shallow-repository'], { allowFail: true }).trim() === 'true'
    if (shallowOnNo) {
      console.log(`  skip     provenance             this clone is shallow, so git's "not an ancestor" for ${sha.slice(0, 7)} may be the boundary, not the graph`)
      return []
    }
    if (e.status !== 1) {
      // EXIT 128 IS TWO ANSWERS, and the first version of this arm took both
      // for the same one. It means "this clone is shallow, so I cannot walk
      // that far" AND "no object with that name exists here" -- and the second
      // is a REFUSAL, not an absence of one. A ledger naming a SHA nothing ever
      // carried is precisely the defect this check is for. Measured by the #616
      // review: `recorded_at: deadbee` refused before that arm and skipped
      // after it. `--is-shallow-repository` is the one call that separates them,
      // and it is asked only on the error path, so it costs nothing on a healthy
      // run. Rule 5 of decisions/0003 says report rather than go silent; the
      // section under it says do not report a refusal you have not established.
      const shallow = git(['rev-parse', '--is-shallow-repository'], { allowFail: true }).trim() === 'true'
      if (!shallow) {
        return f(`\`recorded_at\` is ${sha.slice(0, 7)}, which no object in this clone carries at all. A ledger stamped from a branch head names a SHA the squash deletes; regenerate with --record-known-bad, which stamps the merge base`)
      }
      console.log(`  skip     provenance             this clone is shallow, so git cannot say whether ${sha.slice(0, 7)} is an ancestor of origin/main`)
      return []
    }
    return f(`\`recorded_at\` is ${sha.slice(0, 7)}, which is not reachable from origin/main. A branch head is rewritten by the next amend and deleted by the squash that lands it; regenerate with --record-known-bad, which stamps the merge base`)
  }
}

// The key deliberately drops line numbers, in `where` and inside the message. An
// entry keyed on one stops matching the moment a line is added above it,
// and the ratchet then reports the entry as fixed while the defect is still
// there -- the silent drain this list exists to prevent. The cost is that
// several occurrences of one defect class in one file collapse to a single
// entry, so the entry survives until the last is fixed. That errs toward
// keeping an entry too long, never toward dropping a live defect.
function keyOf(f) {
  const where = f.where.replace(/:\d+$/, '')
  const message = f.message.replace(/:\d+\b/g, ':N').slice(0, 60)
  return `${f.check}|${where}|${message}`
}

// Classes the ledger may never suppress. The list freezes defects the corpus
// already HAS, so they can be drained; these two are not that. A budget breach
// is something the change in front of you just did, and a policy file no check
// reads is not a state to record and live with. Recording either turns a
// refusal into a note, which is the failure the whole ratchet is against --
// measured: with both live, `--record-known-bad` then a re-run gave `TOTAL: 0`
// and exit 0. `provenance`
// joins them for the same reason: a ledger whose own recorded_at
// resolves to nothing is not a defect to freeze and drain, and freezing it is
// self-referential -- the ledger would be recording that the ledger is wrong. The
// first `--record-known-bad` after this check landed did exactly that,
// entering the finding one run before the re-record fixed it. `named-docs`
// joins them for the reason `ratchet-budgets.md` gives about caps:
// an ESCAPE recordable as a known defect is not a closure. The ledger is the
// right instrument for a citation that has rotted; it is the wrong one for a
// document sitting outside every cap, because recording it makes the corpus
// smaller by agreement rather than by measurement. `citation-presence`
// joins them on the same ground one axis over: recording
// "this exclusion lost the citation that earned it" as a known defect leaves the
// unearned exclusion standing, which is the destination the check exists to close.
const NEVER_SUPPRESSED = new Set(['budgets', 'coverage', 'provenance', 'named-docs', 'citation-presence', 'ledger-growth'])

// RECORD_KEY marks the ledger entries belonging to the `record` class. They are
// scoped OUT of the default run and IN to `--record`, in both directions: a
// default run does not read merged history. So without the scope every record
// entry would report "no longer fires" on a corpus that is fine. And a --record
// run measures nothing else, so without it every other entry would.
const RECORD_KEY = (k) => k.startsWith('record|')

// Swapped by the acceptance for a synthetic ledger.
let knownBadSource = () => knownBad()

// The ledger at a commit. An absent file is an empty ledger, so everything in the head's is growth.
function ledgerAt(rev) {
  if (!git(['ls-tree', '--name-only', rev, '--', KNOWN_BAD_FILE]).trim()) return { entries: [] }
  return JSON.parse(git(['show', `${rev}:${KNOWN_BAD_FILE}`]))
}

// The merge base's ledger. `null` when there is no merge base.
let ledgerBaseSource = () => {
  if (!git(['rev-parse', '--verify', '--quiet', 'origin/main'], { allowFail: true }).trim()) return null
  const base = git(['merge-base', 'origin/main', 'HEAD'], { allowFail: true }).trim()
  return base ? ledgerAt(base) : null
}

// Head ledger against the merge base's: no new key, no larger count, except a
// renamed policy file (same check and message, one removed key per new one).
function ledgerGrowthOverTree() {
  return ledgerGrowth(knownBadSource())
}

function ledgerGrowth(head) {
  const base = ledgerBaseSource()
  if (!base) {
    console.log(`  skip     ledger-growth          no merge base with origin/main, so growth cannot be measured`)
    return []
  }
  const table = (doc) => new Map((doc.entries ?? []).map((e) => (typeof e === 'string' ? [e, 1] : [e.key, e.count ?? 1])))
  const was = table(base)
  const now = table(head)
  const unplaced = (k) => { const [check, , ...message] = k.split('|'); return [check, ...message].join('|') }
  const removed = [...was.keys()].filter((k) => !now.has(k))
  const out = []
  for (const [k, count] of now) {
    if (was.has(k) && count <= was.get(k)) continue
    if (!was.has(k)) {
      const i = removed.findIndex((r) => unplaced(r) === unplaced(k) && count <= was.get(r))
      if (i >= 0) { removed.splice(i, 1); continue }
    }
    out.push({
      severity: 'error',
      check: 'ledger-growth',
      where: KNOWN_BAD_FILE,
      message: `${was.has(k) ? `count grew ${was.get(k)} -> ${count}` : `new entry (${count})`} against the merge base: ${k}. The list may only shrink; fix the finding.`,
    })
  }
  return out
}

function applyKnownBad(findings, keyFilter = (k) => !RECORD_KEY(k)) {
  const kb = knownBadSource()
  // Entries are {key, count}. A bare string is read as one occurrence, so an
  // older file still parses rather than silently suppressing everything.
  const recorded = new Map()
  for (const e of kb.entries ?? []) {
    const key = typeof e === 'string' ? e : e.key
    if (!keyFilter(key)) continue
    recorded.set(key, typeof e === 'string' ? 1 : e.count ?? 1)
  }

  const live = new Map()
  const out = []
  for (const f of findings) {
    if (NEVER_SUPPRESSED.has(f.check)) {
      out.push(f)
      continue
    }
    const k = keyOf(f)
    if (!live.has(k)) live.set(k, [])
    live.get(k).push(f)
  }

  let suppressed = 0
  let occurrences = 0
  for (const [k, group] of live) {
    if (!recorded.has(k)) {
      out.push(...group)
      continue
    }
    const want = recorded.get(k)
    const got = group.length
    if (got > want) {
      // THE POINT OF THE COUNT. Keys drop line numbers so an entry survives an
      // edit above it -- but that also made every occurrence of one class in one
      // file share an entry. So a NEW `gh pr` line in a file that already had one
      // landed on a suppressed key and passed. The corpus could get worse in
      // silence, which is the mirror of the defect the normalisation fixed.
      out.push({
        severity: 'error',
        check: 'known-bad',
        where: KNOWN_BAD_FILE,
        message: `${got} occurrence(s) of a recorded defect, ${want} recorded: ${k}. The list may only shrink; fix the new one.`,
      })
    } else if (got < want) {
      out.push({
        severity: 'error',
        check: 'known-bad',
        where: KNOWN_BAD_FILE,
        message: `${got} occurrence(s) left of ${want} recorded: ${k}. Re-record with --record-known-bad, or the headroom lets it come back unseen.`,
      })
    }
    occurrences += Math.min(got, want)
    suppressed++
  }
  for (const k of recorded.keys()) {
    if (live.has(k)) continue
    out.push({
      severity: 'error',
      check: 'known-bad',
      where: KNOWN_BAD_FILE,
      message: `entry no longer fires: ${k}. It was fixed, so delete the entry; the list may only shrink.`,
    })
  }
  return { live: out, suppressed, occurrences, total: recorded.size }
}

// `--list`'s registry. `cmdList` iterates THIS array, a different registry from
// `CORPUS_CHECK_NAMES` above: the names there decide what RUNS over the corpus,
// the entries here decide what a seat asking `--list` can DISCOVER. The two
// drifted once. The checks `orphan-caps`, `row-freeze` and `rule-binding` ran on every
// pull request while `--list` never named them (#1137). So each entry that
// lists a wired check carries `fn`, the production function it stands for, and
// `assertAcceptance` holds both directions of that correspondence.
//
// WHY `fn` IS CARRIED RATHER THAN DERIVED. The two names do not follow from each
// other's spelling in general -- `coverageOverTree` reports as `coverage`,
// `orphanCapsOverTree` as `orphan-caps`. And a regex over this source that
// re-derives one from the other is the defect the corpus list's own comment
// names. `fn` is the correspondence stated where it is read. An entry with no
// `fn` is a check outside the corpus sweep: the `lintFile` pass (`citations`,
// `counts`, `no-gh`), the body contract (`pr-body`), or a loop-mode output.
const CHECKS = [
  { name: 'citations', arm: 'checkCitations', what: 'paths, path:line and symbols in policy prose resolve', fixture: 'fixtures/policy-rot/citations.md' },
  { name: 'counts', arm: 'checkCounts', what: 'a literal count matches its derivation', fixture: 'fixtures/policy-rot/counts.md' },
  { name: 'no-gh', arm: 'checkNoGh', what: 'no `gh <verb>` outside the MCP mapping table', fixture: 'fixtures/policy-rot/no-gh.md' },
  { name: 'budgets', fn: 'checkBudgets', what: 'a policy file may shrink, never grow past its cap', fixture: 'fixtures/policy-rot/budgets.md' },
  { name: 'orphan-caps', fn: 'orphanCapsOverTree', what: 'a recorded cap whose file no policy glob matches', fixture: '(driven in assertAcceptance)' },
  { name: 'index', fn: 'checkIndex', what: 'CLAUDE.md names every policy file, and every file it names exists', fixture: 'fixtures/policy-rot/index.md' },
  { name: 'duplicates', fn: 'checkDuplicates', what: 'no 12-word run shared between two policy files', fixture: 'fixtures/policy-rot/dup-a.md' },
  { name: 'pr-body', arm: 'checkPrBody', what: 'a body carries its evidence sections, at the head CI ran', fixture: 'fixtures/policy-rot/prepr/' },
  { name: 'named-docs', fn: 'namedDocsOverTree', what: 'a document the corpus names but no cap measures', fixture: '(driven in assertAcceptance)' },
  { name: 'citation-presence', fn: 'citationPresenceOverTree', what: 'a citation that earned a CORPUS_EXCLUDED line is still there', fixture: '(driven in assertAcceptance)' },
  { name: 'coverage', fn: 'coverageOverTree', what: 'every file in a policy directory is matched by a glob', fixture: '(a probe file, see assertAcceptance)' },
  { name: 'provenance', fn: 'checkProvenance', what: "the known-bad ledger's recorded_at resolves from origin/main", fixture: '(driven in assertAcceptance)' },
  { name: 'required-contexts', fn: 'requiredContextsOverTree', what: 'the corpus\'s required-context literals and recorded shape match the live ruleset', fixture: '(driven in assertAcceptance; live state, never fixtures, in production)' },
  { name: 'row-freeze', fn: 'rowFreezeOverPlan', what: 'the plan\'s delivery table stays within its frozen row and anchor counts', fixture: '(driven in assertAcceptance)' },
  { name: 'rule-binding', fn: 'ruleBindingOverTree', what: 'every `paths:` glob matches a tracked file, every capped policy file is bound by a rule, and every live carry destination by finding-propagation', fixture: '(driven in assertAcceptance)' },
  { name: 'ledger-growth', fn: 'ledgerGrowthOverTree', what: "the known-bad ledger holds nothing its merge base's did not", fixture: '(driven in assertAcceptance)' },
  { name: 'record', arm: 'checkRecord', what: 'every merged pull request has a disposition (refuses)', fixture: 'fixtures/policy-loop/merged-subjects.txt' },
  { name: 'render', arm: 'checkRender', what: 'disposition documents render with the same structure as their source', fixture: 'fixtures/policy-loop/render-cells-rotten.md' },
  { name: 'stats', arm: 'statsFindings', what: 'verdict and friction histograms, and what they would open', fixture: 'fixtures/policy-loop/pr-payloads.json + friction-keys.json' },
  { name: 'sunset', arm: 'checkSunset', what: 'rules that have outlived the reason they were written', fixture: 'fixtures/policy-loop/sunset-rules.md' },
]

function lintFile(rel, derived) {
  const text = read(rel)
  if (text == null) return [{ severity: 'error', check: 'citations', where: rel, message: 'unreadable' }]
  return [...checkCitations(rel, text), ...checkCounts(rel, text, derived), ...checkNoGh(rel, text)]
}

function lintFileGuarded(rel, derived) {
  try {
    return lintFile(rel, derived)
  } catch (e) {
    return [{ severity: 'error', check: '(driver)', where: rel, message: `linter threw: ${e.message}` }]
  }
}

function printFindings(findings) {
  const byFile = new Map()
  for (const f of findings) {
    const k = f.where.split(':')[0]
    if (!byFile.has(k)) byFile.set(k, [])
    byFile.get(k).push(f)
  }
  for (const [file, fs_] of [...byFile.entries()].sort()) {
    console.log(`\n${file}`)
    for (const f of fs_) console.log(`  ${f.severity.toUpperCase().padEnd(7)} [${f.check}] ${f.where}: ${f.message}`)
  }
}

// The acceptance. Each fixture states the errors its class must still produce;
// a class deleted in silence turns this red even on a clean tree. A
// count per CLASS is not enough, and the first version of this file proved it:
// `budgets: 2` was satisfied by two "no line cap recorded" errors alone. So the
// over-cap refusal (the half that actually ratchets prose) could be deleted
// with the acceptance still green. `citations: 3` was satisfied without any
// fixture citing an out-of-range line, so the whole path:line remediation was
// deletable too. Each entry may therefore also pin SUB-CLAIMS: a message
// substring that must appear at least once.
const REQUIRED_ROT = {
  citations: {
    count: 5,
    must: [
      'not in the tree',                 // a path that does not resolve
      'runs past',                       // path:line beyond the file's length
      'no tracked tool prints it',       // a quoted output line (I5)
    ],
  },
  counts: { count: 13, must: ['for the cap on'] },  // two literal counts, one stated cap per regex shape, one per glue word, the number-first form, and one in the loop fixture
  table: { count: 1, must: ['ends the table here'] },
  render: {
    count: 4,
    must: [
      'different cell count from its header',
      'pipe-block(s) with a delimiter',
      'renders as ordinal',
      'does not resolve to a pull request or issue',
    ],
  },
  'no-gh': { count: 3, must: ['prints only the LATEST run', 'no gh binary exists'] },
  duplicates: { count: 1 },
  budgets: {
    count: 3,
    must: [
      'no line cap recorded',            // an unclassified policy file
      'lines exceeds its cap',           // the one-sided ratchet itself
      'tokens across its lines',         // the per-file size cap beside it (D11-s2-01)
    ],
  },
  'pr-body': {
    count: 9,
    must: [
      'section. Every one is content',   // a heading that is missing outright
      'no `## Figures` section',         // the figures section specifically, pinned by name
      'is empty. Write the evidence',    // a heading with nothing under it
      'does not name',                   // the body's head is not the head CI ran
      'is not in the tree. A carry',     // a forward-carry destination that is gone
      'does not parse',                  // an unreadable friction line
      'does not parse: "- a second bullet',  // a bullet after a labelled entry opens an entry; it is not folded
      'does not parse: "`budgets`: `annoying`',  // a class outside the five is refused, not read as an id
      'id `budgets` names no policy file',  // a parsed id no policy file closes (#3766)
      'is red and',                      // a red check the body never names
      "carries a tool's attribution",    // a footer or session link (R10-FLY-NO-FOOTERS)
    ],
  },
  index: {
    count: 2,
    must: [
      'which is not in the tree',        // the index names a file that is gone
      'does not name',                   // a policy file the index omits
    ],
  },
  // The three loop modes. `mustNot` is here because `count` is a MINIMUM, and
  // the anchoring of MERGE_SUBJECT_RE is a claim about what must NOT be
  // collected: `count: 2` alone is satisfied by three findings, including the
  // one an unanchored regex would invent for the issue number in a commit
  // scope. Over-firing is the failure mode this whole mode has to avoid, so it
  // is pinned as a failure rather than left to a count that cannot see it.
  record: {
    count: 2,
    must: ['no disposition in the plan of record'],
    // The phrase the finding uses for the number it COLLECTED. Matching bare
    // "#8888" would be satisfied by the subject the message echoes back, which
    // is the rotten subject itself and proves nothing about the regex.
    mustNot: ['merged pull request #8888'],
  },
  stats: {
    count: 19,
    must: [
      // The rule id at threshold, keyed on the FILE the entry names: the
      // fixture writes it `CLAUDE.md#budgets`, and a fragment names a section
      // of a document rather than a second document.
      'would open "[policy] recurring friction: CLAUDE.md" --',
      'is the passing verdict',                                       // the class that is not rework
      'outside the grammar in .claude/workflows/web-fix-wave.js',     // the grammar drifting
      'could not fetch pull-request bodies and comments',             // the opposite-claims guard
      // #1240 (D13-03): the verdict arm keys blocked verdicts by the FULL
      // grammar -- the block classes VERDICT_CLASSES teaches -- instead of one
      // constant `blocked` key. The tautology exclusion now fires only when
      // VERDICT_CLASSES is unreadable, and that degraded arm is driven in
      // tests/entities.py. The three witnesses live in
      // fixtures/policy-loop/friction-keys.json, one per pull request: a
      // TAUGHT class word keys itself, an UNtaught word is its own row
      // (never folded into `other`), and a bare `blocked <sha>` routes to
      // `other`. The sha-less `blocked —` lines in both fixtures are the
      // outside-grammar rows above.
      'would open "[policy] recurring friction: null-control"',
      'would open "[policy] recurring friction: harness-typo"',
      'would open "[policy] recurring friction: other"',
      // fixtures/policy-loop/friction-keys.json. Three spellings of one rule
      // over three pull requests collapse to one key at 3 distinct PRs...
      'would open "[policy] recurring friction: dev/governance/rules/gate-scoping.md"',
      // ...a section-qualified spelling goes with its stem...
      'would open "[policy] recurring friction: .claude/skills/steward/SKILL.md"',
      // ...and the null control on that suffix rule: two ids that each resolve
      // in their own right stay two keys, at 3 apiece rather than one at 6.
      'would open "[policy] recurring friction: dev/governance/rules/defect-root-cause.md"',
      'would open "[policy] recurring friction: dev/governance/roles/root-cause.md"',
      // ...and the role-name carve-out, both directions. A BARE role name is
      // the seat, not the seat's contract -- it files under its own text...
      'would open "[policy] recurring friction: orchestrator"',
      'would open "[policy] recurring friction: fixer-dispatch"',
    ],
    // The fixture puts the passing class OVER the threshold on purpose, so the
    // first of these is a pin and not a vacuous one: without the exclusion the
    // same window produces that line. The rest are the three ways the keying
    // was wrong -- a verdict key that could only ever be `blocked`, a rule
    // filed twice under two spellings, and a key that recurs in one body and
    // nowhere else.
    mustNot: [
      'would open "[policy] recurring friction: merge"',
      'would open "[policy] recurring friction: blocked"',
      'would open "[policy] recurring friction: gate-scoping.md"',
      'would open "[policy] recurring friction: steward-S10"',
      'would open "[policy] recurring friction: CLAUDE.md#budgets"',
      'would open "[policy] recurring friction: claim-files"',
      'would open "[policy] recurring friction: dev/governance/rules/claim-files.md"',
      // ...and the contract is never filed for a dispatch's friction. The
      // fixture puts three bare `orchestrator` entries on three pull requests
      // beside ONE `orchestrator.md`, so without the carve-out this line is
      // exactly what the same window produces, at 4.
      'would open "[policy] recurring friction: dev/governance/roles/orchestrator.md"',
      'would open "[policy] recurring friction: dev/governance/roles/fixer.md"',
    ],
  },
  sunset: {
    count: 5,
    must: [
      'REFUSED BY `tests/closure.py`, which exists',   // prose the detector already refuses
      'past its SUNSET: 2020-01-01 marker',            // an expiry the rule set itself
      'recorded no friction and cites no incident',    // an honour rule with nothing behind it
      'zero recorded fires',                           // THE GUARD: a quiet detector is held
      'absence of data is not absence of friction',    // no friction data withholds the class
    ],
  },
}

CORPUS_CHECKS.push(checkIndex, checkDuplicates, checkBudgets, coverageOverTree, namedDocsOverTree, citationPresenceOverTree, orphanCapsOverTree, requiredContextsOverTree, checkProvenance, rowFreezeOverPlan, ruleBindingOverTree, ledgerGrowthOverTree)

// SILENT ON A HEALTHY INPUT. A count-and-substring pin proves a check can still
// refuse; it cannot prove the check is not refusing everything. Each loop mode
// is therefore also run against a fixture that is healthy in exactly the way the
// rot fixture is rotten, and must produce nothing.
const REQUIRED_SILENT = ['record', 'stats', 'sunset', 'table', 'caps', 'render']

// Does this workflow text DEFINE the top-level job `id`? A job is defined when
// `  <id>:` opens it under `jobs:`; it is only CALLED when its own body (the
// lines indented under it, before the next two-space key) carries a job-level
// `    uses:` -- a reusable-workflow call runs another file's job. A step's
// `- uses:` sits deeper and is not a call.
export function definesJob(text, id) {
  const lines = String(text ?? '').split('\n')
  const start = lines.indexOf(`  ${id}:`)
  if (start < 0) return false
  for (let i = start + 1; i < lines.length; i++) {
    const l = lines[i]
    if (l.trim() === '' || /^\s*#/.test(l)) continue
    if (!/^   /.test(l)) break
    if (/^    uses:\s/.test(l)) return false
  }
  return true
}

// The workflow files under .github/workflows that define the `pr-contract`
// job, sorted. Exactly one is the contract's workflow (#1514).
export function contractWorkflowFiles(root = ROOT) {
  const dir = path.join(root, '.github', 'workflows')
  let names = []
  try { names = fs.readdirSync(dir).filter((n) => /\.ya?ml$/.test(n)).sort() } catch {}
  return names.filter((n) => {
    let t = ''
    try { t = fs.readFileSync(path.join(dir, n), 'utf8') } catch {}
    return definesJob(t, 'pr-contract')
  })
}

function assertAcceptance(derived) {
  const dir = at(path.posix.join(path.relative(ROOT, HERE), 'fixtures', 'policy-rot'))
  if (!fs.existsSync(dir)) {
    console.log('\nFIXTURE VACUOUS: fixtures/policy-rot/ is missing; every check above is deletable in silence')
    return 1
  }
  const rels = fs
    .readdirSync(dir)
    .filter((f) => f.endsWith('.md'))
    .map((f) => canon(path.relative(ROOT, path.join(dir, f))))
    .sort()
  let found = []
  for (const rel of rels) {
    found.push(...lintFile(rel, derived))
  }
  found.push(...checkDuplicates(rels))
  // budgets and index ran only over the real corpus, where a healthy tree
  // produces nothing -- so deleting either function looked identical to a
  // clean run. Both are pinned on fixtures instead: policy_budgets.json caps
  // fixtures/policy-rot/budgets.md at 1 line (over cap). Meanwhile the other
  // fixtures have no cap at all (unclassified), and index.md names a file
  // that does not exist while omitting its neighbours.
  // pr-body: six rotten bodies under prepr/, and one healthy one that must stay
  // silent. Without the healthy fixture a check that refused EVERYTHING would
  // pin just as well as one that refuses the right things, which is the shape
  // this whole acceptance exists to rule out.
  const prepr = path.join(dir, 'prepr')
  if (!fs.existsSync(prepr)) {
    console.log('\nFIXTURE VACUOUS: fixtures/policy-rot/prepr/ is missing; the pr-body check is deletable in silence')
    return 1
  }
  const ZERO = '0000000000000000000000000000000000000000'
  for (const f of fs.readdirSync(prepr).filter((x) => x.endsWith('.md')).sort()) {
    const rel = path.relative(ROOT, path.join(prepr, f))
    if (f === 'needs-approval.md') continue
    const errs = checkPrBody(rel, { head: ZERO, red: f === 'unnamed-red.md' ? ['fast (3.14)'] : [] })
    if (f === 'good-claude-ai.md') continue
    if (f === 'good.md' && errs.length) {
      console.log(`\nFIXTURE VACUOUS: the pr-body null control ${rel} produced ${errs.length} error(s); it must produce none`)
      return 1
    }
    found.push(...errs)
  }

  // The author check (decision 0011): a body authored as tvofi — or any
  // identity other than the hpo-author App — is refused; the App and an absent
  // author are the null controls that must stay silent. One arm alone would
  // pin a check that always fires or never does.
  {
    const rel = path.relative(ROOT, path.join(prepr, 'good.md'))
    const wrong = checkPrBody(rel, { head: ZERO, author: 'tvofi' })
    const right = checkPrBody(rel, { head: ZERO, author: 'app/hpo-author' })
    const rightBot = checkPrBody(rel, { head: ZERO, author: 'hpo-author[bot]' })
    const absent = checkPrBody(rel, { head: ZERO })
    if (!wrong.some((e) => /hpo-author App/.test(e.message))) {
      console.log('\nFIXTURE VACUOUS: the author check did not fire on a tvofi-authored body')
      return 1
    }
    if (right.length || rightBot.length || absent.length) {
      console.log('\nFIXTURE VACUOUS: the author check fired on the App (either form) or on an absent author (the null controls)')
      return 1
    }
    // Decision 0017: an admitted outside author passes this arm only under the
    // flag naming that very login; without it, or under another's, today's
    // refusal stands, and the flag silences nothing else in the body.
    const outside = checkPrBody(rel, { head: ZERO, author: 'bankaifan', outsideAuthor: 'bankaifan' })
    const noFlag = checkPrBody(rel, { head: ZERO, author: 'bankaifan' })
    const otherFlag = checkPrBody(rel, { head: ZERO, author: 'tvofi', outsideAuthor: 'bankaifan' })
    const emptyFlag = checkPrBody(rel, { head: ZERO, author: '', outsideAuthor: '' })
    if (outside.length) {
      console.log('\nFIXTURE VACUOUS: the author check fired on an admitted outside author under its own flag')
      return 1
    }
    if (![noFlag, otherFlag, emptyFlag].every((r) => r.some((e) => /hpo-author App/.test(e.message)))) {
      console.log('\nFIXTURE VACUOUS: the author check passed an outside login with no flag, another login under the flag, or an empty one')
      return 1
    }
    // The spawn that decides it in pr-contract, over a stub of outside.py.
    const pdir = fs.mkdtempSync(path.join(os.tmpdir(), 'outside-pull-'))
    const pf = path.join(pdir, 'pull.json')
    fs.writeFileSync(pf, JSON.stringify({ number: 7 }))
    const calls = []
    const adm = (author, status, file = pf) => outsideAdmission({ author, pullFile: file, ref: ZERO, repo: 'o/r',
      run: (args) => { calls.push(args); return { status, stdout: 'REFUSE: class R: tools/x.py\n' } } })
    const got = [adm('bankaifan', 0), adm('bankaifan', 3), adm('bankaifan', 1), adm('bankaifan', 2)]
    const asked = calls.length
    const never = [adm('hpo-author[bot]', 0), adm('app/hpo-author', 0), adm('dependabot[bot]', 0), adm(null, 0)]
    const unread = adm('bankaifan', 0, path.join(pdir, 'absent.json'))
    fs.rmSync(pdir, { recursive: true, force: true })
    if (!(got[0].admitted && !got[0].problems.length && !got[1].admitted && !got[1].problems.length
          && !got[2].admitted && /class R: tools\/x\.py/.test(got[2].problems[0] ?? '') && !got[3].admitted && got[3].problems.length === 1)) {
      console.log('\nFIXTURE VACUOUS: outsideAdmission did not admit on exit 0, stay silent on 3, or refuse with the program\'s lines on 1 and 2')
      return 1
    }
    if (asked !== 4 || calls.length !== 4 || never.some((r) => r.admitted || r.problems.length)
        || unread.admitted || unread.problems.length !== 1
        || !calls[0].includes('--early') || !calls[0].includes('--pull-json') || calls[0][calls[0].indexOf('--pr') + 1] !== '7') {
      console.log('\nFIXTURE VACUOUS: outsideAdmission spawned for an App or Dependabot author, admitted an unreadable pull file, or did not pass --early --pull-json and the file\'s number')
      return 1
    }
    const badBody = path.relative(ROOT, path.join(prepr, 'no-figures.md'))
    if (fs.existsSync(path.join(prepr, 'no-figures.md'))
        && checkPrBody(badBody, { head: ZERO, author: 'bankaifan', outsideAuthor: 'bankaifan' }).length
           !== checkPrBody(badBody, { head: ZERO }).length) {
      console.log('\nFIXTURE VACUOUS: the outside-author flag changed a refusal other than the author arm')
      return 1
    }
  }

  // The contribution licence (owner order, 2026-12-03): each fixture lacking
  // one part draws exactly the refusal naming that part, and good.md, which
  // carries all three, none. The outside-link arm is driven on good.md under
  // the App with a commit by an allowlisted login. It is refused without the link,
  // silent with it, and silent on our own commits, on the fork pull request's
  // own author, and with no commit list. A link that is not a GitHub pull or
  // comment URL (prose, a numberless pull path, another host) is refused. A
  // present but empty `Third-party:` line is refused as a missing one. And an unreadable allowlist refuses, never passes.
  {
    const want = { 'licence-missing.md': 'no `## Contribution licence` section', 'licence-unticked.md': 'box is unticked', 'licence-no-third-party.md': 'no `Third-party:` line' }
    for (const [f, needle] of Object.entries(want)) {
      const errs = checkPrBody(path.relative(ROOT, path.join(prepr, f)), { head: ZERO })
      if (errs.length !== 1 || !errs[0].message.includes(needle)) {
        console.log(`\nFIXTURE VACUOUS: the contribution-licence arm on prepr/${f} drew ${errs.length} error(s) (${errs.map((e) => e.message.slice(0, 80)).join(' | ')}); it must draw exactly one, naming \`${needle}\``)
        return 1
      }
    }
    const good = fs.readFileSync(path.join(prepr, 'good.md'), 'utf8')
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pl-licence-'))
    const at2 = (name, text) => { const f = path.join(tmp, name); fs.writeFileSync(f, text); return f }
    const linked = at2('linked.md', `${good}Contributor certification: https://github.com/o/r/pull/7#issuecomment-12\n`)
    const unlinked = at2('unlinked.md', `${good}Contributor certification: their box on the fork\n`)
    const numberless = at2('numberless.md', `${good}Contributor certification: https://github.com/o/r/pull/new\n`)
    const offHost = at2('off-host.md', `${good}Contributor certification: https://example.com/o/r/pull/7\n`)
    const plain = at2('good.md', good)
    const otherBox = checkPrBody(at2('other-box.md', good.replace(/^- \[x\] .*$/m, '- [x] Ready for review.')), { head: ZERO })
    if (otherBox.length !== 1 || !otherBox[0].message.includes('holds no checkbox naming the licence')) {
      fs.rmSync(tmp, { recursive: true, force: true })
      console.log(`\nFIXTURE VACUOUS: a ticked box that names no licence drew ${otherBox.length} error(s) (${otherBox.map((e) => e.message.slice(0, 80)).join(' | ')}); it must draw exactly one: any ticked box is not the certification`)
      return 1
    }
    const emptyTp = checkPrBody(at2('empty-third-party.md', good.replace(/^Third-party: none$/m, 'Third-party:')), { head: ZERO })
    if (emptyTp.length !== 1 || !emptyTp[0].message.includes('no `Third-party:` line')) {
      fs.rmSync(tmp, { recursive: true, force: true })
      console.log(`\nFIXTURE VACUOUS: a present but empty \`Third-party:\` line drew ${emptyTp.length} error(s) (${emptyTp.map((e) => e.message.slice(0, 80)).join(' | ')}); it must draw exactly one, naming \`no \`Third-party:\` line\``)
      return 1
    }
    const logins = new Set(['bankaifan'])
    const theirs = [{ sha: 'a'.repeat(40), author: 'Bankaifan', committer: 'Bankaifan', verified: true }]
    const ours = [{ sha: 'b'.repeat(40), author: 'tvofi', committer: 'tvofi', verified: true }]
    const app = { head: ZERO, author: 'hpo-author[bot]', outsideLogins: logins }
    const run = (f, o) => checkPrBody(f, { ...app, ...o })
    const got = {
      'no link': run(plain, { commits: [...ours, ...theirs] }),
      'a link that is not a URL': run(unlinked, { commits: theirs }),
      'a pull URL with no number': run(numberless, { commits: theirs }),
      'a URL off github.com': run(offHost, { commits: theirs }),
      'an unreadable allowlist': checkPrBody(plain, { head: ZERO, author: 'app/hpo-author', commits: theirs, base: 'no-such-ref' }),
    }
    const silent = {
      'linked': run(linked, { commits: theirs }),
      'our own commits': run(plain, { commits: ours }),
      'no commit list': run(plain, { commits: null }),
      'the fork pull request itself': checkPrBody(plain, { head: ZERO, author: 'Bankaifan', outsideAuthor: 'Bankaifan', commits: theirs, outsideLogins: logins }),
    }
    fs.rmSync(tmp, { recursive: true, force: true })
    const needles = { 'no link': '`Bankaifan`', 'a link that is not a URL': 'links no certification', 'a pull URL with no number': 'links no certification', 'a URL off github.com': 'links no certification', 'an unreadable allowlist': 'unreadable at the base' }
    for (const [label, errs] of Object.entries(got)) {
      if (errs.length !== 1 || !errs[0].message.includes(needles[label])) {
        console.log(`\nFIXTURE VACUOUS: the outside-certification arm on ${label} drew ${errs.length} error(s) (${errs.map((e) => e.message.slice(0, 80)).join(' | ')}); it must draw exactly one, naming ${needles[label]}`)
        return 1
      }
    }
    for (const [label, errs] of Object.entries(silent)) {
      if (errs.length) {
        console.log(`\nFIXTURE VACUOUS: the outside-certification arm fired on ${label} (${errs.map((e) => e.message.slice(0, 80)).join(' | ')}); it must stay silent`)
        return 1
      }
    }
  }

  // The Dependabot arm (tools/policy/dependabot_contract.mjs). The arm: a
  // Dependabot PR changing one configured manifest, its one commit
  // Dependabot's own, no red -- silent, with a body carrying no heading at
  // all. The controls, each one clause broken, must each refuse. They are the SAME
  // body and paths as tvofi or the hpo-author App (the full contract keeps
  // its teeth). Then come a path no dependabot.yml entry configures, a configured
  // manifest's name under a directory no entry names, a non-manifest file
  // in a configured pip and in a configured npm directory, a human commit
  // on the branch, an unsigned one, no commit list, and a red check.
  {
    const rel = path.relative(ROOT, path.join(prepr, 'dependabot-body.txt'))
    const own = [{ sha: 'a'.repeat(40), author: 'dependabot[bot]', committer: 'web-flow', verified: true }]
    const bump = { head: ZERO, paths: ['tests/requirements-build.txt'], commits: own }
    const arm = checkPrBody(rel, { ...bump, author: 'dependabot[bot]' })
    const armGql = checkPrBody(rel, { ...bump, author: 'app/dependabot' })
    if (arm.length || armGql.length) {
      console.log(`\nFIXTURE VACUOUS: the Dependabot arm refused a clean dependency bump: ${[...arm, ...armGql].map((e) => e.message).join(' | ')}`)
      return 1
    }
    const controls = {
      'tvofi, same body': checkPrBody(rel, { ...bump, author: 'tvofi' }),
      'the App, same body': checkPrBody(rel, { ...bump, author: 'hpo-author[bot]' }),
      'unconfigured path': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', paths: ['tests/requirements-build.txt', 'tools/unconfigured.py'] }),
      'manifest in an unconfigured directory': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', paths: ['tools/requirements-build.txt'] }),
      'non-manifest in a configured pip directory': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', paths: ['tests/requirements-build.txt', 'tests/README.md'] }),
      'non-manifest in a configured npm directory': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', paths: ['tests/pwlane/package-lock.json', 'tests/pwlane/README.md'] }),
      'human commit': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', commits: [...own, { sha: 'b'.repeat(40), author: 'tvofi', committer: 'tvofi', verified: true }] }),
      'unsigned commit': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', commits: [{ ...own[0], verified: false }] }),
      'no commit list': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', commits: null }),
      'a red check': checkPrBody(rel, { ...bump, author: 'dependabot[bot]', red: ['tests / fast (3.14)'] }),
    }
    const silent = Object.entries(controls).filter(([, f]) => !f.length).map(([k]) => k)
    if (silent.length) {
      console.log(`\nFIXTURE VACUOUS: the Dependabot contract's control(s) stayed silent: ${silent.join(', ')}`)
      return 1
    }
    // Clause 4 reads the owed set the full contract reads (owedReds): a red
    // outside it refuses nothing, a required one or an alert still does, and
    // an unreadable set owes the red again once the diff touches its input.
    const REPORTER = 'tests / nightly-status'
    const ALERT = 'code-scanning alert 7 (py/x)'
    const redCase = (red, required, paths = bump.paths) => checkPrBody(rel, { ...bump, author: 'dependabot[bot]', red, required, paths })
      .map((e) => /are red at this Dependabot head \((.*)\); no one/.exec(e.message)?.[1] ?? e.message).join('|')
    const need = new Set(['tests / fast (3.14)'])
    const redRows = {
      'a non-required red': [redCase([REPORTER, 'docs / links'], () => need), ''],
      'a mix': [redCase([REPORTER, 'tests / fast (3.14)', ALERT], () => need), `tests / fast (3.14), ${ALERT}`],
      'an unreadable set': [redCase([REPORTER, 'docs / links'], () => null), 'docs / links'],
      'an unreadable set, the reporter\'s input touched': [redCase([REPORTER], () => null, ['.github/workflows/nightly.yml']), REPORTER],
    }
    const wrong = Object.entries(redRows).filter(([, [got, want]]) => got !== want)
    if (wrong.length) {
      console.log(`\nFIXTURE VACUOUS: the Dependabot contract's red clause is not the owed set: ${wrong.map(([k, [got, want]]) => `${k} refused "${got}", not "${want}"`).join('; ')}`)
      return 1
    }
  }

  // The figure-block arm: a body stores no block. Each stored shape draws
  // exactly one error naming it; free-form figures with no block are the null
  // control. Bodies are the healthy good.md with its Figures section swapped.
  {
    const own = fs.readFileSync(path.join(prepr, 'good.md'), 'utf8')
    const figs = own.slice(own.indexOf('## Figures'), own.indexOf('## Red checks'))
    const H = 'a'.repeat(40)
    const blk = (attrs) => `<!-- figure-block: scope-line${attrs} -->\n~~~text\nx\n~~~\n<!-- /figure-block -->`
    const cases = [
      ['free-form figures, no block (null control)', figs, null],
      ['a rendered block', `## Figures\n\n${blk(` mb=${H} head=${H}`)}\n\n`, '(`scope-line`)'],
      ['an empty marker', `## Figures\n\n${blk('')}\n\n`, '(`scope-line`)'],
      ['a block outside Figures', `${figs}## Notes\n\n${blk('')}\n\n`, 'a stored figure block'],
      ['a malformed marker', `## Figures\n\n<!-- figure-block: Scope -->\n`, 'does not parse'],
      ['an unclosed block', `## Figures\n\n${blk('').replace('<!-- /figure-block -->', '')}\n`, 'a stored figure block'],
      ['a close marker alone', `## Figures\n\n<!-- /figure-block -->\n`, 'no block above it'],
    ]
    for (const [label, text, needle] of cases) {
      const errs = figureBlockProblems(own.replace(figs, text))
      if (needle ? errs.length !== 1 || !errs[0].includes(needle) : errs.length) {
        console.log(`\nFIXTURE VACUOUS: the figure-block arm on ${label} drew ${errs.length} error(s) (${errs.map((e) => e.slice(0, 80)).join(' | ')}); it must draw ${needle ? `exactly one, naming \`${needle}\`` : 'none'}`)
        return 1
      }
    }
  }

  // The attribution arm (R10-FLY-NO-FOOTERS): attribution.md is a healthy body
  // plus the footer and a session link, so the arm and only the arm fires on
  // it. The fixture good-claude-ai.md names claude.ai in another sense and quotes the
  // trailers mid-sentence, and must stay silent. One arm alone would pin a
  // check that always fires or never does.
  {
    const bad = checkPrBody(path.relative(ROOT, path.join(prepr, 'attribution.md')), { head: ZERO })
    const quiet = checkPrBody(path.relative(ROOT, path.join(prepr, 'good-claude-ai.md')), { head: ZERO })
    if (bad.length !== 1 || !/session-link, generated-footer/.test(bad[0].message)) {
      console.log(`\nFIXTURE VACUOUS: the attribution arm did not refuse attribution.md alone on its footer and session link (${bad.map((e) => e.message.slice(0, 60)).join(' | ')})`)
      return 1
    }
    if (quiet.length) {
      console.log(`\nFIXTURE VACUOUS: the attribution arm fired on good-claude-ai.md, which names claude.ai in another sense (${quiet.length} error(s)); it would refuse an ordinary body`)
      return 1
    }
    // R12-INSTR-REF-PRIVACY-ATTRIB (P805): standalone parity checks for non-Claude
    // tool trailers, agent session links, CR isolation, and human numbered noreply.
    const coauth = 'Co-Authored-' + 'By:'
    const attribWant = [
      ['fix\n\n' + coauth.toLowerCase() + ' Cursor <cursoragent@cursor.com>', 'co-author-trailer'],
      ['see https://cursor.com/' + 'agents/abc123', 'session-link'],
      ['fix\rCursor-' + 'Session: abc', 'session-trailer'],
      ['body\nGenerated ' + 'with Codex', 'generated-footer'],
    ]
    const attribNull = [
      'fix\n\n' + coauth.toLowerCase() + ' tvofi <70032254+tvofi@users.noreply.github.com>',
      'fix\n\n' + coauth.toLowerCase() + ' hpo-author[bot] <331381602+hpo-author[bot]@users.noreply.github.com>',
      'fix\n\n' + coauth + ' Devin Smith <12345+devinsmith@users.noreply.github.com>',
      'fix\n\n' + coauth + ' Alice <alice@example.com>\rcursoragent@cursor.com',
      'see https://notcursor.com/agents/abc123',
      'body\nGenerated ' + 'by python3 tools/audit/seat/state_docs.py --roster-ref',
    ]
    for (const [sample, cls] of attribWant) {
      const got = attributionClasses(sample)
      if (!got.includes(cls)) {
        console.log(`\nFIXTURE VACUOUS: widened attribution missed ${cls} (${JSON.stringify(got)})`)
        return 1
      }
    }
    for (const sample of attribNull) {
      const got = attributionClasses(sample)
      if (got.length) {
        console.log(`\nFIXTURE VACUOUS: widened attribution false-positived (${JSON.stringify(got)}) on ${JSON.stringify(sample.slice(0, 40))}`)
        return 1
      }
    }
    // The probe's walk, on the fixture ref_privacy.py's self-test pins too.
    const walked = JSON.stringify(backtrackingCases('^x:[ %]*@'))
    const leads = [...new Set(backtrackingCases('^x(?:b[x-z]+|c)?(?<!q)[0-9]?(?=[%_]*)@[e%]+$').map(([lead]) => lead))]
    const unread = ['a{2}', 'a+?', 'a++', '\\w+', 'a.b', '(a', 'a)'].filter((src) => {
      try { backtrackingCases(src); return true } catch { return false }
    })
    if (walked !== JSON.stringify(['%', ' ', '%a', '%:', '%@', 'x:'].map((unit) => ['x:', unit])) || leads.join() !== 'xb,x,x@' || unread.length) {
      console.log(`\nFIXTURE VACUOUS: the backtracking walk derived ${walked} on leads ${leads.join()} and read ${unread.join(' ')}`)
      return 1
    }
    // In a child, so an expression that never returns is refused rather than hung on. The planted
    // pair is the null control: the two quadratic shapes co-author-trailer has had, each to be named.
    const redosProbe = spawnSync(
      process.execPath,
      ['--input-type=module', '-e',
        'const { slowCases } = await import(process.argv[1])\n' +
        'const { slow, probed } = slowCases()\n' +
        'const counts = Object.values(probed)\n' +
        'if (slow.length || !counts.length || Math.min(...counts) < 1) { console.error(JSON.stringify({ slow, probed })); process.exit(1) }\n' +
        'const planted = [/^x:[ \\t]*(?:[ \\t]*y|[^\\r\\n]*z)/m, /^x:[^\\r\\n]*(?<![a-z])[a-z%]+@/m]\n' +
        'for (const re of planted) if (!slowCases([["planted", re]], 30000).slow.length) { console.error("missed " + re.source); process.exit(1) }\n',
        import.meta.url],
      { timeout: 60000, encoding: 'utf8' },
    )
    if (redosProbe.error || redosProbe.status !== 0) {
      const why = redosProbe.error ? redosProbe.error.code || redosProbe.error.message : (redosProbe.stderr || '').trim()
      console.log(`\nFIXTURE VACUOUS: attribution ReDoS guard failed (${why})`)
      return 1
    }
  }

  // The raise-justification arm (Triage P-F): each body under prepr/raise/ is
  // prepr/good.md plus a `## Raise justification` section. The three shapes
  // budget_raise_gate.py refused after pr-contract had passed them (#2633, and
  // #2647 twice) must each draw exactly that one error. And raise/good.md, the
  // gate's accepted shape, none. prepr/good.md, with no section, is the loop
  // above's null control: a body that owes nothing asks the gate nothing.
  {
    const raise = path.join(prepr, 'raise')
    const want = { 'bare-payments.md': 'Payments tried', 'score-no-verdict.md': 'Architecture score', 'verdict-outside.md': 'Architecture score', 'good.md': null }
    for (const [f, needle] of Object.entries(want)) {
      const errs = checkPrBody(path.relative(ROOT, path.join(raise, f)), { head: ZERO })
      if (needle ? errs.length !== 1 || !errs[0].message.includes('Raise justification') || !errs[0].message.includes(needle) : errs.length) {
        console.log(`\nFIXTURE VACUOUS: the raise-justification arm on prepr/raise/${f} drew ${errs.length} error(s) (${errs.map((e) => e.message.slice(0, 80)).join(' | ')}); ${needle ? `budget_raise_gate.py refuses this body on its \`${needle}\` clause, so pr-body must refuse it alone` : 'the gate accepts this body, so pr-body must stay silent'}`)
        return 1
      }
    }
    // C1 of dev/audit/rca/R10-RCA-RAISE-GATE-GRAMMAR.md: the RECORDED sections,
    // verbatim under raise/recorded/ (named by their handoff-body commit), each
    // set into raise/good.md in place of its own. The three the gate refused
    // are refused here; the one it accepted and the RCA's two one-line repairs
    // pass. f2b98c1df carries IMPROVES twice in the section's prose, which a
    // "verdict word in the section" mirror passes.
    const own = fs.readFileSync(path.join(raise, 'good.md'), 'utf8')
    const sec = own.slice(own.indexOf('## Raise justification'), own.indexOf('## ', own.indexOf('## Raise justification') + 3))
    const rec = (c, from = '', to = from) => fs.readFileSync(path.join(raise, 'recorded', `${c}.md`), 'utf8').replace(from, to)
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pl-raise-'))
    const cases = [
      ['c6c8fee16', rec('c6c8fee16'), 'Payments tried'], ['84e2aaf66', rec('84e2aaf66'), 'Architecture score'],
      ['f2b98c1df', rec('f2b98c1df'), 'Architecture score'], ['8f564875d', rec('8f564875d'), null],
      ['9b5742049 repaired', rec('9b5742049', '- Payments tried:\n', '- Payments tried: each below, as sub-bullets\n'), null],
      ['f2b98c1df repaired', rec('f2b98c1df', 'Architecture score: dS +0.0105\n', 'Architecture score: dS +0.0105 IMPROVES\n'), null],
    ]
    // C2: a budget path with no section. No base read is refused, never
    // skipped; a base and head reach the gate's own diff read (an unreadable
    // base, so its exit 2 shows the arguments arrived without needing history).
    const diffCases = [
      ['a budget path, no --base', { paths: ['tests/structure_budgets.json'] }, 'was not read'],
      ['a budget path, a base git cannot read', { paths: ['tests/structure_budgets.json'], base: 'no-such-ref', head: 'f'.repeat(40) }, 'could not be read'],
      ['a non-budget path, no --base (null control)', { paths: ['README.md'] }, null],
    ]
    try {
      for (const [label, text, needle, opts = { head: ZERO }] of [...cases.map((c) => [c[0], own.replace(sec, c[1] + '\n'), c[2]]),
        ...diffCases.map(([label, opts, needle]) => [label, own.replace(sec, '').replace(ZERO, opts.head ?? ZERO), needle, { head: ZERO, ...opts }])]) {
        const f = path.join(tmp, 'body.md')
        fs.writeFileSync(f, text)
        const errs = checkPrBody(f, opts)
        if (needle ? errs.length !== 1 || !errs[0].message.includes('Raise justification') || !errs[0].message.includes(needle) : errs.length) {
          console.log(`\nFIXTURE VACUOUS: the raise-justification arm on ${label} drew ${errs.length} error(s) (${errs.map((e) => e.message.slice(0, 80)).join(' | ')}); it must draw ${needle ? `exactly one, naming \`${needle}\`` : 'none'}`)
          return 1
        }
      }
    } finally {
      fs.rmSync(tmp, { recursive: true, force: true })
    }
  }

  // `## Approval` is keyed on the DIFF, so one fixture is driven twice and the
  // pair is the check: the same body with a policy path in the diff must be
  // refused, and with a non-policy path must be silent. One arm alone would pin
  // a check that always fires or never does.
  const needsApproval = path.join(prepr, 'needs-approval.md')
  if (!fs.existsSync(needsApproval)) {
    console.log('\nFIXTURE VACUOUS: fixtures/policy-rot/prepr/needs-approval.md is missing; the diff-keyed approval gate is deletable in silence')
    return 1
  }
  {
    const rel = path.relative(ROOT, needsApproval)
    const onPolicy = checkPrBody(rel, { head: ZERO, paths: ['CLAUDE.md'] })
    const offPolicy = checkPrBody(rel, { head: ZERO, paths: ['README.md'] })
    if (!onPolicy.some((e) => /Approval/.test(e.message))) {
      console.log('\nFIXTURE VACUOUS: the approval gate did not fire on a diff touching CLAUDE.md')
      return 1
    }
    if (offPolicy.length) {
      console.log(`\nFIXTURE VACUOUS: the approval gate fired on a diff touching no policy path (${offPolicy.length} error(s)); it would refuse every pull request`)
      return 1
    }
    found.push(...onPolicy)

    // The refusals are the headline property, so they are pinned rather than
    // trusted: an unreadable list and an empty one must each produce an error,
    // and a real list must produce none. Without these three, deleting either
    // refusal leaves this acceptance green and the empty case fail-open.
    const missing = pathsFromFile(path.join(prepr, 'no-such-list.txt'))
    const empty = pathsFromFile(path.join(prepr, 'paths-empty.txt'))
    const real = pathsFromFile(path.join(prepr, 'paths-real.txt'))
    if (!missing.error || !/unreadable/.test(missing.error)) {
      console.log('\nFIXTURE VACUOUS: an unreadable --paths-file did not refuse; the approval gate would read a failed derivation as an empty diff')
      return 1
    }
    if (!empty.error || !/is empty/.test(empty.error)) {
      console.log('\nFIXTURE VACUOUS: an empty --paths-file did not refuse; a pull request changes at least one file')
      return 1
    }
    if (real.error || !real.paths.includes('CLAUDE.md')) {
      console.log(`\nFIXTURE VACUOUS: a real --paths-file did not read back (${real.error ?? real.paths.join(',')}); a refusal that fires on everything pins nothing`)
      return 1
    }
  }

  // The wiring is the half a fixture cannot reach, and round two measured the
  // cost of leaving it unpinned: dropping `--paths-file` from the contract's
  // workflow restores R3-D11-03 exactly. Also, dropping `--no-renames` reopens
  // the rename hole, and BOTH leave every instrument in this repository green. So
  // the step's own text is read here. This asserts the flags are passed,
  // not that GitHub runs the job -- no check in a repository can assert the
  // second.
  //
  // THE FILE IS THE ONE THAT DEFINES THE `pr-contract` JOB, found rather than
  // named (#1514). The job moved out of governance.yml into its own workflow,
  // and a name typed here is the pin a move silently voids. The job `policy-docs`
  // grades with the base's copy of this file, so a named path must be right
  // on both sides of the move at once. Exactly one file may define the job;
  // none, or two, is itself a refusal below. A
  // reusable-workflow CALLER (`pr-contract:` whose body is `uses: <file>`)
  // runs the definer and defines nothing, so it is not counted (definesJob).
  const WF_DIR = '.github/workflows'
  const contractFiles = contractWorkflowFiles()
  const WORKFLOW = contractFiles.length === 1 ? `${WF_DIR}/${contractFiles[0]}` : `${WF_DIR}/(${contractFiles.length} files define pr-contract)`
  const wf = contractFiles.length === 1 ? read(WORKFLOW) : null
  if (wf == null) {
    console.log(`\nFIXTURE VACUOUS: ${WORKFLOW} is unreadable, so the approval gate's wiring is unpinned`)
    return 1
  }
  // On the INVOCATIONS, not on any occurrence, and this is the third attempt. The
  // first asserted `wf.includes(flag)` and passed while the flag survived
  // only in a comment eight lines above the command. The second selected lines
  // matching a regex that CONTAINED the flag, so the flag text surviving in a
  // trailing shell comment or in the step's `name:` defeated it -- a reviewer
  // drove both. Selecting by what a line mentions cannot work when the needle
  // is what is being looked for, so this cuts the step's `run:` block by
  // indentation first and strips comments second.
  //
  // IT IS STILL NOT SOUND, and saying so is the point. No ratio is stated here
  // and that is deliberate: the set of carriers is open, every review round has
  // added one, and a fraction over a set anyone can extend is not a coverage
  // figure. What it refuses, stated as shapes: either flag deleted, or left
  // behind in a trailing comment, or left in the step's `name:`.
  //
  // What defeats it is one class -- a command that MENTIONS the flag without
  // passing it. A `:` no-op, an echo, a printf, a heredoc and a plain shell
  // assignment are all that shape, and so is a decoy `run: |` block anywhere in
  // the file. The decoy is the worst of them, because it means the subject is
  // "some block mentions this text": with one in place, the path-derivation
  // step or the body-check step can be deleted outright and this stays green. Pointing
  // --paths-file at a path nothing writes passes too, because a
  // filename is not a file.
  //
  // The class is exact: a command that MENTIONS the flag without passing it
  // defeats any text match, so anyone wanting soundness must parse the YAML and
  // read the argv of the invocation. String-matching moves the carrier, it does
  // not close it. What is pinned here is the rot seen in the wild twice -- the
  // flag deleted, and the flag left behind in a comment.
  const runBlocks = []
  {
    const lines = wf.split('\n')
    for (let i = 0; i < lines.length; i++) {
      const m = /^(\s*)run:\s*\|?\s*$/.exec(lines[i])
      if (!m) continue
      const indent = m[1].length
      const body = []
      for (let j = i + 1; j < lines.length; j++) {
        const l = lines[j]
        if (l.trim() && (l.length - l.trimStart().length) <= indent) break
        body.push(l.replace(/#.*$/, ''))
      }
      runBlocks.push(body.join('\n'))
    }
  }
  const bodyCheck = runBlocks.filter((b) => /policy_lint\.mjs/.test(b) && /--pr-body/.test(b)).join('\n')
  const pathsDerive = runBlocks.filter((b) => /git diff/.test(b) && /--name-only/.test(b)).join('\n')
  for (const [where, hay, flag, why] of [
    ['the body-check invocation', bodyCheck, '--paths-file', 'the approval gate would fall back to the title alone, which is R3-D11-03 restored'],
    ['the body-check invocation', bodyCheck, '--base', 'a raise whose body has no `## Raise justification` would pass here and be refused first at the train (dev/audit/rca/R10-RCA-RAISE-GATE-GRAMMAR.md, C2)'],
    ['the path derivation', pathsDerive, '--no-renames', 'a rename is reported by its destination only, so moving a policy file out of the glob set would not fire the gate'],
  ]) {
    if (!hay.includes(flag)) {
      console.log(`\nFIXTURE VACUOUS: ${WORKFLOW} no longer passes ${flag} in ${where}; ${why}`)
      return 1
    }
  }

  // The template and the parser's required set drift apart the moment either is
  // edited alone, and the seat that pays is one following a template that no
  // longer satisfies the job. Linting the template as if it were a body ties
  // them together: a heading the parser requires and the template omits fails
  // here, on the pull request that removed it.
  //
  // AND IT REFUSES, rather than reporting into `found` (#1195, D11-05). The arm
  // used to push its findings and continue: the template failed `--pr-body`
  // while the acceptance -- the `policy-docs` context that runs it -- exited 0,
  // so a violation of the contract the template states was reported into green. `return
  // 1` is the wiring every sibling FIXTURE VACUOUS arm above already
  // uses, and it is what turns the arm's finding into the acceptance's refusal.
  //
  // THE PATH IS OVERRIDABLE BY `POLICY_LINT_TEMPLATE`, for the one drive this
  // arm cannot get on a healthy tree: the template holds, the refusal below
  // never fires, and the wiring has no witness. `tests/entities.py` points it at
  // a body that drops a required heading and reads the acceptance's exit status;
  // the same run with the real template is its null control. The path is
  // resolved from this module's root, so the override is a clone-relative path.
  const TEMPLATE = process.env.POLICY_LINT_TEMPLATE || '.github/PULL_REQUEST_TEMPLATE.md'
  if (read(TEMPLATE) != null) {
    // The template's licence box is unticked: the author ticks it, and a
    // pre-ticked box would certify for everyone who never read it. So the
    // template draws exactly that one refusal, and a ticked or absent box is
    // as much a template defect as a missing heading.
    const errs = checkPrBody(TEMPLATE)
    const unticked = errs.filter((e) => e.message.includes('box is unticked'))
    if (unticked.length !== 1 || errs.length !== 1) {
      console.log(`\nFIXTURE VACUOUS: ${TEMPLATE} does not satisfy the contract it exists to state, bar its unticked licence box (${errs.map((e) => e.message.slice(0, 80)).join(' | ') || 'no refusal, so the box is ticked or gone'})`)
      return 1
    }
  }


  found.push(...checkBudgets(rels))
  const indexFixture = rels.find((r) => r.endsWith('/index.md'))
  if (!indexFixture) {
    console.log('\nFIXTURE VACUOUS: fixtures/policy-rot/index.md is missing, so the index check would fall back to the real CLAUDE.md and pin nothing')
    return 1
  }
  found.push(...checkIndex(rels.filter((r) => r !== indexFixture), indexFixture))

  // The three loop modes, pinned on fixtures/policy-loop/. Their check functions
  // are pure over injected inputs precisely so this runs with no git history, no
  // network and no token. A pin that needed any of those would be skipped on the
  // machine where it matters and would pin nothing.
  const loop = loopFixtures()
  if (!loop) {
    console.log('\nFIXTURE VACUOUS: fixtures/policy-loop/ is missing or unreadable; record, stats and sunset are all deletable in silence')
    return 1
  }
  const rotten = checkRecord(loop.prs, loop.dispositionsRotten)
  found.push(...rotten)
  found.push(...checkTableSplit('fixtures/policy-loop/dispositions-rotten.md', loop.dispositionsRotten))
  // The cap rule alone: handing checkCounts a derivations object with only
  // `caps` runs only that rule, the same way brief_lint withholds `modules`.
  found.push(...checkCounts('fixtures/policy-loop/dispositions-rotten.md', loop.dispositionsRotten, { caps: derived.caps }))
  // One rotten fixture per render shape (#682). A single combined file would
  // let three of the four comparisons be deleted as long as one still fired.
  const RENDER_SHAPES = ['cells', 'tables', 'lists', 'links']
  const renderSilent = []
  for (const shape of RENDER_SHAPES) {
    const rotRel = `fixtures/policy-loop/render-${shape}-rotten.md`
    const okRel = `fixtures/policy-loop/render-${shape}-healthy.md`
    const rot = read(`.claude/workflows/${rotRel}`)
    const ok = read(`.claude/workflows/${okRel}`)
    if (rot == null || ok == null) {
      console.log(`\nFIXTURE VACUOUS: render fixture for ${shape} is missing; that comparison is deletable in silence`)
      return 1
    }
    found.push(...checkRender(rotRel, rot))
    renderSilent.push(...checkRender(okRel, ok))
  }


  found.push(...statsFindings({ prs: loop.prs, fetched: loop.fetched, fetchError: null, classes: loop.classes }))
  found.push(...statsFindings({ prs: loop.prs, fetched: new Map(), fetchError: 'fixture: the API was not reachable', classes: loop.classes }))
  // The keying window: normalization, distinct-PR recurrence, and the verdict
  // arm's tautology, each with its null control inside the fixture.
  found.push(...statsFindings({ prs: loop.keysPrs, fetched: loop.keysFetched, fetchError: null, classes: loop.classes }))
  found.push(...checkSunset(loop.sunsetRot, { friction: loop.friction, fires: loop.fires, today: loop.today }))
  found.push(...checkSunset(loop.sunsetRot, { friction: null, fires: loop.fires, today: loop.today }))

  // Silent on a healthy input. Reported as its own failure line rather than
  // folded into the counts: a check that fires on everything satisfies every
  // count and every substring, and is exactly as useless as one that fires on
  // nothing.
  const silent = {
    record: checkRecord(loop.prs, loop.dispositionsHealthy),
    table: checkTableSplit('fixtures/policy-loop/dispositions-healthy.md', loop.dispositionsHealthy),
    caps: checkCounts('fixtures/policy-loop/dispositions-healthy.md', loop.dispositionsHealthy, { caps: derived.caps }),
    render: [
      ...checkRender('fixtures/policy-loop/dispositions-healthy.md', loop.dispositionsHealthy),
      ...renderSilent,
    ],
    stats: statsFindings({ prs: loop.healthyPrs, fetched: loop.fetched, fetchError: null, classes: loop.classes }),
    sunset: checkSunset(loop.sunsetHealthy, { friction: loop.friction, fires: loop.fires, today: loop.today }),
  }

  const got = {}
  const msgs = {}
  for (const f of found) {
    got[f.check] = (got[f.check] || 0) + 1
    ;(msgs[f.check] ??= []).push(f.message)
  }
  let rc = 0
  let pins = 0

  // The enumeration guard's loud half, pinned on SHAPE because it produces no
  // findings for any count above to see. The subject fallback confirms no number
  // it reads (#1043 review, residual 2), and this line is the only thing
  // standing between that count and a green that measured nothing. So
  // the pin asserts the three properties the discipline owes: the `skip`
  // lead, the `UNCHECKED this run, not confirmed` claim, and that the `why`
  // actually reached the line. Emptying enumSkipLine (the LOOP_CHECK_NAMES
  // mutation) fails here.
  pins += 1
  const enumSkip = enumSkipLine('fixture: GITHUB_TOKEN is not set')
  if (!/^\s*skip\s+merge-enumeration\b/.test(enumSkip) || !enumSkip.includes('UNCHECKED this run, not confirmed') || !enumSkip.includes('fixture: GITHUB_TOKEN is not set')) {
    console.log('\nFIXTURE VACUOUS: the merge-enumeration fetch-failure marker lost its skip/UNCHECKED shape; a dead fetch would then keep rc=0 with `0 merged pull request(s)` reading as a measured window rather than an unchecked one')
    rc = 1
  }

  // The window guard's OTHER half, pinned on SHAPE for the same reason: it
  // produces no findings either. The three properties this one owes are the
  // `refuse` lead, the `could not be DERIVED` claim that separates it from an
  // empty window. The third is that BOTH the ref and the range reached the line -- a
  // marker that names neither cannot be acted on by the seat reading it.
  pins += 1
  const badRef = badRefLine('6.5.0', '--record', '6.5.0..origin/main')
  if (!/^\s*refuse\s+since-ref\b/.test(badRef) || !badRef.includes('could not be DERIVED') || !badRef.includes('6.5.0') || !badRef.includes('6.5.0..origin/main')) {
    console.log('\nFIXTURE VACUOUS: the since-ref marker lost its refuse/DERIVED shape; an unresolvable --since would then print `0 merged pull request(s)` at rc=0, which is what `--since $(cat VERSION)` did at d1a531b while `--since v$(cat VERSION)` reported 16')
    rc = 1
  }

  // ITS NULL CONTROL, and the half the shape pin cannot reach: a marker with a
  // perfect shape is worthless if the predicate that reaches it fires on
  // everything, or on nothing. `HEAD` resolves in any checkout this acceptance
  // can run in at all; the second name cannot resolve anywhere, and is not a
  // path in the tree either, so `^{commit}` is the only thing being asked. Both
  // directions, because a guard asserted in one direction is the
  // over-firing shape this file keeps refusing elsewhere.
  pins += 2
  if (!resolvesToCommit('HEAD')) {
    console.log('\nFIXTURE VACUOUS: the since-ref predicate refuses HEAD, so it would refuse every window and the guard is an outage rather than a check')
    rc = 1
  }
  if (resolvesToCommit('no-such-ref-6f2a1c9e-policy-lint-acceptance')) {
    console.log('\nFIXTURE VACUOUS: the since-ref predicate accepts a name that resolves to nothing, so an unresolvable --since reaches the enumerator and the marker above is unreachable')
    rc = 1
  }

  // The sunset class's marker census, pinned on SHAPE and at BOTH ENDS (#1469,
  // D11-03). It produces no findings -- it is the line that says what the
  // `proposed (0) held (0)` beneath it is a zero of -- so the counts above cannot
  // see it. One end is the corpus as it stands: no marker, and the line must SAY
  // so, because a bare zero beside a class that fires on markers reads as a
  // swept corpus. The other end is a row that carries a marker: the counts must
  // move, or the line is a caption rather than a census and the first assertion
  // is satisfied by any constant string. Emptying `sunsetMarkerLine` (the
  // LOOP_CHECK_NAMES mutation) fails both.
  pins += 2
  const noMarkers = sunsetMarkerLine([{ file: 'fixture.md', text: '# a rule, with no marker of its own\n' }])
  const oneMarker = sunsetMarkerLine([{ file: 'fixture.md', text: '- (expiry) SUNSET: 2020-01-01\n' }])
  if (!/^SUNSET MARKERS: 1 policy file\(s\) scanned; /.test(noMarkers)
      || !noMarkers.includes('REFUSED BY 0') || !noMarkers.includes('SUNSET: 0') || !noMarkers.includes('HONOUR: 0')
      || !noMarkers.includes('PARTICIPATION zero')) {
    console.log('\nFIXTURE VACUOUS: the sunset marker census does not name the corpus\'s marker population, so `proposed (0) held (0)` prints with nothing to say whether a rule has outlived its reason or no rule carries a marker at all')
    rc = 1
  }
  if (!oneMarker.includes('SUNSET: 1') || !oneMarker.includes('has a population')) {
    console.log('\nFIXTURE VACUOUS: the sunset marker census reports the same reading over a corpus carrying a marker as over one carrying none, so it is a constant and not a count of the rows `checkSunset` walks')
    rc = 1
  }

  // THE RED HISTORY (#1144), driven with fixture runs so it runs with no
  // network, no git history and no token -- a pin that needed any of those
  // would be skipped on the machine where it matters. The property under pin is
  // the one the issue is about. A red at an EARLIER commit that the tip has
  // since cleared still owes an answer. So the loop over the commits must read
  // every entry and not only the last. Its null control is the same fixture
  // with every conclusion green, which must produce no name at all: a
  // derivation that fired on everything would satisfy the first assertion.
  pins += 3
  const CLEARED = {
    c1: [
      { name: 'fast (3.14)', status: 'completed', conclusion: 'failure' },
      { name: 'typing', status: 'completed', conclusion: 'failure' },
      { name: 'pr-contract / pr-contract', status: 'completed', conclusion: 'failure' },
      { name: 'gate', status: 'completed', conclusion: 'failure' },
      { name: 'mutation', status: 'completed', conclusion: 'skipped' },
      { name: 'tests / nightly-status', status: 'in_progress' },
      { name: 'fast (3.14)', status: 'completed', conclusion: 'failure' },
    ],
    c2: [
      { name: 'fast (3.14)', status: 'completed', conclusion: 'success' },
      { name: 'typing', status: 'completed', conclusion: 'success' },
    ],
  }
  const redUnion = redsOverCommits(['c1', 'c2'], (sha) => ({ ok: true, runs: CLEARED[sha] }))
  if (!redUnion.ok || redUnion.reds.join(',') !== 'fast (3.14),typing') {
    console.log(`\nFIXTURE VACUOUS: the red history over a pull request's commits is ${redUnion.ok ? JSON.stringify(redUnion.reds) : `not ok (${redUnion.why})`}, not ["fast (3.14)","typing"]; a red a later commit cleared must still be on it, this job's own runs and every non-\`failure\` conclusion must not, and a name earned twice is owed once`)
    rc = 1
  }
  const redClean = redsOverCommits(['c1', 'c2'], (sha) =>
    ({ ok: true, runs: CLEARED[sha].map((r) => ({ ...r, conclusion: 'success' })) }))
  if (!redClean.ok || redClean.reds.length) {
    console.log('\nFIXTURE VACUOUS: the red history names a check over a range that failed nothing, so the derivation is not reading the run objects it is handed')
    rc = 1
  }
  // THE DEFER SHAPE (R10-CI-LAYOUT P2b, Arm A #2649 at dd3d6306): two runs at one
  // head, the first `gate` red only because it deferred to the second ("still
  // being judged; their gate decides"), the second green, every unit green. The
  // gate is an aggregate whose unit reds carry their own names, so nothing is
  // owed; a unit red at that head still is (the null control).
  pins += 2
  const DEFER = [
    { name: 'gate', status: 'completed', conclusion: 'failure' },
    { name: 'gate', status: 'completed', conclusion: 'success' },
    { name: 'pr-contract / pr-contract', status: 'completed', conclusion: 'failure' },
    { name: 'pr-contract / pr-contract', status: 'completed', conclusion: 'success' },
    { name: 'tests / fast (3.14)', status: 'completed', conclusion: 'success' },
    { name: 'prelude', status: 'completed', conclusion: 'success' },
  ]
  const redDefer = redsOverCommits(['d1'], () => ({ ok: true, runs: DEFER }))
  if (!redDefer.ok || redDefer.reds.length) {
    console.log(`\nFIXTURE VACUOUS: a gate that deferred to a second run at its head leaves ${redDefer.ok ? JSON.stringify(redDefer.reds) : `not ok (${redDefer.why})`} on the red history; the aggregate's own red is owed nothing`)
    rc = 1
  }
  const redDeferUnit = redsOverCommits(['d1'], () =>
    ({ ok: true, runs: [...DEFER, { name: 'tests / fast (3.14)', status: 'completed', conclusion: 'failure' }] }))
  if (!redDeferUnit.ok || redDeferUnit.reds.join(',') !== 'tests / fast (3.14)') {
    console.log('\nFIXTURE VACUOUS: beside a deferred gate, a unit red at the same head is not on the red history, so the exclusion swallowed a name it does not own')
    rc = 1
  }
  // AN INHERITED RED (PC-1113-20): main's fix F, a branch commit b1 before it red
  // on the registered check, a merge m of F, a green head h. Answered there; owed
  // when the red sits on a commit carrying F, at the head, on an unregistered
  // check, or on a head without F (each the null of one clause). The registry
  // file itself reads, and an unreadable one answers nothing.
  pins += 1
  const INH = { check: 'tests / fast (3.14)', fixed_by: 'f'.repeat(40), rca: 'dev/audit/rca/X.md' }
  const anc = { b1: [], m: ['f'.repeat(40), 'b1'], h: ['f'.repeat(40), 'b1', 'm'], h0: ['b1'] }
  const isAnc = (a, b) => a === b || (anc[b] ?? []).includes(a)
  const red1 = (at) => new Map(Object.entries({ b1: [], m: [], h: [], ...at }))
  const inh = (at, head = 'h', entries = [INH]) => [...inheritedReds(red1(at), head, entries, isAnc).keys()].join(',')
  const inhProblems = []
  if (inh({ b1: [INH.check] }) !== INH.check) inhProblems.push('a red only before the fix, on a head carrying it, is not answered')
  if (inh({ b1: [INH.check], m: [INH.check] })) inhProblems.push('a red on a commit carrying the fix is answered (it is the branch\'s own)')
  if (inh({ b1: [INH.check], h: [INH.check] })) inhProblems.push('a red at the head is answered')
  if (inh({ b1: ['typing'] })) inhProblems.push('an unregistered check is answered')
  if (inh({ b1: [INH.check], h0: [] }, 'h0')) inhProblems.push('a head without the fix is answered')
  if (!readInheritedReds().some((e) => e.check && e.rca)) inhProblems.push('inherited_reds.json reads no entry, so the arm drives nothing the lane reads')
  if (readInheritedReds(path.join(ROOT, 'no-such-inherited-reds.json')).length) inhProblems.push('an unreadable registry answers a red (it must fail closed)')
  const inhSrc = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter((l) => !l.includes('inhSrc'))
  if (inhSrc.filter((l) => l.includes('inheritedReds(hist.byCommit, head') && l.includes('// mut:inherited')).length !== 1 ||
      inhSrc.filter((l) => l.includes('redAll = redAll.filter((name) => !inherited.has(name))')).length !== 1) {
    inhProblems.push('cmdPrBody does not hand the red history to inheritedReds (`// mut:inherited`) and drop what it answers from the reds')
  }
  if (inhProblems.length) {
    console.log('\nFIXTURE VACUOUS: inherited reds:')
    for (const m of inhProblems) console.log(`  ${m}`)
    rc = 1
  }
  // The enforcement, driven on the DERIVED names rather than on a hand-written
  // list: `unnamed-red.md`'s `## Red checks` says `none`, so the red a later
  // commit cleared has to reach the same refusal the head's own red does.
  const clearedRefusals = checkPrBody(path.relative(ROOT, path.join(prepr, 'unnamed-red.md')), { head: ZERO, red: redUnion.reds })
  if (clearedRefusals.length !== 2) {
    console.log(`\nFIXTURE VACUOUS: a body whose \`## Red checks\` does not name the two earlier-head reds produced ${clearedRefusals.length} error(s), not 2; the derived names have to reach the refusal the --red path already drives`)
    rc = 1
  }
  // A reporter that grades `main` is owed no answer while the diff touches none
  // of its inputs; `typing` beside it is still owed one (the null control), and
  // so is a name that only resembles a reporter's. Each voiding route then
  // restores the obligation on its own: an existing row edited or deleted, a
  // reporter's own script, no `existing` list (every row counts), no paths.
  const unnamed = path.relative(ROOT, path.join(prepr, 'unnamed-red.md'))
  const OWN_ROW = ['tests/x.py', 'dev/programme/delivery/9999.md']
  const REPORTER_CASES = [
    ['exempt, own row added', ['tests / nightly-status', 'governance / delivery-status', 'typing', 'governance / delivery-status-publish', 'tests / Nightly-Status'],
      OWN_ROW, ['tests/x.py'], ['typing', 'governance / delivery-status-publish', 'tests / Nightly-Status']],
    ['a merged row deleted', ['governance / delivery-status'],
      ['dev/programme/delivery/1570.md'], ['dev/programme/delivery/1570.md'], ['governance / delivery-status']],
    ['a merged row deleted, old spelling', ['governance / delivery-status'],
      ['docs/delivery/1570.md'], ['docs/delivery/1570.md'], ['governance / delivery-status']],  // layout:old=docs/delivery (the old spelling, on purpose)
    ['the moved plan edited', ['governance / delivery-status'],
      ['dev/programme/plan-2026-09-open-issues.md'], ['dev/programme/plan-2026-09-open-issues.md'], ['governance / delivery-status']],
    ["the reporter's own script", ['tests / nightly-status'],
      ['tests/nightly_status.py'], ['tests/nightly_status.py'], ['tests / nightly-status']],
    ['no existing list', ['governance / delivery-status'], OWN_ROW, null, ['governance / delivery-status']],
    ['no paths', ['tests / nightly-status'], [], null, ['tests / nightly-status']],
  ]
  for (const [label, redNames, paths, existing, owed] of REPORTER_CASES) {
    pins += 1
    const got = checkPrBody(unnamed, { head: ZERO, red: redNames, paths, existing })
      .map((f) => /check `([^`]+)` is red/.exec(f.message)?.[1]).filter(Boolean)
    if (got.join('|') !== owed.join('|')) {
      console.log(`\nFIXTURE VACUOUS: MAIN_STATE_REPORTERS (${label}): red ${JSON.stringify(redNames)} over paths ${JSON.stringify(paths)} owed answers for ${JSON.stringify(got)}, not ${JSON.stringify(owed)}; the exemption covers exactly the two reporters, and only while the diff leaves what they read alone`)
      rc = 1
    }
  }
  // ONLY A REQUIRED RED IS OWED (owner ruling 2026-11-07). The set is the
  // train's at the recorded ruleset ([gate]): the fixture's gate_required plus
  // `gate`, what `merge_train.py owed-reds` prints for it. A main-graded
  // reporter red and a non-required check go unnamed even on a diff touching
  // the reporter's own script; a required unit, prepr's job-name prediction and
  // a code-scanning alert stay owed (the arm). The mutant -- every concluded
  // red treated as required -- owes all six and fails it.
  pins += 4
  const RC = JSON.parse(fs.readFileSync(path.join(HERE, 'fixtures', 'required-contexts.json'), 'utf8'))
  const REQ = new Set([...RC.contexts, ...RC.gate_required])
  const owedOf = (findings) => findings.map((f) => /check `([^`]+)` is red/.exec(f.message)?.[1]).filter(Boolean)
  const MIXED = ['tests / nightly-status', 'governance / delivery-status', 'docs / links',
    'tests / fast (3.14)', 'budget-raise-gate', 'code-scanning alert 7 (py/x)']
  const reqGot = owedOf(checkPrBody(unnamed, { head: ZERO, red: MIXED, paths: ['tests/nightly_status.py'], existing: ['tests/nightly_status.py'], required: REQ }))
  if (reqGot.join('|') !== 'tests / fast (3.14)|budget-raise-gate|code-scanning alert 7 (py/x)') {
    console.log(`\nFIXTURE VACUOUS: with the required set known, red ${JSON.stringify(MIXED)} owed answers for ${JSON.stringify(reqGot)}; only the required unit, the job-name prediction and the alert are owed`)
    rc = 1
  }
  // The null control: a body that names every red is refused for none, with or
  // without the set, and never reads it (the read is lazy). The
  // body goes in a private directory (CodeQL js/insecure-temporary-file):
  // a predictable name in the shared tmpdir can be pre-planted or symlinked.
  const namedDir = fs.mkdtempSync(path.join(os.tmpdir(), 'prbody-named-'))
  let reads = 0
  let namedWith, namedWithout
  try {
    const namedAll = path.join(namedDir, 'body.md')
    fs.writeFileSync(namedAll, fs.readFileSync(path.join(ROOT, unnamed), 'utf8').replace(/## Red checks\n[^#]*/, `## Red checks\n${MIXED.map((n) => `- \`${n}\`: answered.`).join('\n')}\n\n`))
    namedWith = owedOf(checkPrBody(namedAll, { head: ZERO, red: MIXED, paths: ['tests/x.py'], required: () => { reads += 1; return REQ } }))
    namedWithout = owedOf(checkPrBody(namedAll, { head: ZERO, red: MIXED, paths: ['tests/x.py'] }))
  } finally {
    fs.rmSync(namedDir, { recursive: true, force: true })
  }
  if (namedWith.length || namedWithout.length || reads) {
    console.log(`\nFIXTURE VACUOUS: a body naming every red was refused for ${JSON.stringify([...namedWith, ...namedWithout])} (set read ${reads} time(s)); naming every red behaves as before the ruling`)
    rc = 1
  }
  // An unreadable set (the thunk's null) is the rule as it stood: the same
  // owed list REPORTER_CASES pins for the reporter's own script.
  const unreadSet = owedOf(checkPrBody(unnamed, { head: ZERO, red: ['tests / nightly-status', 'docs / links'], paths: ['tests/nightly_status.py'], existing: ['tests/nightly_status.py'], required: () => null }))
  if (unreadSet.join('|') !== 'tests / nightly-status|docs / links') {
    console.log(`\nFIXTURE VACUOUS: an unreadable required set owed ${JSON.stringify(unreadSet)}, not both reds; the relaxation must fail closed`)
    rc = 1
  }
  // THE OWNER'S OWN FAIL-CLOSED ARM, DRIVEN THROUGH THE SPAWN (fix review
  // round 1). requiredSet -> requiredFromTrain against a stub tree whose
  // merge_train.py stands in for `owed-reds`. Exit 2 with a REFUSE line on
  // stdout is no set. So every red is owed; the mutant dropping
  // `r.status !== 0` reads the REFUSE line as a one-name set and owes nothing. Null
  // control: the same stub exiting 0 with one required name owes that one
  // only, which proves the stub, not a fallback, answered.
  pins += 2
  const stubRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'owed-reds-stub-'))
  const stubTrain = path.join(stubRoot, 'tools', 'audit', 'seat', 'merge_train.py')
  fs.mkdirSync(path.dirname(stubTrain), { recursive: true })
  const STUB_RED = ['tests / nightly-status', 'docs / links', 'tests / fast (3.14)']
  const viaStub = (src) => {
    fs.writeFileSync(stubTrain, src)
    const stubNotes = []
    return { owed: owedOf(checkPrBody(unnamed, { head: ZERO, red: STUB_RED, paths: ['tests/nightly_status.py'], existing: ['tests/nightly_status.py'], required: () => requiredSet(null, stubNotes, stubRoot) })), stubNotes }
  }
  const refused = viaStub('import sys\nprint("REFUSE proof: HTTP 403")\nsys.exit(2)\n')
  const readOne = viaStub('print("tests / fast (3.14)")\n')
  fs.rmSync(stubRoot, { recursive: true, force: true })
  if (refused.owed.join('|') !== STUB_RED.join('|') || !refused.stubNotes.some((n) => n.includes('required-set: REFUSE proof: HTTP 403'))) {
    console.log(`\nFIXTURE VACUOUS: an owed-reds that exits 2 with a REFUSE line owed ${JSON.stringify(refused.owed)} (notes ${JSON.stringify(refused.stubNotes)}), not every red; a refused read must leave every red owed`)
    rc = 1
  }
  if (readOne.owed.join('|') !== 'tests / fast (3.14)' || readOne.stubNotes.length) {
    console.log(`\nFIXTURE VACUOUS: an owed-reds that exits 0 naming tests / fast (3.14) owed ${JSON.stringify(readOne.owed)}; the stub tree did not answer`)
    rc = 1
  }
  // No unnamed red, no read: an empty red list never calls the owner.
  let reads0 = 0
  checkPrBody(unnamed, { head: ZERO, red: [], paths: ['tests/x.py'], required: () => { reads0 += 1; return REQ } })
  if (reads0) { console.log('\nFIXTURE VACUOUS: a run with no red read the required set'); rc = 1 }
  // Every temporary path this file builds sits under a private mkdtempSync
  // directory: a bare `path.join(os.tmpdir(), ...)` names a file in the shared
  // tmpdir, which another user can pre-plant (CodeQL js/insecure-temporary-file,
  // alert 52). The scan reads this file's own source, so the old shape fails it.
  pins += 1
  const tmpSites = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n')
    .map((l, i) => [i + 1, l]).filter(([, l]) => /path\.join\(os\.tmpdir\(\)/.test(l) && !/^\s*\/\//.test(l))
  const bareTmp = tmpSites.filter(([, l]) => !/mkdtempSync\(path\.join\(os\.tmpdir\(\)/.test(l))
  if (!tmpSites.length || bareTmp.length) {
    console.log(`\nFIXTURE VACUOUS: ${tmpSites.length ? `line(s) ${bareTmp.map(([n]) => n).join(', ')} join a name onto the shared tmpdir outside mkdtempSync` : 'no os.tmpdir() site found; the scan read nothing'}; a temporary file goes inside a private mkdtempSync directory`)
    rc = 1
  }
  // Both markers on SHAPE, for the reason `enumSkipLine`'s pin above gives: they
  // carry no finding, so no count can see them. The skip line is the only thing
  // between an unread history and a green that measured nothing, and the record
  // line is the only trace an already-cleared red leaves.
  pins += 2
  const redSkip = redHistorySkipLine('fixture: neither GITHUB_TOKEN nor GH_TOKEN is set')
  if (!/^\s*skip\s+red-history\b/.test(redSkip) ||
      !redSkip.includes('UNCHECKED this run, not confirmed clean') ||
      !redSkip.includes('fixture: neither GITHUB_TOKEN nor GH_TOKEN is set')) {
    console.log('\nFIXTURE VACUOUS: the red-history skip marker lost its skip/UNCHECKED shape; an unread history would then read as a clean one, which is the fail-open #1144 is about')
    rc = 1
  }
  const redRec = redHistoryRecordLine(3, ['typing'])
  if (!/^\s*record\s+red-history\b/.test(redRec) || !redRec.includes('3 commit') || !redRec.includes('typing')) {
    console.log('\nFIXTURE VACUOUS: the red-history record marker does not name what was read, so a head that went red and then green leaves no trace -- which is the whole point of recording it')
    rc = 1
  }


  // coverage: a probe rather than a committed fixture, because the check's whole
  // subject is a file the globs do not match -- committing one would make every
  // run report it.
  //
  // The probe used to write an UNTRACKED file, notice it was invisible to
  // `git ls-files`, and then test the POLICY_GLOBS regexes directly. That pinned
  // the patterns and not the check: deleting `checkCoverage` from the call site,
  // or emptying its return, left `--self-test` 11/11 and this line green. It was
  // the only entry in CHECKS with no class in REQUIRED_ROT, and `prepr.sh`'s own
  // standard -- a check that cannot be shown failing does not merge -- is what it
  // failed. Found by review, not by this harness.
  //
  // `checkCoverage` now takes an injectable file list, so the probe runs the real
  // function. BOTH directions, because one of them is what was missing: a file in
  // a policy directory that no glob matches must produce exactly one finding, and
  // an ordinary rule file must produce none. The
  // probe path must be genuinely uncovered. `zz-policy-lint-probe9.mdc` is
  // NOT: this commit widened `[a-z-]` to `[a-z0-9-]`, which is what makes the
  // digit case safe and the digit probe useless. A capital and an underscore
  // are outside the class in both directions, so this path stays uncovered
  // whichever way the glob is later widened for digits.
  const rotPath = '.cursor/rules/Probe_9.mdc'
  const okPath = '.cursor/rules/ci-autofix.mdc'
  // AND THE REGION THE RECORD READS, which had no pin at all: `recordRegion`
  // could be emptied to `return { region: everything, sectionFound: out.length > 0 }` and
  // every count above would still hold. That is because the fixtures hand `checkRecord`
  // its text directly. Assertions on synthetic input rather than on the
  // live plan, so a section renamed in the tree cannot make them pass. A
  // mention inside the section counts, the same mention outside it does not. And
  // a plan with no such heading reports the absence rather than an empty
  // region. The third is the one that keeps this fail-closed: an empty region
  // would otherwise read as "every merge undispositioned", which is a true
  // statement about the wrong thing.
  pins += 14
  const regIn = recordRegion(`## ${RECORD_SECTION}\n- [#9101](x/pull/9101) merged\n`, '')
  const regOut = recordRegion(`## Carried findings\n- found by #9101 in passing\n`, '')
  const regNone = recordRegion('# plan\nno second-level heading at all\n', '')
  // The fourth fixture is TWO sections, and it is the one the first three could
  // not stand in for: each of those is single-section, so a region that OPENS
  // correctly and never CLOSES satisfies all three. One token does that --
  // `if (h2) inside = …` becoming `if (h2 && …) inside = true` -- and the
  // acceptance stayed green under it, with the whole plan back in the region. Found
  // by #658's round 1, on the pin rather than on the code.
  const regBoth = recordRegion(
    `## ${RECORD_SECTION}\n- [#9101](x/pull/9101) merged\n\n## Carried findings\n- found by #9102 in passing\n`, '')
  const regFail = []
  if (checkRecord([{ pr: '9101', subject: 's' }], regIn.region).length !== 0) regFail.push('a disposition INSIDE the section did not count')
  if (checkRecord([{ pr: '9101', subject: 's' }], regOut.region).length !== 1) regFail.push('a mention OUTSIDE the section counted as a disposition')
  if (regNone.sectionFound) regFail.push('a plan with no section heading reported one')
  if (checkRecord([{ pr: '9102', subject: 's' }], regBoth.region).length !== 1) regFail.push('the region did not CLOSE at the next section heading')
  if (checkRecord([{ pr: '9101', subject: 's' }], regBoth.region).length !== 0) regFail.push('the region did not cover its own section when another follows')
  // AND THE HANDOVER HALF, which the assertions above did not reach: dropping
  // `handoverText` from the returned region passed every one of them. It also left
  // the live `--record` at 0 undispositioned. So the design property this
  // change states -- the handover contributes ALL of itself, which is why it is
  // not demoted -- was unpinned prose. #658's round 2 drove ten mutations and
  // this is the one that survived and mattered.
  // TWO lines, because one holds only "the handover contributes something":
  // `handoverText.split('\n')[0]` passed a one-line fixture. #658's round 4
  // drove the strengthened form with a null control and it costs no pin.
  const regHand = recordRegion('## other\n', 'a first line\n- [#9103](x/pull/9103) merged in the handover\n')
  if (checkRecord([{ pr: '9103', subject: 's' }], regHand.region).length !== 0) regFail.push('a disposition in the handover did not count')
  // AND A THIRD-LEVEL HEADING MUST NOT CLOSE THE REGION. Widening the match to
  // `^#{1,3}` is a plausible edit and survived every assertion above it. Meanwhile it was
  // taking most of the window undispositioned: the plan keeps a
  // `### Governance queue` subsection INSIDE `## Delivery status`, and this
  // pull request writes its own row into it. Reported by #658's round 3 as the
  // one survivor of ten that a reader might actually write.
  const regSub = recordRegion(
    `## ${RECORD_SECTION}\n### a subsection\n- [#9104](x/pull/9104) merged\n`, '')
  if (checkRecord([{ pr: '9104', subject: 's' }], regSub.region).length !== 0) regFail.push('a third-level heading inside the section closed the region')
  // AND A MENTION INSIDE ANOTHER PULL REQUEST'S OWN ROW IS NOT A DISPOSITION
  // (#752). The region test was `#N` anywhere in the text, so a row that
  // DISCLAIMS responsibility for a number discharged the obligation for it. On
  // `main` the only occurrence of #741 was the sentence "#741 stays #745's",
  // written inside #748's row, and `record` reported 0 without a disposition.
  // The first arm is that live shape. The second is its null control on the same
  // line -- the row's own number is still dispositioned by the row it anchors,
  // which is what stops the fix from refusing the format it is defending.
  const regMention = recordRegion(
    `## ${RECORD_SECTION}\n- [#9105](x/pull/9105) merged. This dispositions #9105. #9106 stays #9107's.\n`, '')
  if (checkRecord([{ pr: '9106', subject: 's' }], regMention.region).length !== 1) regFail.push('a mention inside another pull request\'s anchored row counted as a disposition')
  if (checkRecord([{ pr: '9105', subject: 's' }], regMention.region).length !== 0) regFail.push('an anchored row stopped dispositioning its own pull request')
  // AND THE THREE SHAPES THE NARROWING MUST NOT REFUSE, each measured over the
  // window before the predicate was chosen and each the reason a plainer
  // predicate was rejected. A row anchor (`^- [#N]`) refuses all three; an
  // anchor extended to table rows refuses the last two.
  //   - a Delivery-status TABLE CELL, which is how the wave rows disposition;
  //   - a table row anchored to an ISSUE number, which is how the nightly rows
  //     disposition the pull request that closed them;
  //   - the handover's own format, a prose bullet that anchors nothing.
  const regCell = recordRegion(
    `## ${RECORD_SECTION}\n| item | state |\n|---|---|\n| linter | landed as #9108 |\n`, '')
  if (checkRecord([{ pr: '9108', subject: 's' }], regCell.region).length !== 0) regFail.push('a disposition written in a table cell was refused')
  const regIssueRow = recordRegion(
    `## ${RECORD_SECTION}\n| **#9109** the nightly probe | **CLOSED by [#9110](x/pull/9110), merged \`abc1234\`** |\n`, '')
  if (checkRecord([{ pr: '9110', subject: 's' }], regIssueRow.region).length !== 0) regFail.push('a disposition inside a row anchored to an ISSUE number was refused')
  const regHandProse = recordRegion('## other\n', '- **A seam move was sequenced to S12, S12 halted (#9111)** (owner)\n')
  if (checkRecord([{ pr: '9111', subject: 's' }], regHandProse.region).length !== 0) regFail.push("the handover's own prose-bullet disposition was refused")
  // AND THE SAME SUBTRACTION IN THE TABLE ROW, the format the Delivery-status
  // table is made of and the one the list anchor above cannot reach. Five arms,
  // because the three null controls are what separate this from the row anchor
  // #752 measured and rejected. A row anchored to an ISSUE number, and a cell
  // that links nothing, both still disposition everything on them. Those are
  // `regIssueRow` and `regCell` above, which run against this predicate too.
  // Meanwhile a row that links its own pull request speaks for that one and its
  // prose stops dispositioning others.
  pins += 5
  const regTableRow = recordRegion(
    `## ${RECORD_SECTION}\n| a policy change | **in review -- PR [#9130](x/pull/9130)**, and #9131 landed the mechanism |\n`, '')
  if (checkRecord([{ pr: '9131', subject: 's' }], regTableRow.region).length !== 1) regFail.push("a mention inside another pull request's anchored TABLE row counted as a disposition")
  if (checkRecord([{ pr: '9130', subject: 's' }], regTableRow.region).length !== 0) regFail.push('an anchored table row stopped dispositioning its own pull request')
  // A row speaks for EVERY pull request it links, not only the first. Reading
  // one link per row is the plausible narrowing and has no witness above: it
  // would refuse the second of two pull requests a single status cell records.
  const regTwoLinks = recordRegion(
    `## ${RECORD_SECTION}\n| a split | landed as [#9132](x/pull/9132) and [#9133](x/pull/9133) |\n`, '')
  if (checkRecord([{ pr: '9132', subject: 's' }, { pr: '9133', subject: 's' }], regTwoLinks.region).length !== 0) regFail.push('a table row linking two pull requests dispositioned only one of them')
  // AND THE IDENTITY TEST, in the table form too: an anchor text and a link
  // naming different pull requests is ambiguous, so the row speaks for neither
  // and suppresses nothing -- the arm that favours accepting honest work.
  const regTableCross = recordRegion(
    `## ${RECORD_SECTION}\n| a row | [#9134](x/pull/9135) disagree, and #9136 landed here |\n`, '')
  if (checkRecord([{ pr: '9136', subject: 's' }], regTableCross.region).length !== 0) regFail.push('a table row whose anchor text and link name different pull requests suppressed a mention')
  // And the LIST form is still reached: a table-only predicate would pass every
  // arm above while re-opening #752 itself. `regMention` covers that, and this
  // states it rather than leaving it to be re-derived.
  if (speaksFor('- [#9137](x/pull/9137) merged') === null) regFail.push('the list anchor stopped speaking for its own pull request')
  // AND THE ANCHOR MUST NAME ITS OWN PULL REQUEST. Dropping that identity test
  // is a one-token cleanup with no witness above it: a row whose anchor text and
  // link disagree would then speak for the text, and suppress every other number
  // on the line. Ambiguous rows speak for nobody, which is the arm that favours
  // accepting a disposition over refusing honest work.
  const regCrossLink = recordRegion(
    `## ${RECORD_SECTION}\n- [#9112](x/pull/9113) the anchor text and the link disagree. #9114 landed here.\n`, '')
  if (checkRecord([{ pr: '9114', subject: 's' }], regCrossLink.region).length !== 0) regFail.push('a row whose anchor text and link name different pull requests suppressed a mention')
  // AND THE ROW FILES. A file dispositions its own number and nothing else: a
  // misnamed file, or another number in its prose, is refused; and files alone
  // never stand in for a missing section. Then the freeze, both counts, at the
  // cap and one over, with a second table and a later section as null controls.
  pins += 12
  const rowIn = recordRegion('## other\n', '', { 9115: '- [#9115](x/pull/9115) merged\n' })
  const rowBad = recordRegion(`## ${RECORD_SECTION}\n`, '', { 9116: '- [#9117](x/pull/9117) misnamed. #9118 too.\n' })
  if (checkRecord([{ pr: '9115', subject: 's' }], rowIn.region).length !== 0) regFail.push('a row file did not disposition its own pull request')
  if (checkRecord([{ pr: '9116', subject: 's' }, { pr: '9117', subject: 's' }, { pr: '9118', subject: 's' }], rowBad.region).length !== 3) regFail.push('a misnamed row file, or a number in its prose, counted as a disposition')
  if (rowIn.sectionFound) regFail.push('row files stood in for a missing section')
  const frz = (rows, anchors) => `## ${RECORD_SECTION}\n| a |\n|---|\n${'| r |\n'.repeat(rows)}\n| b |\n|---|\n| other table |\n${'- [#9120](x/pull/9120) r\n'.repeat(anchors)}## later\n| r |\n- [#9121](x/pull/9121) r\n`
  const cap = { rows: 3, anchors: 2 }
  if (checkRowFreeze(frz(2, 2), cap).length !== 0) regFail.push('a table AT its freeze was refused, or a second table or a later section was counted')
  if (checkRowFreeze(frz(3, 2), cap).length !== 1) regFail.push('a first table one row over its freeze was not refused')
  if (checkRowFreeze(frz(2, 3), cap).length !== 1) regFail.push('one anchored row over the freeze was not refused')
  if (checkRowFreeze(frz(3, 3), cap).length !== 2) regFail.push('the two freeze counts are not independent')
  if (checkRowFreeze(`# plan\n${'| r |\n'.repeat(50)}`, cap).length !== 0) regFail.push('rows outside the section were counted')
  if (checkRowFreeze(`## ${RECORD_SECTION}\n- [#9122](x/issues/9122) an issue's row\n- [#9123](x/pull/9124) r\n`, { anchors: 0 }).length !== 0) regFail.push('the freeze counted an issue-anchored or cross-linked item as a pull-request row')
  const liveSource = rowFreezeSource
  rowFreezeSource = () => frz(ROW_FREEZE.rows, 0)
  if (rowFreezeOverPlan().length !== 1) regFail.push('the wired freeze check does not read its source, or reads it against no freeze')
  rowFreezeSource = liveSource
  const liveRows = rowFileSource
  rowFileSource = () => [['9125.md', () => '- [#9125](x/pull/9125) r\n'], ['9126.txt', () => '- [#9126](x/pull/9126) r\n']]
  if (checkRecord([{ pr: '9125', subject: 's' }, { pr: '9126', subject: 's' }], recordRegionOverTree().region).length !== 1) regFail.push('the wired record region does not read the row files')
  rowFileSource = liveRows
  // THE RECORD-CLASS PREDICATE, both ways. The positive arms pin the three
  // path classes the recursion fix carves out -- a record pull request's own
  // diff, measured on main, is exactly these (v6.7.10's window: #1749's merge
  // touched carry-*.json, docs/delivery/*.md and docs/plan-*.md and nothing
  // else). The negative arms are the null controls that keep the carve
  // out from widening. ONE code file beside the delivery row breaks the class,
  // an empty or unreadable diff fails closed. And each class is exact rather
  // than a prefix (a .bak under docs/delivery, a plan file without its wave
  // dash, a carry file without the dash, a path escaping into a subdirectory).
  pins += 17
  const rcFail = []
  if (!recordClassPaths(['docs/delivery/1749.md'])) rcFail.push('a delivery row alone did not classify as record-class')
  if (!recordClassPaths(['.claude/workflows/carry-1646.json'])) rcFail.push('a carry ledger alone did not classify as record-class')
  if (!recordClassPaths(['docs/plan-2026-09-open-issues.md'])) rcFail.push('the plan of record alone did not classify as record-class')
  if (!recordClassPaths(['docs/delivery/1746.md', '.claude/workflows/carry-1686.json', 'docs/plan-2026-09-open-issues.md'])) rcFail.push('the three record path classes together did not classify as record-class')
  if (recordClassPaths(['docs/delivery/1746.md', 'custom_components/heatpump_optimizer/some_other_module.py'])) rcFail.push('a code file beside a delivery row did not break the record class')
  if (recordClassPaths([])) rcFail.push('an empty diff classified as record-class; one that cannot be read must keep demanding the row')
  if (recordClassPaths(['docs/delivery/1746.md.bak'])) rcFail.push('a non-row file under docs/delivery classified as a record path')
  if (recordClassPaths(['docs/plan.md'])) rcFail.push('a plan file without the wave dash classified as a record path')
  if (recordClassPaths(['.claude/workflows/carry.json'])) rcFail.push('a carry file without the dash classified as a record path')
  if (recordClassPaths(['docs/plan-2026-09-open-issues.md/extra.md'])) rcFail.push('a path escaping a record class into a subdirectory classified')
  // AND THE GIT-BACKED WRAPPER, driven through a swapped diff source with no
  // repository: it must read the merge's diff, must exempt only what the pure
  // classifier exempts, and must fail closed on a diff it could not read. Without
  // this arm the wrapper could stop reading git at all -- returning
  // the recursion -- with every pure arm above still green.
  const liveDiff = mergeDiffSource
  mergeDiffSource = () => 'docs/delivery/1749.md\n.claude/workflows/carry-1646.json\n'
  if (!mergeRecordClass('0'.repeat(40))) rcFail.push('the git-backed wrapper stopped reading its diff source, or stopped exempting a record-class diff')
  mergeDiffSource = () => 'docs/delivery/1749.md\ncustom_components/heatpump_optimizer/some_other_module.py\n'
  if (mergeRecordClass('0'.repeat(40))) rcFail.push('the git-backed wrapper exempted a merge whose diff carries a code file')
  mergeDiffSource = () => ''
  if (mergeRecordClass('0'.repeat(40))) rcFail.push('the git-backed wrapper exempted a merge whose diff it could not read')
  mergeDiffSource = liveDiff
  if (rcFail.length) {
    console.log(`\nFIXTURE VACUOUS: recordClassPaths ${JSON.stringify(rcFail)}. The record-class carve-out is what ends the record-PR row recursion; unpinned, it widens to a blanket exemption (any path set passes) or narrows to nothing (the recursion returns) with the mode's other counts unchanged.`)
    return 1
  }
  // AND THE PARTITION IS WIRED. The classifier above is correct while
  // `cmdRecordDispositions` still hands `checkRecord` the whole window, which
  // is exactly the tree before the fix. So the mode's own text is read: it
  // must reach the git-backed wrapper before it counts, and the exempt merges
  // must be listed rather than silently dropped (an invisible exemption is a
  // widened bar nobody can audit).
  const rcWired = fs.readFileSync(path.join(HERE, 'policy_lint.mjs'), 'utf8')
  const rcMode = rcWired.slice(rcWired.lastIndexOf('function cmdRecordDispositions'))
  const rcModeEnd = rcMode.indexOf('\nfunction ', 10)
  const rcBody = rcModeEnd < 0 ? rcMode : rcMode.slice(0, rcModeEnd)
  if (!/mergeRecordClass\(p\.sha\)/.test(rcBody)) rcFail.push('the record mode does not classify merges through mergeRecordClass')
  if (!/checkRecord\(ordinary, region\)/.test(rcBody)) rcFail.push('the record mode still hands checkRecord the whole window instead of the non-record-class partition')
  if (!/self-disposing \(record-class\)/.test(rcBody)) rcFail.push('the record mode exempts a record-class merge without listing it as self-disposing (record-class)')
  // THE STAMP'S COPY. tools/release/stamp.py carries its own ~10-line copy of
  // the same regexes (node and python with no import between them). The
  // copy is named here so the two drifting apart is a visible edit a reviewer
  // reads, not a silent divergence.
  const stampSrc = fs.readFileSync(path.join(ROOT, 'tools', 'release', 'stamp.py'), 'utf8')
  for (const re of RECORD_CLASS_RES) {
    // A regex literal keeps the backslash of an escaped `/` in `.source`, so
    // the node form reads `\/` where the python raw string writes `/`. The
    // slash is normalised away before the comparison or the arm refuses on
    // spelling rather than on drift.
    const py = `r"${re.source.replaceAll('\\/', '/')}"`
    if (!stampSrc.includes(py)) {
      rcFail.push(`the stamp's RECORD_CLASS_RES copy is missing or has drifted from ${py}; the two predicates must move together`)
      break
    }
  }
  // The two diffs that feed the predicates must both list a rename's source
  // (#2406): a rename onto a delivery row is otherwise record-class. Each
  // needle is looked for in ITS FUNCTION'S BODY only -- this file spells the
  // needle out right here, so a whole-file search always finds itself.
  const parityFail = recordDiffParity(rcWired, stampSrc)
  if (parityFail) rcFail.push(parityFail)
  // The mutant and its null control, so the slice is not vacuous: the flag
  // dropped from mergeRecordClass's own call fails; the same flag dropped
  // from this arm's own copy of the call (outside the body) does not.
  const realCall = "git(['diff', '--no-renames', '--name-only', `${sha}^1`, String(sha)]"
  const mrcAt = rcWired.indexOf('\nfunction mergeRecordClass(')
  const mutated = rcWired.slice(0, mrcAt) + rcWired.slice(mrcAt).replace(realCall, realCall.replace("'--no-renames', ", ''))
  if (mrcAt < 0 || mutated === rcWired || !recordDiffParity(mutated, stampSrc)) {
    rcFail.push('recordDiffParity passes mergeRecordClass with --no-renames dropped from its own call (the needle found itself)')
  }
  const lastAt = rcWired.lastIndexOf(realCall)
  const elsewhere = rcWired.slice(0, lastAt) + rcWired.slice(lastAt).replace(realCall, realCall.replace("'--no-renames', ", ''))
  if (lastAt <= mrcAt || recordDiffParity(elsewhere, stampSrc)) {
    rcFail.push('recordDiffParity refuses a tree whose only change drops the flag from a copy of the call OUTSIDE mergeRecordClass (null control)')
  }
  if (rcFail.length) {
    console.log(`\nFIXTURE VACUOUS: recordClassPaths ${JSON.stringify(rcFail)}. The record-class carve-out is what ends the record-PR row recursion; unpinned, it widens to a blanket exemption (any path set passes) or narrows to nothing (the recursion returns) with the mode's other counts unchanged.`)
    return 1
  }
  // AND `--record` REFUSES TO RUN WITH NO TOKEN. Driven as a SUBPROCESS, which
  // is not ceremony. The function `requireToken` ends in `process.exit`, so an in-process
  // assertion would take this acceptance down with it. And the property being
  // pinned is the WIRING: that `cmdRecordDispositions` reaches the guard
  // before it reaches the enumeration. A pure helper asserted directly would
  // stay green with the call deleted, which is the exact shape that left this
  // mode passing on a window it never read.
  //
  // THE WINDOW IS EMPTY BY CONSTRUCTION, and the earlier `--since HEAD` was
  // not. That version asserted a property of the CLONE rather than of the
  // guard. Here `HEAD..origin/main` is empty only where `origin/main` is reachable
  // from `HEAD`. That is true on a `pull_request` checkout (the branch merged
  // into main) and false on a branch head and in a grafted or shallow
  // clone. `policy_lint_envmatrix.mjs`'s `shallow` shape is exactly that. Measured
  // there, the window was the whole history, the run enumerated 611 merges over
  // the network and exited 1. And this arm reported FIXTURE VACUOUS at a head
  // whose merge base was green -- the instrument that exists to catch an
  // environment-dependent assertion caught this one.
  //
  // `mainRef()..mainRef()` is empty in EVERY clone, shallow, grafted or full,
  // because `git log X..X` is empty for any X that resolves -- and `mainRef()`
  // is the same function the window itself uses, so the two cannot drift
  // apart. `firstParentCommits` returns [], `fetchPullsBySha` iterates an empty list
  // and issues no request, and the null control reaches `TOTAL: 0` without a
  // socket. The refusing arm never gets that far. So both arms are offline on a
  // CI runner, on a seat with no network, and under every shape in the matrix.
  //
  // The null control is the whole point of the pair: a guard that exited 2
  // whenever `--record` ran at all would satisfy the first arm alone.
  pins += 3
  const emptyWindow = mainRef()
  const recRun = (env) => {
    try {
      return { code: 0, out: execFileSync(process.execPath, [path.join(HERE, 'policy_lint.mjs'), '--record', '--since', emptyWindow], { cwd: ROOT, encoding: 'utf8', env, stdio: ['pipe', 'pipe', 'pipe'] }) }
    } catch (e) {
      return { code: e.status === undefined ? 1 : e.status, out: `${e.stdout || ''}${e.stderr || ''}` }
    }
  }
  const envNoTok = { ...process.env }
  delete envNoTok.GITHUB_TOKEN
  const noTok = recRun(envNoTok)
  const withTok = recRun({ ...process.env, GITHUB_TOKEN: 'acceptance-fixture-not-a-credential' })
  if (noTok.code !== 2) regFail.push(`--record with no GITHUB_TOKEN exited ${noTok.code}, not 2: an unenumerated window reported as a measured one`)
  if (!/needs GITHUB_TOKEN/.test(noTok.out)) regFail.push('--record with no GITHUB_TOKEN did not say which variable it needs')
  if (withTok.code !== 0 || /needs GITHUB_TOKEN/.test(withTok.out)) regFail.push(`--record with a token set exited ${withTok.code} and must reach its verdict unchanged (null control)`)
  if (regFail.length) {
    console.log(`\nFIXTURE VACUOUS: recordRegion ${JSON.stringify(regFail)}. The record's region is what makes a mention a disposition; unpinned, it can be widened back to the whole file with every other count unchanged.`)
    return 1
  }

  // THE WINDOW CACHE (dev/audit/rca/install-ratelimit.md, M1). The record job's
  // three modes share one walk of the window only while a second read is served
  // from the file the first wrote; restore the per-mode fetch and the first two
  // arms count the second fetch. Driven with counting stand-ins for the two
  // fetchers, so it is offline in every clone; `mainRef()..mainRef()` keys a
  // window that resolves in every shape. Then the WIRING, as a subprocess per
  // mode: a seeded file for that window must reach each mode's `WINDOW_CACHE:`
  // line as served, and without the flag the line must say `off`.
  pins += 7
  const wcFail = []
  const wcDir = fs.mkdtempSync(path.join(os.tmpdir(), 'policy-lint-window-'))
  try {
    const wcSince = mainRef()
    const wcFile = path.join(wcDir, 'window.json')
    let calls = 0
    const okPulls = () => (calls++, { ok: true, map: new Map([['a1', '7']]), gapShas: ['a1'] })
    const okReads = (prs) => (calls++, { fetched: new Map(prs.map(({ pr }) => [pr, { body: 'b', title: 't', comments: [], reviews: [] }])), fetchError: null })
    const badReads = () => (calls++, { fetched: new Map(), fetchError: 'HTTP 403 from fixture' })
    const commits = [{ sha: 'a1', subject: 'Merge pull request #7 from fixture' }]
    pullsByShaShared(commits, wcSince, wcFile, okPulls)
    const again = pullsByShaShared(commits, wcSince, wcFile, okPulls)
    if (calls !== 1 || again.map.get('a1') !== '7' || again.gapShas[0] !== 'a1') wcFail.push(`the commit-to-PR map was fetched ${calls} time(s) for two reads of one window, not once`)
    calls = 0
    const prs = [{ pr: '7' }]
    if (fetchWindowShared(prs, wcSince, wcFile, badReads).fetchError == null) wcFail.push('a failed per-PR fetch did not reach its caller')
    fetchWindowShared(prs, wcSince, wcFile, okReads)
    const reread = fetchWindowShared(prs, wcSince, wcFile, okReads)
    if (calls !== 2 || reread.fetched.get('7')?.body !== 'b') wcFail.push(`the per-PR reads were fetched ${calls} time(s) over a failure, a fetch and a re-read, not 2: a failure served a read or the re-read fetched again`)
    calls = 0
    fetchWindowShared([{ pr: '7' }, { pr: '8' }], wcSince, wcFile, okReads)
    pullsByShaShared(commits, wcSince, null, okPulls)
    if (calls !== 2) wcFail.push('a cache missing a pull request, or no cache file at all, served a read it does not hold (null control)')
    // A failed enumeration writes nothing: two reads over a 403 must fetch twice
    // and the file must not exist, or the saturation case this cache exists for
    // reaches --stats/--sunset as a measured window with no pull requests.
    const badPulls = () => (calls++, { ok: false, why: 'HTTP 403 from fixture' })
    const failFile = path.join(wcDir, 'failed.json')
    calls = 0
    const failed = pullsByShaShared(commits, wcSince, failFile, badPulls)
    pullsByShaShared(commits, wcSince, failFile, badPulls)
    if (calls !== 2 || failed.ok || fs.existsSync(failFile)) wcFail.push('a failed commit-to-PR enumeration was cached or served: it must fetch again and write nothing')
    const refetched = pullsByShaShared(commits, wcSince, failFile, okPulls)
    if (!refetched.ok || refetched.fromCache || refetched.map.get('a1') !== '7') wcFail.push('a read after a failed enumeration did not fetch for itself (null control)')
    // A file left from another window or head is ignored, not trusted.
    const foreignFile = path.join(wcDir, 'foreign.json')
    const foreignSeed = JSON.stringify({ key: `${windowKey(wcSince)}-foreign`, pullsBySha: { map: [['zz', '9']], gapShas: [] }, prReads: { 7: { body: 'stale' } } })
    fs.writeFileSync(foreignFile, foreignSeed)
    const foreignFile2 = path.join(wcDir, 'foreign2.json')
    fs.writeFileSync(foreignFile2, foreignSeed)
    // The same head and ANOTHER `since`: the seed above differs only in the head
    // half of the key, so a read comparing only that half (the mutant) serves it.
    const foreignSinceSeed = JSON.stringify({ key: `${'0'.repeat(40)}..${windowKey(wcSince).split('..')[1]}`, pullsBySha: { map: [['zz', '9']], gapShas: [] }, prReads: { 7: { body: 'stale' } } })
    const foreignFile3 = path.join(wcDir, 'foreign3.json')
    fs.writeFileSync(foreignFile3, foreignSinceSeed)
    const foreignFile4 = path.join(wcDir, 'foreign4.json')
    fs.writeFileSync(foreignFile4, foreignSinceSeed)
    calls = 0
    const foreign = pullsByShaShared(commits, wcSince, foreignFile, okPulls)
    const foreignReads = fetchWindowShared([{ pr: '7' }], wcSince, foreignFile2, okReads)
    if (calls !== 2 || foreign.fromCache || foreign.map.has('zz') || foreignReads.fromCache || foreignReads.fetched.get('7')?.body === 'stale') wcFail.push('a window cache keyed on another window was served instead of ignored')
    calls = 0
    const foreignSince = pullsByShaShared(commits, wcSince, foreignFile3, okPulls)
    const foreignSinceReads = fetchWindowShared([{ pr: '7' }], wcSince, foreignFile4, okReads)
    if (calls !== 2 || foreignSince.fromCache || foreignSince.map.has('zz') || foreignSinceReads.fromCache || foreignSinceReads.fetched.get('7')?.body === 'stale') wcFail.push('a window cache keyed on the same head and another since was served instead of ignored')
    const seeded = path.join(wcDir, 'seeded.json')
    fs.writeFileSync(seeded, JSON.stringify({ key: windowKey(wcSince), pullsBySha: { map: [], gapShas: [] }, prReads: {} }))
    const wants = { '--record': ['commit-to-PR map'], '--stats': ['commit-to-PR map', 'per-PR reads'], '--sunset': ['commit-to-PR map', 'per-PR reads'] }
    for (const [mode, parts] of Object.entries(wants)) {
      const run = (extra) => {
        try {
          return execFileSync(process.execPath, [path.join(HERE, 'policy_lint.mjs'), mode, '--since', wcSince, ...extra], { cwd: ROOT, encoding: 'utf8', env: { ...process.env, GITHUB_TOKEN: 'acceptance-fixture-not-a-credential' }, stdio: ['pipe', 'pipe', 'pipe'] })
        } catch (e) {
          return `${e.stdout || ''}`
        }
      }
      if (run(['--window-cache', seeded]).split('\n').find((l) => l.startsWith('WINDOW_CACHE:')) !== windowCacheLine(seeded, parts.map((p) => [p, true]))) wcFail.push(`${mode} --window-cache did not take ${parts.join(' and ')} from the file`)
      if (!run([]).split('\n').includes(windowCacheLine(null, []))) wcFail.push(`${mode} without --window-cache did not say it fetched the window itself (null control)`)
    }
  } finally {
    fs.rmSync(wcDir, { recursive: true, force: true })
  }
  if (wcFail.length) {
    console.log(`\nFIXTURE VACUOUS: window cache ${JSON.stringify(wcFail)}. The record job's three modes share one window walk through it; unpinned, each mode walks the window again on the GITHUB_TOKEN bucket every required check reads from.`)
    return 1
  }

  // #677. The enumerator is the API's pull-request number, not the subject's
  // trailing `(#N)`. Two shapes, both silent in the shipped regex: a
  // suffix-less subject, and a suffix that names an issue. The subject-mode
  // fallback must still exhibit both defects and must still say it is the
  // fallback — that is how a reader tells the two modes apart.
  pins += 8
  const enumFail = []
  const enumCommits = [
    { sha: 'a'.repeat(40), subject: 'typing: snapshots.py annotations' },
    { sha: 'b'.repeat(40), subject: 'feat: something (#587)' },
    { sha: 'c'.repeat(40), subject: 'v6.3.19: stamp Seven leftover product features' },
    { sha: 'd'.repeat(40), subject: 'fix: the shipped catalog said eleven (#710)' },
  ]
  const enumApi = new Map([
    [enumCommits[0].sha, 656],
    [enumCommits[1].sha, 655],
    [enumCommits[3].sha, 710],
  ])
  const apiEnum = enumerateMerges(enumCommits, enumApi)
  if (apiEnum.mode !== 'api') enumFail.push('api mode not reported')
  if (!apiEnum.prs.some((p) => p.pr === '656')) enumFail.push('suffix-less subject invisible under api')
  if (apiEnum.prs.some((p) => p.pr === '587')) enumFail.push('issue suffix collected under api')
  if (!apiEnum.prs.some((p) => p.pr === '655')) enumFail.push('real PR for the issue-suffix subject missing under api')
  if (apiEnum.prs.some((p) => p.sha === enumCommits[2].sha)) enumFail.push('a stamp collected under api')
  if (!apiEnum.prs.some((p) => p.pr === '710')) enumFail.push('healthy suffix dropped under api')
  const subEnum = enumerateMerges(enumCommits, null)
  if (subEnum.mode !== 'subject') enumFail.push('subject mode not reported')
  if (subEnum.prs.some((p) => p.pr === '656')) enumFail.push('suffix-less collected under subject fallback')
  if (!subEnum.prs.some((p) => p.pr === '587')) enumFail.push('issue-suffix phantom not produced by subject fallback')
  if (subEnum.prs.some((p) => p.pr === '655')) enumFail.push('subject fallback invented the API number')
  if (enumFail.length) {
    console.log(`\nFIXTURE VACUOUS: enumerateMerges ${JSON.stringify(enumFail)}. The record's window is the API's pull-request set; unpinned, a suffix-less squash is invisible and a title ending in an issue number is demanded.`)
    return 1
  }

  // D13-s1-01. A merge commit whose `/commits/<sha>/pulls` answer is `[]` must
  // recover its number from the merge commit's own subject, not drop silently. A
  // commit that is neither an API hit nor that exact GitHub shape must still
  // drop, so the fix does not turn into a second unanchored subject scan.
  pins += 5
  const gapFail = []
  const gapApi = resolvePrFromCommit('irrelevant subject', [{ number: 42 }])
  if (!gapApi || gapApi.pr !== '42' || gapApi.source !== 'api') gapFail.push('a real API row must win over the subject and report source api')
  const gapRecovered = resolvePrFromCommit('Merge pull request #900 from tvofi/some-branch', [])
  if (!gapRecovered || gapRecovered.pr !== '900') gapFail.push('an empty API answer on a real merge-commit subject did not recover the PR number')
  if (gapRecovered && gapRecovered.source !== 'subject-gap') gapFail.push('a recovered number must report source subject-gap, or a reader cannot tell it from a verified API hit')
  const gapSquash = resolvePrFromCommit('fix: a squash (#1234)', [])
  if (!gapSquash || gapSquash.pr !== '1234' || gapSquash.source !== 'subject-gap') gapFail.push('an empty API answer on a squash-shape subject (`(#N)` suffix) did not recover the PR number, though stamp.py and delivery_status.py read that shape')
  const gapStamp = resolvePrFromCommit('v6.3.19: stamp Seven leftover product features', [])
  if (gapStamp != null) gapFail.push('an empty API answer on a non-merge-commit subject (a stamp) invented a number instead of staying dropped')
  // A merge given a custom subject after the number (5756f2b1, #2379) recovers;
  // a subject that names no pull request after the template's words stays null.
  pins += 2
  const gapCustom = resolvePrFromCommit('Merge pull request #2379 (R10-SENSOR-PAYLOAD)', [])
  if (!gapCustom || gapCustom.pr !== '2379' || gapCustom.source !== 'subject-gap') gapFail.push('an empty API answer on a merge subject with a custom tail (`Merge pull request #N (title)`) did not recover the PR number, though stamp.py and delivery_status.py read it')
  for (const none of ['Merge pull request from a fork', 'Merge pull request #12x from a/b', 'Record #424 W1-G14 merge in delivery-status', "Merge branch 'main' into fix/x"]) {
    if (resolvePrFromCommit(none, []) != null) gapFail.push(`a subject naming no pull request (${JSON.stringify(none)}) read as one`)
  }
  // The subject-gap number is CONFIRMED against the pull request's own merge
  // commit (record_row.py attribute_merge's rule): a subject naming a pull
  // request that merged elsewhere is skipped and named, one nobody could read
  // voids the window (#4507).
  pins += 3
  const gapSha = 'a'.repeat(40)
  const gapGet = (merge) => () => ({ ok: true, data: { merge_commit_sha: merge } })
  if (attributeGapMerge(gapSha, '900', gapGet(gapSha)) !== 'confirmed') gapFail.push('a subject-gap number whose pull request merge_commit_sha equals the sha was not confirmed')
  if (attributeGapMerge(gapSha, '900', gapGet('b'.repeat(40))) !== 'other-merge') gapFail.push('a subject-gap number whose pull request merged at a different commit did not answer other-merge')
  if (attributeGapMerge(gapSha, '900', () => ({ ok: false, why: 'HTTP 404' })) !== 'unread') gapFail.push('a subject-gap number whose pull request could not be read did not answer unread')
  if (attributeGapMerge(gapSha, '900', () => ({ ok: true, data: null })) !== 'unread') gapFail.push('a pull request read as JSON null did not answer unread')
  pins += 1
  // The ENUMERATION, not only the helper: `fetchPullsBySha` is where the
  // refusal lives, so deleting its guard must fail here.
  pins += 3
  const gapEnumGet = (rows, merge) => (path) => (path.endsWith('/pulls') ? { ok: true, data: rows } : merge === null ? { ok: false, why: 'HTTP 404' } : { ok: true, data: { merge_commit_sha: merge } })
  const gapEnumCommits = [{ sha: gapSha, subject: 'Merge pull request #900 from tvofi/b' }]
  const gapEnumApi = fetchPullsBySha(gapEnumCommits, gapEnumGet([{ number: 42 }], 'b'.repeat(40)), 'o/r')
  if (!gapEnumApi.ok || gapEnumApi.map.get(gapSha) !== '42' || gapEnumApi.gapShas.length) gapFail.push('an enumeration API row was not taken as the number, unlisted in gapShas')
  const gapEnumOk = fetchPullsBySha(gapEnumCommits, gapEnumGet([], gapSha), 'o/r')
  if (!gapEnumOk.ok || gapEnumOk.map.get(gapSha) !== '900' || gapEnumOk.gapShas.join() !== gapSha) gapFail.push('an enumeration gap whose pull request merge_commit_sha equals the sha was not recovered and listed in gapShas')
  const gapEnumBad = fetchPullsBySha(gapEnumCommits, gapEnumGet([], 'b'.repeat(40)), 'o/r')
  if (!gapEnumBad.ok || gapEnumBad.map.size || gapEnumBad.gapShas.length || gapEnumBad.otherMerges.join() !== 'aaaaaaa #900') gapFail.push('an enumeration gap whose pull request merged at a different commit was trusted, voided the window, or went unnamed')
  pins += 4
  const gapEnumMixed = fetchPullsBySha([...gapEnumCommits, { sha: 'c'.repeat(40), subject: 'Merge pull request #901 from tvofi/c' }], (p) => (p.endsWith('/pulls') ? { ok: true, data: [] } : { ok: true, data: { merge_commit_sha: p.endsWith('/901') ? 'c'.repeat(40) : 'b'.repeat(40) } }), 'o/r')
  if (!gapEnumMixed.ok || [...gapEnumMixed.map.values()].join() !== '901') gapFail.push('one commit naming a pull request merged elsewhere cost the window its other merges')
  else if (!gapLine(gapEnumMixed).startsWith('GAP: 1 merge(s)') || !gapLine(gapEnumMixed).includes('(aaaaaaa #900)')) gapFail.push('the GAP row does not name the skipped commit')
  const gapEnumUnread = fetchPullsBySha(gapEnumCommits, gapEnumGet([], null), 'o/r')
  if (gapEnumUnread.ok !== false || !/could not be read/.test(String(gapEnumUnread.why))) gapFail.push('an enumeration gap whose pull request could not be read did not void the window')
  // An empty window asks nothing and needs no remote; one commit does (null control).
  const gapEnumEmpty = fetchPullsBySha([], () => { throw new Error('asked') }, null)
  if (!gapEnumEmpty.ok || gapEnumEmpty.map.size || fetchPullsBySha(gapEnumCommits, gapGet(gapSha), null).ok !== false) gapFail.push('an empty window was a failed enumeration, or a window with commits and no remote was not')
  // One retry, on a curl failure or a 5xx only (#4508). An answer here is what
  // curl leaves, an Error for a nonzero exit or its raw stdout, so the rule that
  // sorts it runs too. Every status is asked, since the rule is a pattern.
  const retryRun = (answers) => {
    let asked = 0
    let paused = 0
    const before = ghRetries
    const got = ghGet('/x', 'fixture', () => {
      const answer = answers[asked++]
      if (answer instanceof Error) throw answer
      return answer
    }, (ms) => { paused += ms })
    const counted = ghRetries - before
    ghRetries = before
    return `${got.ok} asked=${asked} retries=${counted} paused=${paused}`
  }
  const good = '{"n": 1}\n200'
  const dropped = new Error('Command failed: curl: (28) timed out')
  const once = 'asked=1 retries=0 paused=0'
  const twice = `asked=2 retries=1 paused=${GH_RETRY_PAUSE_MS}`
  const retryRows = [
    ['a curl failure, then an answer', [dropped, good], `true ${twice}`],
    ['two curl failures', [dropped, dropped, good], `false ${twice}`],
    ['two 503s', ['\n503', '\n503', good], `false ${twice}`],
    ['a 200 that is not JSON', ['<html>\n200', good], `false ${once}`],
    ['no status line at all', ['', good], `false ${once}`],
  ]
  for (let code = 100; code < 600; code += 1) {
    const want = code === 200 ? `true ${once}` : code >= 500 ? `true ${twice}` : `false ${once}`
    retryRows.push([`HTTP ${code}, then an answer`, [`{"message": "x"}\n${code}`, good], want])
  }
  pins += 2
  const retryWrong = retryRows.filter(([, answers, want]) => retryRun(answers) !== want)
  if (retryWrong.length) gapFail.push(`ghGet sorted ${retryWrong.length} of ${retryRows.length} answers wrongly, the first: ${retryWrong[0][0]} read ${retryRun(retryWrong[0][1])}, want ${retryWrong[0][2]}`)
  const retryWhy = [dropped, '\n404', '<html>\n200'].map((a) => ghGet('/x', 'fixture', () => { if (a instanceof Error) throw a; return a }, () => {}).why)
  if (retryWhy.join('|') !== 'curl failed (Command failed: curl: (28) timed out)|HTTP 404 from /x|unparseable JSON from /x') gapFail.push(`a failed read names its cause wrongly: ${retryWhy.join('|')}`)
  // A stamp commit whose subject happens to end in `(#N)` (62a4f29c3d, v10.4.10)
  // is not a pull request merge; when /commits/<sha>/pulls answers [], skip it
  // instead of refusing the whole window (R11-FRICTION-RED-AT-REVIEW section 0).
  pins += 3
  const stampCommit = [{ sha: gapSha, subject: 'v10.4.10: stamp buffer-room ambient fallback (#4154), DHW guess seed (#4293), cold-rank cleanup (#4289), CI flake hardening (#4291)' }]
  const gapEnumStamp = fetchPullsBySha(stampCommit, gapEnumGet([], 'b'.repeat(40)), 'o/r')
  if (!gapEnumStamp.ok || gapEnumStamp.map.size !== 0 || gapEnumStamp.gapShas.length !== 0) gapFail.push('a stamp commit ending in (#N) whose API answer is [] refused the window or recovered a PR number')
  const gapEnumStampApi = fetchPullsBySha(stampCommit, gapEnumGet([{ number: 4291 }], 'b'.repeat(40)), 'o/r')
  if (!gapEnumStampApi.ok || gapEnumStampApi.map.get(gapSha) !== '4291' || gapEnumStampApi.gapShas.length !== 0) gapFail.push('a stamp-shaped subject with a real API row did not trust the API row')
  const gapEnumSquashBad = fetchPullsBySha([{ sha: gapSha, subject: 'fix: a squash (#900)' }], gapEnumGet([], 'b'.repeat(40)), 'o/r')
  if (!gapEnumSquashBad.ok || gapEnumSquashBad.map.size || gapEnumSquashBad.otherMerges.length !== 1) gapFail.push('a non-stamp squash-shaped subject whose pull request merged at a different commit was trusted or not named')
  if (gapFail.length) {
    console.log(`\nFIXTURE VACUOUS: resolvePrFromCommit ${JSON.stringify(gapFail)}. Measured D13-s1-01: 52 of 253 window merges answered [] and were dropped rather than recovered.`)
    return 1
  }

  pins += 1
  const wiredNames = CORPUS_CHECKS.map((f) => f.name || '(anonymous)').join(',')
  if (wiredNames !== CORPUS_CHECK_NAMES.join(',')) {
    console.log(`\nFIXTURE VACUOUS: CORPUS_CHECKS is wired as [${wiredNames}], expected [${CORPUS_CHECK_NAMES.join(',')}]. A check missing from the list never runs; one replaced by a no-op, a duplicate or an unwrapped \`checkCoverage\` runs and measures nothing. The count is derived from this list rather than carried, so adding a fifth check names it here once.`)
    return 1
  }

  // `--list` DISCOVERABILITY. The pin above holds what RUNS to
  // `CORPUS_CHECK_NAMES`. It says nothing about `CHECKS`, the separate registry
  // `cmdList` prints, so a check wired into the sweep but absent from `CHECKS`
  // runs on every pull request and is invisible to a seat asking `--list` which
  // checks exist. That happened to `orphan-caps`, `row-freeze` and
  // `rule-binding` (#1137). The entry's own `fn` carries the correspondence (see
  // `CHECKS`), and BOTH directions are held. A wired name no entry lists is a
  // check that runs undiscoverably, and an entry naming a function that is not
  // wired advertises a check that no longer runs. Duplicates are reported too,
  // because two entries for one function is a listing that over-reports just as
  // the missing three under-reported.
  pins += 1
  const listedFns = CHECKS.filter((c) => c.fn).map((c) => c.fn)
  const unlisted = CORPUS_CHECK_NAMES.filter((n) => !listedFns.includes(n))
  const unknown = listedFns.filter((n) => !CORPUS_CHECK_NAMES.includes(n))
  const dupes = listedFns.filter((n, i) => listedFns.indexOf(n) !== i)
  if (unlisted.length || unknown.length || dupes.length) {
    console.log(`\nFIXTURE VACUOUS: --list and the corpus sweep disagree. Wired but with no CHECKS entry: [${unlisted.join(', ')}] -- such a check runs on every pull request and no \`--list\` reader learns it exists. Listed but not wired: [${unknown.join(', ')}] -- such an entry advertises a check that no longer runs. Listed twice: [${dupes.join(', ')}]. Each entry that lists a wired check carries \`fn\`, and every name in CORPUS_CHECK_NAMES must appear on exactly one.`)
    return 1
  }

  // The harness below swaps `coverageFileSource`, so it cannot see that binding's
  // PRODUCTION default -- and that default is production code. `() => []` there
  // disables coverage completely and silently: `checkCoverage` coalesces on
  // `files ?? trackedFiles().list`, and an empty array is neither null nor
  // undefined, so the scan runs over nothing while every pin stays green. Pin
  // the default before swapping it. This is the line the review's attack J
  // named, and fixing a check by adding an untested line to production is the
  // shape it exists to refuse.
  pins += 1
  // The property is "coalesces away", not "is spelled null". `checkCoverage`
  // reads the tracked tree for anything `??` discards, so the test coalesces
  // against a sentinel rather than comparing to a literal. Asserting `!== null`
  // refused `() => {}` (an arrow with an empty BLOCK body, the canonical
  // no-op idiom) while its detection stayed correct. That is a false refusal on a
  // plausible edit, and the same substitution of spelling for property that the
  // friction parser made against backticked identifiers two rounds earlier.
  const TRACKED_TREE = Symbol('tracked-tree')
  if ((coverageFileSource() ?? TRACKED_TREE) !== TRACKED_TREE) {
    console.log(`\nFIXTURE VACUOUS: coverageFileSource's production default returned ${JSON.stringify(coverageFileSource())}, which \`??\` does not discard. Only a nullish default makes checkCoverage read the tracked tree; any other value is scanned instead, and an empty array scans nothing.`)
    return 1
  }

  // Driven through the WRAPPER, not through `checkCoverage` directly, so what
  // the wired function does is pinned and not merely what it is called.
  const drive = (files) => {
    const prev = coverageFileSource
    coverageFileSource = () => files
    try { return coverageOverTree() } finally { coverageFileSource = prev }
  }

  // RULE BINDING, driven on the same terms and for the same reason. Each of its
  // three refusals is FALSE on a healthy tree, so none has a natural witness --
  // exactly the shape that shipped three checks measuring nothing, named in
  // policy_lint_mutants.mjs. The production default is pinned BEFORE the swap:
  // `() => []` there would make `checkRuleBinding` destructure an array, read
  // `tracked`, `corpus` and `rules` as undefined and throw rather than measure. Also,
  // `() => ({ tracked: [], corpus: [], rules: [] })` would scan an empty
  // tree silently, which is the coverage defect one file over.
  pins += 1
  const LIVE_BINDING = Symbol('live-rule-binding')
  if ((ruleBindingSource() ?? LIVE_BINDING) !== LIVE_BINDING) {
    console.log(`\nFIXTURE VACUOUS: ruleBindingSource's production default returned ${JSON.stringify(ruleBindingSource())}, which \`??\` does not discard. Only a nullish default makes checkRuleBinding read the tracked tree; any other model is measured instead, and an empty one measures nothing.`)
    return 1
  }
  // Through the WRAPPER, so what is wired is what is pinned.
  const driveBinding = (model) => {
    const prev = ruleBindingSource
    ruleBindingSource = () => model
    try { return ruleBindingOverTree() } finally { ruleBindingSource = prev }
  }
  const bindingClean = {
    tracked: ['CLAUDE.md', 'tools/audit/briefs/fixer.md', '.claude/rules/a-rule.md', 'src/app.py'],
    corpus: ['CLAUDE.md', 'tools/audit/briefs/fixer.md', '.claude/rules/a-rule.md'],
    rules: [{ file: '.claude/rules/a-rule.md', globs: ['CLAUDE.md', 'tools/audit/briefs/**', '.claude/rules/**'] }],
  }
  // A bound live roster, and an archived roster and a fixture carry the
  // carry-home arm must leave alone, so the over-fire check below drives it.
  bindingClean.tracked.push('dev/programme/rosters/wave-r1-groups.json', 'dev/archive/rosters/wave-1-groups.json', 'tools/policy/fixtures/carry-1.json')
  bindingClean.rules.push({ file: CARRY_RULE, globs: ['dev/programme/rosters/*.json'] })
  const bindingArms = [
    ['unscoped', { ...bindingClean, rules: [{ file: '.claude/rules/a-rule.md', globs: null }] }, 'declares no'],
    ['dead glob', { ...bindingClean, rules: [{ file: '.claude/rules/a-rule.md', globs: [...bindingClean.rules[0].globs, 'docs/gone/**'] }] }, 'matches no tracked file'],
    ['unbound corpus file', { ...bindingClean, rules: [{ file: '.claude/rules/a-rule.md', globs: ['.claude/rules/**'] }] }, 'no `.claude/rules/*.md` binds'],
    // The #2408 shape: a live roster in a home the carry rule's globs dropped,
    // while every glob it kept still matches something.
    ['unbound carry home', { ...bindingClean, tracked: [...bindingClean.tracked, '.claude/workflows/wave-x-groups.json'] }, 'live carry destination'],
  ]
  pins += bindingArms.length + 1
  for (const [name, model, needle] of bindingArms) {
    const hits = driveBinding(model)
    if (hits.some((f) => f.check === 'rule-binding' && f.message.includes(needle))) continue
    console.log(`\nFIXTURE VACUOUS: the rule-binding '${name}' arm produced ${JSON.stringify(hits.map((f) => f.message.slice(0, 60)))} against a model built to trip it. A refusal with no witness is deletable in silence.`)
    return 1
  }
  const bindingClear = driveBinding(bindingClean)
  if (bindingClear.length) {
    console.log(`\nFIXTURE OVER-FIRES: rule-binding produced ${bindingClear.length} finding(s) against a model where every glob matches, every corpus file is bound and no rule is unscoped, e.g. ${JSON.stringify(bindingClear[0].message.slice(0, 120))}`)
    return 1
  }
  // Every budget comparison, driven for real. On a healthy corpus each is FALSE
  // and therefore witnessless, which is how all four came to be independently
  // deletable in silence. An impossible budget gives each one a witness; a
  // generous one proves none of them fires on a corpus that is fine.
  const capClasses = ['file', 'filetokens', 'floor', 'corpus', 'role']
  const tinyBudget = {
    files: Object.fromEntries(policyFiles().map((f) => [f, 0])),
    files_tokens: Object.fromEntries(policyFiles().map((f) => [f, 0])),
    always_loaded_tokens: 0,
    corpus_tokens: 0,
    roles: { probe: { opens: ['CLAUDE.md'], cap: 0 } },
  }
  const hugeBudget = {
    files: Object.fromEntries(policyFiles().map((f) => [f, 1e9])),
    files_tokens: Object.fromEntries(policyFiles().map((f) => [f, 1e9])),
    always_loaded_tokens: 1e9,
    corpus_tokens: 1e9,
    roles: { probe: { opens: ['CLAUDE.md'], cap: 1e9 } },
  }
  const classOf = (f) =>
    f.where === '(always-loaded set)' ? 'floor'
      : f.where === '(whole corpus)' ? 'corpus'
        : f.where.startsWith('(role ') ? 'role'
          : f.where === '(per-file token caps)' || /files_tokens/.test(f.message) ? 'filetokens' : 'file'
  const tinyHits = new Set(checkBudgets(policyFiles(), tinyBudget).map(classOf))
  pins += capClasses.length + 1
  for (const cls of capClasses) {
    if (tinyHits.has(cls)) continue
    console.log(`\nFIXTURE VACUOUS: the '${cls}' budget comparison produced nothing against a zero budget, so deleting it would change no output. Every cap is false on a healthy corpus and therefore has no witness unless one is driven.`)
    return 1
  }
  pins += 1
  const goneHits = checkBudgets(policyFiles(), { ...hugeBudget, roles: { probe: { opens: ['CLAUDE.md', 'dev/no-such-dir/moved.md'], cap: 1e9 } } })
  if (!goneHits.some((f) => f.where === '(role probe)' && f.message.includes('dev/no-such-dir/moved.md') && !f.message.includes('CLAUDE.md'))) {
    console.log(`\nFIXTURE VACUOUS: a role sample naming a path absent from the tree produced no finding naming that path alone, so a moved file leaves its role cap measuring a surface no seat opens.`)
    return 1
  }
  const hugeHits = checkBudgets(policyFiles(), hugeBudget)
  if (hugeHits.length) {
    console.log(`\nFIXTURE OVER-FIRES: the budget check produced ${hugeHits.length} finding(s) against a budget nothing can exceed, e.g. ${JSON.stringify(hugeHits[0].message.slice(0, 120))}`)
    return 1
  }

  // The zero/huge pair pins that each comparison exists and has the right sign
  // AT THE EXTREMES. It does not pin that it compares against the RECORDED
  // number: the #615 review measured `> cap * 2` passing the whole acceptance
  // on three of the four classes, rc=0, no VACUOUS line. A scale factor is a
  // plausible edit and it silently triples the headroom.
  //
  // The boundary is what pins it, and the measured value comes from the check's
  // own output rather than from a second implementation of the measurement --
  // re-deriving it here would be the proxy substitution this acceptance keeps
  // producing. At cap = measured the strict `>` must stay silent; at
  // cap = measured - 1 it must fire. `> cap * 2` stays silent at both and is
  // caught by the second.
  const measuredFrom = (findings) => {
    const m = {}
    for (const f of findings) {
      const n = /^(?:about )?(\d+) (?:tokens|lines)\b/.exec(f.message)
      if (n) m[`${classOf(f)}|${f.where}`] = Number(n[1])
    }
    return m
  }
  const atMeasured = measuredFrom(checkBudgets(policyFiles(), tinyBudget))
  const scaled = (delta) => {
    const files = {}
    const files_tokens = {}
    for (const f of policyFiles()) files[f] = (atMeasured[`file|${f}`] ?? 0) + delta
    for (const f of policyFiles()) files_tokens[f] = (atMeasured[`filetokens|${f}`] ?? 0) + delta
    return {
      files,
      files_tokens,
      always_loaded_tokens: (atMeasured['floor|(always-loaded set)'] ?? 0) + delta,
      corpus_tokens: (atMeasured['corpus|(whole corpus)'] ?? 0) + delta,
      roles: { probe: { opens: ['CLAUDE.md'], cap: (atMeasured['role|(role probe)'] ?? 0) + delta } },
    }
  }
  pins += capClasses.length + 1
  const exactHits = checkBudgets(policyFiles(), scaled(0))
  if (exactHits.length) {
    console.log(`\nFIXTURE OVER-FIRES: a cap set to exactly the measured value produced ${exactHits.length} finding(s); the comparison is not strict, e.g. ${JSON.stringify(exactHits[0].message.slice(0, 120))}`)
    return 1
  }
  const underHits = new Set(checkBudgets(policyFiles(), scaled(-1)).map(classOf))
  for (const cls of capClasses) {
    if (underHits.has(cls)) continue
    console.log(`\nFIXTURE VACUOUS: the '${cls}' comparison stayed silent against a cap one below the measured value, so it is not comparing against the recorded number. A constant factor or offset on that cap would pass every other pin here.`)
    return 1
  }

  // The working band. Three properties, none of which has a witness on a
  // healthy corpus: it applies to the five aggregates, it does NOT apply to the
  // per-file caps, and the ratchet still bites one band later. Deleting
  // `_band`'s effect, or leaking it to the file comparison, are both plausible
  // one-token edits and each passes every pin above.
  //
  // The boundary is what pins the arithmetic. At cap = measured - band the
  // aggregates are exactly at their ceiling and the strict `>` must stay
  // silent, while the SAME caps refuse every file, which is the leak test. One
  // token lower and all three aggregates must fire -- `cap * 2`, `cap + 1e9`
  // and a band applied unconditionally all stay silent there.
  const BAND_PROBE = 500
  const banded = (delta) => ({ ...scaled(delta), _band: BAND_PROBE })
  pins += 3
  const atCeiling = checkBudgets(policyFiles(), banded(-BAND_PROBE))
  const ceilingClasses = new Set(atCeiling.map(classOf))
  for (const cls of ['floor', 'corpus', 'role']) {
    if (!ceilingClasses.has(cls)) continue
    console.log(`\nFIXTURE OVER-FIRES: the '${cls}' comparison fired with the cap one band below the measured value, so _band is not being added to it. A band nothing honours is a band that silently is not there.`)
    return 1
  }
  if (!ceilingClasses.has('file')) {
    console.log(`\nFIXTURE VACUOUS: the per-file comparison stayed silent with every file cap ${BAND_PROBE} below its measured size, so _band is leaking into the per-file caps. Those are a per-document ratchet and are compared exactly; a band there buys silent growth in every capped file at once.`)
    return 1
  }
  const pastBand = new Set(checkBudgets(policyFiles(), banded(-BAND_PROBE - 1)).map(classOf))
  for (const cls of ['floor', 'corpus', 'role']) {
    if (pastBand.has(cls)) continue
    console.log(`\nFIXTURE VACUOUS: the '${cls}' comparison stayed silent one token past its cap plus _band, so the band does not end. The band is working room, not an exemption -- the ratchet has to bite one band later.`)
    return 1
  }
  // And the default. Every budget injected above omits `_band`, so the whole
  // acceptance would still pass if an absent band read as some non-zero number.
  pins += 1
  if (bandOf({}) !== 0 || bandOf({ _band: 'wide' }) !== 0 || bandOf({ _band: -1 }) !== 0) {
    console.log(`\nFIXTURE VACUOUS: an absent, unparseable or negative _band does not read as 0, so a budget file that never opted in would be compared against a ceiling nobody recorded.`)
    return 1
  }

  // The recorded-number barrier (#1583's review). Every malformed spelling of
  // each cap class, one at a time on the budget nothing can exceed: each must
  // produce a finding where the generous budget produced none, which is the
  // null control the OVER-FIRES pin above already holds. Before the barrier a
  // NaN, Infinity, string or object cap compared false and a null or absent
  // aggregate was skipped, so every arm here was silent. Every
  // spelling Number() would have coerced into a number is here too: a
  // string with an exponent, padding or a hex prefix, and a one-element array.
  const CAP_BAD = { nan: NaN, infinity: Infinity, 'minus-infinity': -Infinity, null: null, absent: undefined, string: '1000000000', word: 'nan', exponent: '1e12', padded: ' 1e12', hex: '0x1000000', 'one-element-array': [1e12], bool: true, negative: -1, fraction: 0.5, unsafe: 1e300, object: {}, array: [] }
  const capSlots = {
    file: (bgt, v) => { bgt.files[policyFiles()[0]] = v },
    filetokens: (bgt, v) => { bgt.files_tokens[policyFiles()[0]] = v },
    floor: (bgt, v) => { bgt.always_loaded_tokens = v },
    corpus: (bgt, v) => { bgt.corpus_tokens = v },
    role: (bgt, v) => { bgt.roles.probe.cap = v },
  }
  pins += 1
  const capSilent = []
  for (const [cls, set] of Object.entries(capSlots)) {
    for (const [name, v] of Object.entries(CAP_BAD)) {
      const bgt = { ...hugeBudget, files: { ...hugeBudget.files }, files_tokens: { ...hugeBudget.files_tokens }, roles: { probe: { ...hugeBudget.roles.probe } } }
      set(bgt, v)
      if (v === undefined && cls !== 'file') delete bgt[cls === 'floor' ? 'always_loaded_tokens' : cls === 'corpus' ? 'corpus_tokens' : 'roles']
      const found = checkBudgets(policyFiles(), bgt).filter((f) => classOf(f) === cls)
      if (!found.length) capSilent.push(`${cls}=${name}`)
      // A non-finite cap is refused as one, not as a fraction: the seat reads
      // the message to learn what to restore.
      else if (typeof v === 'number' && !Number.isFinite(v) && !found.some((f) => /unlimited raise/.test(f.message))) capSilent.push(`${cls}=${name} (refused, but not named non-finite)`)
    }
  }
  // The band, on caps one band below the measurement: a malformed band must
  // be refused by name AND read as 0, so all three aggregates still fire. Before
  // #1595's review, Number() read "1e12" as a band that silenced them.
  for (const [name, v] of Object.entries(CAP_BAD)) {
    if (v === undefined) continue // absent is the documented default of 0
    const bgt = { ...banded(-BAND_PROBE), _band: v }
    const found = checkBudgets(policyFiles(), bgt)
    const classes = new Set(found.map(classOf))
    const named = found.some((f) => f.where === '(working band)')
    if (!named || !['floor', 'corpus', 'role'].every((c) => classes.has(c))) capSilent.push(`_band=${name}${named ? ' (refused, but lifted a cap)' : ''}`)
  }
  if (capSilent.length) {
    console.log(`\nFIXTURE VACUOUS: the budget check compared a malformed cap as within budget: ${capSilent.join(', ')}. A cap that is not a whole, finite, non-negative number is an unlimited raise unless it is refused.`)
    return 1
  }
  // The token table itself: deleting it must fire, or the per-file size cap
  // (D11-s2-01) goes by deleting one key.
  pins += 1
  if (!checkBudgets(policyFiles(), { ...hugeBudget, files_tokens: undefined }).some((f) => f.where === '(per-file token caps)')) {
    console.log('\nFIXTURE VACUOUS: a budget with no files_tokens table produced no finding, so every file\'s size cap can be deleted at once in silence')
    return 1
  }

  // Orphan caps. A cap on a file no POLICY_GLOBS pattern matches is compared
  // against nothing, which made "give it a cap" a way out of the corpus. False
  // on a healthy tree like every other budget property, so it is driven.
  pins += 3
  const driveOC = (budget) => {
    const prev = orphanCapBudgetSource
    orphanCapBudgetSource = () => budget
    try { return orphanCapsOverTree() } finally { orphanCapBudgetSource = prev }
  }
  if (orphanCapBudgetSource() !== undefined) {
    console.log(`\nFIXTURE VACUOUS: orphanCapBudgetSource's production default is not undefined, so the wired check reads a budget nobody recorded.`)
    return 1
  }
  const ORPHAN = 'docs/a-file-no-glob-matches.md'
  const ocRot = driveOC({ files: { ...Object.fromEntries(policyFiles().map((f) => [f, 1])), [ORPHAN]: 1 } })
  if (ocRot.length !== 1 || ocRot[0].where !== ORPHAN) {
    console.log(`\nFIXTURE VACUOUS: checkOrphanCaps did not report ${ORPHAN} exactly once (got ${JSON.stringify(ocRot.map((f) => f.where))}); a cap that measures nothing would read exactly like one that holds.`)
    return 1
  }
  // The token table is a second door: a file deleted with its `files` cap but
  // not its `files_tokens` one left a token cap measuring nothing (the retired
  // orchestrator turn's), which only the line table was checked for.
  pins += 1
  const allCaps = Object.fromEntries(policyFiles().map((f) => [f, 1]))
  const ocTok = driveOC({ files: allCaps, files_tokens: { ...allCaps, [ORPHAN]: 1 } })
  if (ocTok.length !== 1 || ocTok[0].where !== ORPHAN || !/files_tokens/.test(ocTok[0].message)) {
    console.log(`\nFIXTURE VACUOUS: checkOrphanCaps did not report ${ORPHAN}'s files_tokens cap exactly once (got ${JSON.stringify(ocTok.map((f) => f.where))}); a token cap on a deleted file would read exactly like one that holds.`)
    return 1
  }
  const ocOk = driveOC({ files: allCaps, files_tokens: allCaps })
  if (ocOk.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkOrphanCaps reported ${ocOk.length} finding(s) with every cap on a measured file, e.g. ${JSON.stringify(ocOk[0].where)}`)
    return 1
  }

  // Required contexts (#957). On a healthy tree the live set EQUALS the recorded
  // shape and the corpus states no literal, so every property here is false and
  // witnessless -- the exact shape all three deletable checks at the top of
  // policy_lint_mutants.mjs had. Driven, through the wired wrapper with swapped
  // sources, and BOTH ways where the sign matters. The drives are synthetic on
  // purpose: the acceptance runs offline (the mutants lane imports it per
  // mutant), so the live API can be one of its inputs only by injection.
  //
  // The null arm is the FAILURE-MODE CONTROL the class owes for asserting live
  // state. A fetch that cannot look must produce no finding AND the line that
  // says so -- a skip without its line reads exactly like a pass, and a red on
  // an outage would block every merge through `policy-docs` itself.
  const driveRC = (source, fixtureText, sites) => {
    const prevS = requiredContextsSource
    const prevF = requiredContextsFixtureSource
    const prevSites = requiredContextsSitesSource
    const said = []
    const real = console.log
    console.log = (...a) => said.push(a.join(' '))
    try {
      // A VALUE, wrapped here -- `null` means "the fetch returned nothing",
      // which the wrapper must be able to hand the check without falling back
      // to the production fetch the way its own null default does.
      requiredContextsSource = () => source
      requiredContextsFixtureSource = fixtureText === undefined ? null : () => fixtureText
      requiredContextsSitesSource = sites === undefined ? null : () => sites
      return { found: requiredContextsOverTree(), said }
    } finally {
      requiredContextsSource = prevS
      requiredContextsFixtureSource = prevF
      requiredContextsSitesSource = prevSites
      console.log = real
    }
  }
  if (requiredContextsSource !== null || requiredContextsFixtureSource !== null || requiredContextsSitesSource !== null) {
    console.log('\nFIXTURE VACUOUS: a required-contexts source is not back at its production default; the wired check would read an injected state, not the tree and the API')
    return 1
  }
  const RC_THREE = { contexts: ['policy-docs', 'probe-a', 'probe-b'], count: 3, rulesets: [1] }
  const rcFixture = (contexts, rulesets = [1]) => JSON.stringify({ contexts, rulesets })
  const rcRot = '.claude/workflows/fixtures/policy-rot/required-contexts.md'
  const rcRotText = read(rcRot)
  if (rcRotText == null) {
    console.log(`\nFIXTURE VACUOUS: ${rcRot} is missing; the literal shapes of the required-contexts check are deletable in silence`)
    return 1
  }
  // One pin per literal SHAPE (three regexes, one finding each from the rot
  // fixture's three unguarded lines), plus the message substring that says
  // what the literal was checked against.
  pins += 4
  const lit = driveRC(RC_THREE, rcFixture(RC_THREE.contexts), [rcRot])
  if (lit.found.length !== 3 || !lit.found.every((f) => f.check === 'required-contexts')) {
    console.log(`\nFIXTURE VACUOUS: the required-contexts literal scan produced ${lit.found.length} finding(s) on the rot fixture, 3 required (one per literal shape). A deleted regex in REQUIRED_CONTEXT_RES survives here in silence.`)
    return 1
  }
  if (!lit.found.some((f) => f.message.includes('the live ruleset returns 3'))) {
    console.log('\nFIXTURE VACUOUS: no required-contexts finding names the live count it checked against, so a comparison against a constant would pass this pin')
    return 1
  }
  // The history guard: the rot fixture's two guarded lines carry the same
  // stale literal (a table row and a per-PR row) and must produce nothing --
  // over-firing on dated records is what would get this class bypassed.
  const litLines = lit.found.map((f) => rcRotText.split('\n')[Number(f.where.split(':')[1]) - 1] || '')
  if (litLines.some((l) => /^\s*(?:\||-\s*\[#\d+\])/.test(l))) {
    console.log('\nFIXTURE OVER-FIRES: a required-contexts finding landed on a table or per-PR row, which is a dated record, not a live claim')
    return 1
  }
  // Drift, both directions: the next ruleset change reddens within one push,
  // NAME by name -- a count alone would pass a swap.
  pins += 2
  const grew = driveRC({ ...RC_THREE, contexts: [...RC_THREE.contexts, 'probe-new'], count: 4 }, rcFixture(RC_THREE.contexts), [])
  if (grew.found.length !== 1 || !grew.found[0].message.includes('which the recorded shape lacks') || !grew.found[0].message.includes('probe-new')) {
    console.log('\nFIXTURE VACUOUS: a context the live set gained over the recorded shape was not reported by name; the next ruleset change would not redden the tree')
    return 1
  }
  const shrank = driveRC({ contexts: RC_THREE.contexts.slice(0, 2), count: 2, rulesets: [1] }, rcFixture(RC_THREE.contexts), [])
  if (shrank.found.length !== 1 || !shrank.found[0].message.includes('no longer returns it') || !shrank.found[0].message.includes('probe-b')) {
    console.log('\nFIXTURE VACUOUS: a context the live set dropped was not reported by name; a retired required context would read as still recorded')
    return 1
  }
  // Drift by RULESET ID, both directions (#1300). The context names above are
  // only half the boundary. A ruleset change that moves WHICH ruleset supplies
  // the required contexts, leaving the names byte-identical, read as 0 findings
  // against a fixture that recorded a different ruleset. The committed
  // fixture did that (`main-protect` 22628467 against a boundary drawing the checks
  // from `main-protect-checks` 23698884). That left the check blind to the exact
  // drift the fixture exists to expose. Each arm is 1 finding, not 2: the
  // contexts agree, only the id moved.
  pins += 3
  const idGrew = driveRC({ ...RC_THREE, rulesets: [1, 2] }, rcFixture(RC_THREE.contexts, [1]), [])
  if (idGrew.found.length !== 1 || !idGrew.found[0].message.includes('ruleset `2`')) {
    console.log('\nFIXTURE VACUOUS: a ruleset the live boundary gained as a source of the required contexts was not reported by id; a boundary whose checks moved to a new ruleset would read as unchanged')
    return 1
  }
  const idShrank = driveRC({ ...RC_THREE, rulesets: [1] }, rcFixture(RC_THREE.contexts, [1, 2]), [])
  if (idShrank.found.length !== 1 || !idShrank.found[0].message.includes('`2` is recorded in `rulesets`')) {
    console.log('\nFIXTURE VACUOUS: a recorded ruleset id the live boundary no longer draws the contexts from was not reported; a retired ruleset would read as still recorded')
    return 1
  }
  // An ABSENT record fires too. Skipping it would reinstate the same blindness
  // by deletion: drop the `rulesets` key and a ruleset move is invisible again.
  const idAbsent = driveRC(RC_THREE, JSON.stringify({ contexts: RC_THREE.contexts }), [])
  if (idAbsent.found.length !== 1 || !idAbsent.found[0].message.includes('ruleset `1`')) {
    console.log('\nFIXTURE VACUOUS: a fixture naming no rulesets did not fire; deleting the key would make a ruleset move invisible again')
    return 1
  }
  // Every other ruleset FIELD (D11-s1-01, class I3): a parameter that moves
  // while the names and ids stay put is reported by its leaf, a field GitHub
  // rewrites (RULESET_VOLATILE) is not. And objects fetched against a fixture
  // recording none fire -- the absent-record shape `rulesets` already pins.
  pins += 3
  const RS_HIDDEN = { id: 1, name: 'n', rules: [{ type: 'pull_request', parameters: { dismiss_stale_reviews_on_push: false } }] }
  const RS = { ...RS_HIDDEN, bypass_actors: [] }
  const withObj = (o) => ({ ...RC_THREE, objects: { 1: o } })
  const rsFixture = JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RS } })
  const param = driveRC(withObj({ ...RS, rules: [{ type: 'pull_request', parameters: { dismiss_stale_reviews_on_push: true } }] }), rsFixture, [])
  if (param.found.length !== 1 || !param.found[0].message.includes('dismiss_stale_reviews_on_push')) {
    console.log(`\nFIXTURE VACUOUS: a ruleset parameter that moved with the context names and ids unchanged produced ${param.found.length} finding(s) naming it, 1 required; the review boundary could change with this check green`)
    return 1
  }
  const volatile = driveRC(withObj({ ...RS, name: 'renamed', updated_at: 'now' }), rsFixture, [])
  if (volatile.found.length) {
    console.log(`\nFIXTURE OVER-FIRES: a RULESET_VOLATILE field GitHub rewrites produced ${volatile.found.length} finding(s)`)
    return 1
  }
  // A leaf only the LIVE object carries (a bypass actor or rule added since the
  // record) fires by name: the comparison walks both sides' keys, not the
  // record's alone. A nested field sharing a volatile key's name still counts,
  // and a reordered array does not.
  pins += 3
  const rsUnaccounted = JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RS_HIDDEN } })
  const RS_WIDE = { ...RS, bypass_actors: [{ actor_type: 'OrganizationAdmin', bypass_mode: 'always' }] }
  const added = driveRC(withObj(RS_WIDE), rsUnaccounted, [])
  if (!added.found.length || !added.found.every((f) => f.message.includes('bypass_actors') && f.message.includes('(absent) recorded'))) {
    console.log(`\nFIXTURE VACUOUS: a bypass actor present live and absent from the record produced ${added.found.length} finding(s) naming it; a widened bypass would read as unchanged`)
    return 1
  }
  // A recorded field the live read omits whole (`bypass_actors` for a token
  // without admin) is a printed skip, never a finding; a field the read
  // carried but emptied still fires.
  pins += 1
  const RSB = { ...RS, bypass_actors: [{ actor_id: null, actor_type: 'DeployKey', bypass_mode: 'always' }] }
  const rsbFixture = JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RSB } })
  const unread = driveRC(withObj(RS_HIDDEN), rsbFixture, [])
  if (unread.found.length || !unread.said.some((l) => /^\s*skip\s+required-contexts\b/.test(l) && l.includes('`bypass_actors`') && l.includes('UNCHECKED'))) {
    console.log(`\nFIXTURE VACUOUS: a recorded field the live read omits produced ${unread.found.length} finding(s) and ${unread.said.length} skip line(s); it must be a printed skip and no finding, or every Actions run goes red`)
    return 1
  }
  pins += 4
  for (const v of [[], null]) {
    const emptied = driveRC(withObj({ ...RSB, bypass_actors: v }), rsbFixture, [])
    if (!emptied.found.length || !emptied.found.every((f) => f.message.includes('bypass_actors'))) {
      console.log(`\nFIXTURE VACUOUS: a bypass list the live read carried as ${JSON.stringify(v)} produced ${emptied.found.length} finding(s); the skip must cover an omitted field only`)
      return 1
    }
  }
  // Only RULESET_TOKEN_HIDDEN may be omitted: a live read missing any other
  // recorded field is a removal, and the one skip line matches env-matrix's
  // exemption exactly.
  const RSC = { ...RSB, enforcement: 'active' }
  const gone = driveRC(withObj(RSB), JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RSC } }), [])
  if (!gone.found.some((f) => f.message.includes('`enforcement`')) || gone.said.some((l) => l.includes('`enforcement`'))) {
    console.log(`\nFIXTURE VACUOUS: a recorded enforcement field missing from the live read produced ${gone.found.length} finding(s); only a token-hidden field may be skipped`)
    return 1
  }
  if (!unread.said.some((l) => TOKEN_HIDDEN_SKIP_RE.test(l))) {
    console.log('\nFIXTURE VACUOUS: the token-hidden skip line no longer matches TOKEN_HIDDEN_SKIP_RE; env-matrix would refuse the line every Actions run prints')
    return 1
  }
  // The other direction (the #4885 review): a token-hidden field the RECORD
  // omits. Undeclared it is an error whichever token reads; declared in
  // `ruleset_unrecorded` it is one printed skip whichever token reads, and the
  // declaration silences that field of that ruleset and nothing else.
  pins += 8
  const unaccounted = driveRC(withObj(RS_HIDDEN), rsUnaccounted, [])
  if (unaccounted.found.length !== 1 || !unaccounted.found[0].message.includes('neither recorded nor declared')) {
    console.log(`\nFIXTURE VACUOUS: a record omitting \`bypass_actors\` undeclared produced ${unaccounted.found.length} finding(s) under a token that cannot read it, 1 required; CI would pass what an admin run refuses`)
    return 1
  }
  const declaring = (o, d) => JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: o }, ruleset_unrecorded: d })
  const rsDeclared = declaring(RS_HIDDEN, { 1: ['bypass_actors'] })
  for (const [who, o] of [['admin', RS_WIDE], ['non-admin', RS_HIDDEN]]) {
    const d = driveRC(withObj(o), rsDeclared, [])
    if (d.found.length || d.said.filter((l) => TOKEN_HIDDEN_SKIP_RE.test(l)).length !== 1 || unexpectedSkips(d.said.join('\n')).length) {
      console.log(`\nFIXTURE VACUOUS: a declared-unrecorded \`bypass_actors\` under a ${who} token produced ${d.found.length} finding(s) and ${d.said.length} line(s); it must be one exempt skip line and no finding`)
      return 1
    }
  }
  const beside = driveRC(withObj({ ...RS_WIDE, enforcement: 'disabled' }), declaring({ ...RS_HIDDEN, enforcement: 'active' }, { 1: ['bypass_actors'] }), [])
  if (beside.found.length !== 1 || !beside.found[0].message.includes('`enforcement`')) {
    console.log(`\nFIXTURE VACUOUS: a field that moved beside a declared-unrecorded one produced ${beside.found.length} finding(s), 1 required`)
    return 1
  }
  for (const [why, fx] of [
    ['a field the record also carries', declaring(RS, { 1: ['bypass_actors'] })],
    ['a field every token can read', declaring(RS, { 1: ['enforcement'] })],
    ['a ruleset the record lacks', declaring(RS, { 9: ['bypass_actors'] })],
    ['a value that is not a list', declaring(RS, { 1: 'bypass_actors' })],
  ]) {
    const d = driveRC(withObj(RS), fx, [])
    if (d.found.length !== 1 || !d.found[0].message.includes('`ruleset_unrecorded`')) {
      console.log(`\nFIXTURE VACUOUS: \`ruleset_unrecorded\` naming ${why} produced ${d.found.length} finding(s), 1 required`)
      return 1
    }
  }
  const RS2 = { ...RS, rules: [...RS.rules, { type: 'deletion', name: 'a' }] }
  const rs2Fixture = JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RS2 } })
  const nested = driveRC(withObj({ ...RS2, rules: [RS2.rules[0], { type: 'deletion', name: 'b' }] }), rs2Fixture, [])
  if (nested.found.length !== 1 || !nested.found[0].message.includes(".name`")) {
    console.log(`\nFIXTURE VACUOUS: a nested \`name\` field that moved produced ${nested.found.length} finding(s), 1 required; RULESET_VOLATILE applies at the top level only`)
    return 1
  }
  const reordered = driveRC(withObj({ ...RS2, rules: [...RS2.rules].reverse() }), rs2Fixture, [])
  if (reordered.found.length) {
    console.log(`\nFIXTURE OVER-FIRES: a ruleset whose rules only changed order produced ${reordered.found.length} finding(s)`)
    return 1
  }
  const noObjects = driveRC(withObj(RS), rcFixture(RC_THREE.contexts), [])
  if (noObjects.found.length !== 1 || !noObjects.found[0].message.includes('ruleset_objects')) {
    console.log('\nFIXTURE VACUOUS: ruleset objects fetched against a fixture recording none did not fire; deleting the record would blind every field again')
    return 1
  }
  // Ruleset object set drift, both directions (#4612, D11-k1-2): a non-required-context
  // ruleset added live or a recorded ruleset dropped live must fire by id.
  pins += 3
  const RS_EXTRA = { id: 2, target: 'tag', enforcement: 'active', rules: [{ type: 'deletion' }], bypass_actors: [] }
  const rsExtraLive = { ...RC_THREE, objects: { 1: RS, 2: RS_EXTRA } }
  const rsUnrecorded = driveRC(rsExtraLive, rsFixture, [])
  if (rsUnrecorded.found.length !== 1 || !rsUnrecorded.found[0].message.includes('ruleset `2`') || !rsUnrecorded.found[0].message.includes('ruleset_objects')) {
    console.log(`\nFIXTURE VACUOUS: a live ruleset absent from ruleset_objects produced ${rsUnrecorded.found.length} finding(s), 1 required; a non-required-context ruleset could be added or weakened unseen`)
    return 1
  }
  const rsExtraFixture = JSON.stringify({ contexts: RC_THREE.contexts, rulesets: [1], ruleset_objects: { 1: RS, 2: RS_EXTRA } })
  const rsDeleted = driveRC(withObj(RS), rsExtraFixture, [])
  if (rsDeleted.found.length !== 1 || !rsDeleted.found[0].message.includes('ruleset `2`') || !rsDeleted.found[0].message.includes('no longer returns it')) {
    console.log(`\nFIXTURE VACUOUS: a ruleset recorded in ruleset_objects but absent live produced ${rsDeleted.found.length} finding(s), 1 required; deleting a ruleset would read as unchanged`)
    return 1
  }
  const rsBothEqual = driveRC(rsExtraLive, rsExtraFixture, [])
  if (rsBothEqual.found.length) {
    console.log(`\nFIXTURE OVER-FIRES: matching multi-ruleset objects produced ${rsBothEqual.found.length} finding(s)`)
    return 1
  }
  // Silent on equality (over-fire control) and SKIPPING on a dead fetch, line
  // included -- the recorded failure mode, pinned so it cannot become a red.
  pins += 3
  const equal = driveRC(RC_THREE, rcFixture(RC_THREE.contexts), [])
  if (equal.found.length) {
    console.log(`\nFIXTURE OVER-FIRES: the required-contexts check reported ${equal.found.length} finding(s) with the live set equal to the recorded shape, e.g. ${JSON.stringify(equal.found[0].message.slice(0, 120))}`)
    return 1
  }
  const dead = driveRC(null, rcFixture(RC_THREE.contexts), [rcRot])
  if (dead.found.length) {
    console.log(`\nFIXTURE OVER-FIRES: an unreachable API produced ${dead.found.length} required-contexts finding(s); policy-docs is itself a required context, and a transient outage must not block every merge`)
    return 1
  }
  if (!dead.said.some((l) => l.includes('skip') && l.includes('required-contexts') && l.includes('UNCHECKED'))) {
    console.log('\nFIXTURE VACUOUS: a dead fetch skipped without saying so in its own words; a skip that is not said reads exactly like a pass')
    return 1
  }

  // Provenance. Same shape as every other property here -- on a healthy tree the
  // recorded SHA IS reachable, so the comparison is false and has no witness. Driven
  // both ways: a commit main does not carry must be refused, and
  // origin/main itself must be silent.
  //
  // THE WITNESS IS UNREACHABLE BY CONSTRUCTION, NOT BY CIRCUMSTANCE, and the
  // first version got that wrong in the one run where it mattered. It used
  // `HEAD`, which is unreachable from main only while a branch is unmerged, and
  // skipped the assertion when the two were equal -- "a null control twice
  // over", said the comment, which is true and beside the point. `governance.yml`
  // ALSO runs on `push: branches: [main]`, where the pushed commit IS
  // origin/main: the guard went false, the witness never ran, and an emptied
  // `checkProvenance` passed. The mutation lane beside it then reports the check
  // as deletable and exits 1, so `policy-docs` would have gone red on main at
  // this pull request's own merge. The countermeasure caught the defect its own
  // commit introduced, which is the whole argument for the lane.
  //
  // `commit-tree` with no `-p` builds a real, parentless commit carrying main's
  // tree. It is a genuine object, so `--is-ancestor` gives a real answer rather
  // than the exit-128 it gives for a bad SHA. That exit is the path this check now
  // treats as "no answer". And having no parents it can never be an ancestor
  // of anything. Identity is passed in the environment because CI checkouts
  // configure none, and `commit-tree` refuses without one.
  const driveProv = (sha) => {
    const prev = provenanceShaSource
    provenanceShaSource = () => sha
    try { return checkProvenance() } finally { provenanceShaSource = prev }
  }
  const mainSha = git(['rev-parse', 'origin/main'], { allowFail: true }).trim()
  const IDENT = {
    ...process.env,
    GIT_AUTHOR_NAME: 'policy_lint', GIT_AUTHOR_EMAIL: 'policy_lint@invalid',
    GIT_COMMITTER_NAME: 'policy_lint', GIT_COMMITTER_EMAIL: 'policy_lint@invalid',
  }
  const unreachable = mainSha
    ? git(['commit-tree', `${mainSha}^{tree}`, '-m', 'policy_lint provenance witness'], { allowFail: true, env: IDENT }).trim()
    : ''
  // A SHALLOW CLONE CANNOT DRIVE EITHER ARM. `checkProvenance` now treats a
  // "not an ancestor" from a shallow clone as the boundary rather than the
  // graph, so the parentless witness below would be skipped, not refused. And
  // the drive would read VACUOUS for a check that is behaving as designed. The
  // env-matrix's first CI run found the false refusal; its acceptance found the
  // fix that was too blunt. Asked once here, before any pin is promised.
  const shallowClone = git(['rev-parse', '--is-shallow-repository'], { allowFail: true }).trim() === 'true'
  if (!mainSha || !unreachable || shallowClone) {
    // Said out loud, and NOT counted. A skipped drive that still added its pins
    // would report a total the run did not earn. KEYED
    // ON THE CHECK'S OWN NAME, and that spelling is load-bearing:
    // `policy_lint_mutants.mjs` matches `skip <name>-pin` in this run's output
    // to tell "this check survived its own deletion" from "this clone could not
    // exercise it at all". Any other spelling would need a mapping table there,
    // and two hand-kept lists that must agree are the defect generator
    // decisions/0003 rule 4 is about.
    console.log(`  skip     checkProvenance-pin    ${shallowClone ? 'this clone is shallow, so a "no" from --is-ancestor may be the boundary rather than the graph' : mainSha ? 'git could not build a witness commit' : 'origin/main is not in this clone'}, so neither direction can be driven`)
  } else {
    pins += 3
    if (driveProv(unreachable).length !== 1) {
      console.log(`\nFIXTURE VACUOUS: checkProvenance did not refuse ${unreachable.slice(0, 7)}, a parentless commit that cannot be an ancestor of anything. A ledger stamped from HEAD names a SHA the squash deletes, which is #361 in a second file.`)
      return 1
    }
    // A SHA NO OBJECT CARRIES, which is a different question from an object
    // that exists and is not an ancestor -- and the answer git gives for it is
    // exit 128, the same one it gives a shallow clone. The #616 review measured
    // the cost of taking those for the same thing: `recorded_at: deadbee`
    // refused before that arm and skipped after it.
    //
    // WHETHER THIS ARM CAN RUN AT ALL IS AN ENVIRONMENT FACT, and the previous
    // version of this comment asserted the environment instead of asking it: "This
    // clone is not shallow, so here the refusal is the right answer."
    // Nothing measured that. In a `--depth 1` clone `checkProvenance` DECLINES
    // by design (the arm directly above is what taught it to). So demanding
    // a refusal here asserts the opposite of what the same commit added. And
    // the run printed `skip provenance ... this clone is shallow` two lines
    // before failing with `and this clone is not shallow`. rc=1 for both lanes
    // on any shallow seat. The workflow `governance.yml` uses fetch-depth: 0, so the
    // exposure was local, which is exactly where a seat runs `prepr.sh`.
    //
    // NOT keyed `skip <name>-pin`, deliberately. That spelling tells
    // `policy_lint_mutants.mjs` the check could not be driven AT ALL. This arm
    // is only reached in a clone that is not shallow -- the guard above the
    // witness drive skips both arms otherwise, under exactly that key. So a
    // `shallowHere` true here would be a contradiction, kept as belt and
    // braces. Claiming less than the run earns is the same dishonesty as
    // claiming more.
    const shallowHere = git(['rev-parse', '--is-shallow-repository'], { allowFail: true }).trim() === 'true'
    if (shallowHere) {
      console.log(`  skip     provenance-deadbeef    this clone is shallow, so "no object carries this SHA" and "history this clone cannot walk" are the same exit 128; the witness arm above still drove the check`)
    } else {
    pins += 1
    if (driveProv('deadbeefdeadbeefdeadbeefdeadbeefdeadbeef').length !== 1) {
      console.log(`\nFIXTURE VACUOUS: checkProvenance did not refuse a SHA no object in this clone carries. git answers exit 128 for that AND for a shallow clone; reading both as "cannot look" loses the refusal a bogus stamp deserves, and this clone is measured non-shallow above.`)
      return 1
    }
    }
    if (driveProv(mainSha).length) {
      console.log(`\nFIXTURE OVER-FIRES: checkProvenance refused origin/main itself.`)
      return 1
    }
    if (driveProv(null).length) {
      console.log(`\nFIXTURE OVER-FIRES: checkProvenance reported on a tree with no ledger at all.`)
      return 1
    }
  }

  // named-docs, driven both ways. Its property -- "a document the corpus names
  // that no cap measures" -- is FALSE on a healthy tree by construction, so it
  // has no witness there and would be deletable in silence exactly as the caps
  // were. An empty budget makes every named doc uncapped; a budget capping the
  // whole corpus makes none.
  pins += 2
  const driveND = (budget) => {
    const prev = namedDocsBudgetSource
    namedDocsBudgetSource = () => budget
    try { return namedDocsOverTree() } finally { namedDocsBudgetSource = prev }
  }
  if (namedDocsBudgetSource() !== undefined) {
    console.log(`\nFIXTURE VACUOUS: namedDocsBudgetSource's production default is not undefined, so the wired check reads a budget nobody recorded.`)
    return 1
  }
  const ndBare = driveND({ files: {} })
  if (!ndBare.length) {
    console.log(`\nFIXTURE VACUOUS: checkNamedDocs reported nothing against an empty budget, where every document the corpus names is uncapped by definition. Prose moved into a named-but-uncapped file leaves the corpus and buys headroom in every cap at once.`)
    return 1
  }
  // citation-presence. Its property ("an exclusion earned by a citation has
  // lost that citation") is FALSE on a healthy tree by construction. That is the same
  // shape as named-docs above and the same shape as the three checks #1058's
  // mutation lane was written for. So it has no witness on the tree and would be
  // deletable in silence. The arms are the four of #1058's own citation table,
  // re-pointed at this check, plus a scope arm and a retirement arm.
  const cpKeys = [...EXCLUDED_BECAUSE_CITED.keys()]
  const cpWired = CORPUS_CHECK_NAMES.includes('citationPresenceOverTree')
  // THE LAST WITHDRAWAL RETIRES THE CLASS, and this arm is what makes the error
  // message's own remedy land green on BOTH lanes. `EXCLUDED_BECAUSE_CITED`
  // empty means no exclusion is earned by a citation any more, so a still-wired
  // check runs over no entries and measures nothing. Then `policy_lint_mutants.mjs`
  // empties its return, finds every arm below passing over an empty key list,
  // and reports `citationPresenceOverTree` DELETABLE IN SILENCE. That is rc=1 on
  // `governance.yml`'s mutation step, for a seat that did exactly what the
  // message told it to do. So the half-done state is refused HERE, naming the
  // rest of the withdrawal, and the arms are skipped once the check is unwired.
  if (!cpKeys.length) {
    if (cpWired) {
      console.log(`\nFIXTURE VACUOUS: EXCLUDED_BECAUSE_CITED is empty while citationPresenceOverTree is still wired into CORPUS_CHECK_NAMES, so the check runs over no entries and measures nothing -- policy_lint_mutants.mjs calls that DELETABLE IN SILENCE and turns governance.yml red. Withdrawing the LAST entry retires the class: also remove citationPresenceOverTree from CORPUS_CHECK_NAMES and from the CORPUS_CHECKS push, and the 'citation-presence' rows from CHECKS and from NEVER_SUPPRESSED.`)
      return 1
    }
    // Retired, and said out loud rather than passed over: an unmeasured check is
    // not a passing one, and this line is the only trace that the class was ever
    // here. NOT counted in `pins` -- a skipped drive that still added its pins
    // would report the same total as a driven one.
    console.log(`\n  skip citationPresence-pin -- EXCLUDED_BECAUSE_CITED is empty and citationPresenceOverTree is unwired, so the class is retired and there is nothing to drive.`)
  } else {
  pins += 6
  const driveCP = (pairs) => {
    const prev = citationPresenceSource
    citationPresenceSource = () => pairs
    try { return citationPresenceOverTree() } finally { citationPresenceSource = prev }
  }
  if (citationPresenceSource() !== undefined) {
    console.log(`\nFIXTURE VACUOUS: citationPresenceSource's production default is not undefined, so the wired check reads a corpus nobody assembled.`)
    return 1
  }
  // THE PRODUCTION SCOPE, which no other arm reaches. Every arm below injects
  // its pairs through `citationPresenceSource`, so `corpusCitationTexts()` --
  // the one line that makes this "no POLICY FILE cites it" rather than "no file
  // cites it" -- is exercised by nothing but this comparison. Repointed at a
  // single non-policy file that happens to cite the same document (the plan of
  // record cites 0010), every arm below still passed and both lanes stayed
  // green: a tree where the citation had left the corpus entirely and survived
  // only in an unmeasured document would have been accepted.
  const cpScope = corpusCitationTexts().map(([f]) => f)
  const cpCorpus = policyFiles()
  if (cpScope.length !== cpCorpus.length || cpScope.some((f, i) => f !== cpCorpus[i])) {
    console.log(`\nFIXTURE VACUOUS: corpusCitationTexts() reads ${cpScope.length} file(s) where policyFiles() names ${cpCorpus.length}; first divergence ${JSON.stringify(cpScope.find((f, i) => f !== cpCorpus[i]) ?? '(length only)')}. The check's claim is that no POLICY file cites the document, so it must read the policy corpus and nothing else -- a wider source accepts a citation that has left the corpus, a narrower one reports a citation that has not.`)
    return 1
  }
  const cpLive = corpusCitationTexts()
  // ARM 0, the null control: the live corpus reports nothing. An arm that
  // reported here would make every other arm meaningless. Its message names BOTH
  // readings, because on a genuinely rotted tree this arm and a true production
  // finding are the same event: the check is only wrong here if the document it
  // names IS still cited by a policy file.
  const cpNull = driveCP(cpLive)
  if (cpNull.length) {
    console.log(`\nFIXTURE OVER-FIRES, or the corpus is genuinely rotted -- the two are distinguishable and this arm cannot tell them apart: checkCitationPresence reported ${JSON.stringify(cpNull.map((f) => f.where))} on the live corpus. Grep the corpus for that path first. If no policy file cites it, the CHECK IS RIGHT and the corpus is wrong: restore the citation or withdraw the pin as the reported error says, and this arm goes quiet. Only if a policy file does still cite it is this a defect in checkCitationPresence.`)
    return 1
  }
  // ARM B of #1058: the citation removed, the document left, the sentence that
  // carried it still in place. This is the arm that measured `TOTAL: 0`.
  const elide = (t) => cpKeys.reduce((acc, k) => acc.split(k).join(`${k}.NOT-CITED`), t)
  const cpElided = driveCP(cpLive.map(([f, t]) => [f, elide(t)]))
  if (cpElided.length !== cpKeys.length) {
    console.log(`\nFIXTURE VACUOUS: checkCitationPresence reported ${cpElided.length} of ${cpKeys.length} earned exclusions with every citation of them elided from the corpus. That is arm B of #1058's citation table -- the citation removed and the document left -- and it measured TOTAL 0 before this check existed.`)
    return 1
  }
  // The MOVE, which is the over-fire this check would otherwise have. A
  // citation relocated from the recorded citer to any other policy file is a
  // legitimate edit; only a check keyed on the recorded file reports it.
  const movedTo = cpLive.findIndex(([f]) => ![...EXCLUDED_BECAUSE_CITED.values()].includes(f))
  if (movedTo < 0) {
    console.log(`\nFIXTURE VACUOUS: the corpus has no policy file that is not a recorded citer, so the move arm cannot be built.`)
    return 1
  }
  const carried = cpKeys.map((k) => `see \`${k}\``).join(' and ')
  const cpMoved = driveCP(cpLive.map(([f, t], i) => [f, i === movedTo ? `${elide(t)}\n${carried}\n` : elide(t)]))
  if (cpMoved.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCitationPresence reported ${JSON.stringify(cpMoved.map((f) => f.where))} when the citation had moved to ${cpLive[movedTo][0]}, another policy file. The recorded citer is carried for the message; keying the check on it turns a legitimate move into rot.`)
    return 1
  }
  // The declaration is bounded by the list it earns. An entry naming a file
  // that is not excluded pins a citation that bought nothing. And an entry the
  // tree does not have pins a citation to a path that cannot be cited -- both
  // are dead weight the `deadExcluded` pin below would not see, because they
  // are in a different list.
  const cpStray = cpKeys.filter((k) => !CORPUS_EXCLUDED.has(k) || !trackedFiles().set.has(k))
  if (cpStray.length) {
    console.log(`\nFIXTURE VACUOUS: EXCLUDED_BECAUSE_CITED lists ${JSON.stringify(cpStray)}, which CORPUS_EXCLUDED does not carry or the tree does not have. The entry exists to pin the citation that EARNED an exclusion; without one there is nothing earned to lose.`)
    return 1
  }
  }

  // The prefix list is a hole in the check it sits beside unless markdown is
  // exempt from it. Driven rather than argued, because the round-two review of
  // #615 measured the argued version letting 1342 tokens out through
  // `tests/POLICY-NOTES.md`. Both directions: a document under an excluded
  // prefix must still be a document. And a data file under one must still be
  // data -- an exemption that reported the .txt files back would be the
  // over-fire that made the prefixes necessary.
  pins += 2
  const UNDER_PREFIX = CORPUS_EXCLUDED_PREFIX[0]
  // Both spellings. The lowercase literal alone pinned the EXTENSION and not the
  // case-insensitivity the property rests on: dropping the `/i` flag left all
  // pins green and reopened the `.MD` route at 138 tokens per cap.
  if (corpusExcluded(`${UNDER_PREFIX}a-policy-note.md`) ||
      corpusExcluded(`${UNDER_PREFIX}A-POLICY-NOTE.MD`) ||
      corpusExcluded(`${UNDER_PREFIX}a-policy-note.rst`)) {
    console.log(`\nFIXTURE VACUOUS: a .md under the excluded prefix '${UNDER_PREFIX}' is treated as outside the corpus, so prose moved there leaves every cap at once. A directory says where data lives; it does not make a document into data.`)
    return 1
  }
  if (!corpusExcluded(`${UNDER_PREFIX}some-fixture.txt`)) {
    console.log(`\nFIXTURE OVER-FIRES: a .txt under the excluded prefix '${UNDER_PREFIX}' is reported, which is the data this repository keeps there and the reason the prefix list exists.`)
    return 1
  }

  // The SCAN, driven directly. Three properties, none of which the budget seam
  // can reach, and all three shipped unwitnessed at some point in this branch.
  pins += 3
  const scanned = namedDocMatches('see `./docs/a.md` and `docs/x/../b.rst` and `docs/c.mdx`')
  if (!scanned.includes('docs/a.md') || !scanned.includes('docs/b.rst')) {
    console.log(`\nFIXTURE VACUOUS: namedDocMatches did not normalise its matches (got ${JSON.stringify(scanned)}). trackedFiles() holds normalised git ls-files output, so a raw './docs/a.md' fails the tracked lookup and the destination goes unreported everywhere.`)
    return 1
  }
  // AN EXTENSION NOBODY HAS THOUGHT OF. This is the assertion the inversion
  // exists for: three rounds closed a named extension each and shipped a body
  // claiming the rest were covered. `.zqx` is not in any list, is not a real
  // format, and must still be seen -- because the scan no longer asks whether an
  // extension is a document, it asks whether it is code or data.
  if (!namedDocMatches('see `docs/invented.zqx`').includes('docs/invented.zqx')) {
    console.log(`\nFIXTURE VACUOUS: namedDocMatches did not see an extension absent from every list. The scan is an allowlist again, and an allowlist of document extensions cannot be complete -- .MD, .txt, .rst, .mdx and .mdc each escaped one at a time.`)
    return 1
  }
  // And the other direction: code and data must NOT be reported, or the check
  // fires on every `.py` a brief legitimately cites.
  const codeSeen = namedDocMatches('see `tests/entities.py` and `tests/closures.json` and `tests/run.sh`')
  if (codeSeen.length) {
    console.log(`\nFIXTURE OVER-FIRES: namedDocMatches returned ${JSON.stringify(codeSeen)} for code and data paths, which every brief cites by name.`)
    return 1
  }
  // The generated-output exclusion is not the location one, and folding them
  // together would re-excuse a document by location -- which was round three's
  // blocker. A `.mdc` under the generated prefix is excluded; a `.md` under a
  // DATA prefix is not.
  if (!corpusExcluded('.cursor/rules/gate-scoping.mdc') || corpusExcluded('tests/a-policy-note.md')) {
    console.log(`\nFIXTURE VACUOUS: the generated-output and data-directory exclusions have been folded together. Generated output is excluded whatever its extension; a document is never excused by location.`)
    return 1
  }
  // A shared /g regex carries `lastIndex` between calls when it is used with
  // `exec` or `test`. `matchAll` clones it, so it does not -- asserted rather
  // than trusted, because if it did every file after the first would be scanned
  // from an offset and the check would silently go quiet.
  if (JSON.stringify(namedDocMatches('`docs/c.mdx`')) !== JSON.stringify(namedDocMatches('`docs/c.mdx`'))) {
    console.log(`\nFIXTURE VACUOUS: DOCUMENT_RE is stateful across calls, so every file after the first is scanned from a stale lastIndex.`)
    return 1
  }
  // The bare pass, driven both ways. Its property is not the extension one:
  // every word matches, so what it must do is drop the three names the tree has
  // and keep everything else for the caller's tracked lookup to judge.
  pins += 2
  const threeNames = bareNameCandidates('the VERSION and the LICENSE and the NOTICE')
  if (['VERSION', 'LICENSE', 'NOTICE'].some((n) => threeNames.includes(n))) {
    console.log(`\nFIXTURE VACUOUS: bareNameCandidates returned an extensionless name the tree classifies as data. VERSION, LICENSE and NOTICE are the three extensionless tracked files and none is a document.`)
    return 1
  }
  if (!bareNameCandidates('see HANDOVER for the rest').includes('HANDOVER')) {
    console.log(`\nFIXTURE VACUOUS: bareNameCandidates dropped an ordinary bare name, so a destination with no extension is unreported -- the route round four and round five both stated as a limit and I twice costed wrong.`)
    return 1
  }
  // Each of the three names must be a tracked extensionless file, or this is an
  // allowlist that has gone stale.
  const bareInTree = new Set(trackedFiles().list.filter((f) => !f.split('/').pop().includes('.')).map((f) => f.split('/').pop()))
  const strayNames = [...NOT_A_DOCUMENT_NAME].filter((n) => !bareInTree.has(n))
  if (strayNames.length) {
    console.log(`\nFIXTURE VACUOUS: NOT_A_DOCUMENT_NAME lists ${JSON.stringify(strayNames)}, which no tracked file has. Bounded by the tree, or it is an allowlist wearing a different name.`)
    return 1
  }

  // NOT_A_DOCUMENT is only bounded if it is checked against the tree it claims
  // to describe. Every extension present in the tracked tree must be either code
  // or data (in the set) or a document. And a document that is neither capped
  // nor excluded is a finding, which the null control above already proves is
  // empty. So the assertion here is the one that can go stale. That is an extension in
  // NOT_A_DOCUMENT that no tracked file has is dead weight to be deleted, and an
  // extension in the tree that is a document is what the corpus must account for.
  const treeExts = new Set(trackedFiles().list
    .map((f) => (f.includes('.') ? f.split('.').pop().toLowerCase() : ''))
    .filter(Boolean))
  // AND THE TWO EXCLUSION LISTS, which had no such assertion at all. An entry
  // naming a file the tree no longer has is not merely untidy. It is a standing
  // hole, because a FUTURE file written at that exact path is excluded from the
  // corpus with no diff to this file for a reviewer to see. This branch is what
  // made the case live. It deletes `tools/audit/round2/HARNESSES.md` and the
  // three round trees. So without the assertion four entries would have stayed
  // here naming nothing, and `round2/HARNESSES.md` would have become a
  // ready-made destination for prose leaving every cap at once.
  pins += 1
  const { set: liveTree, list: liveList } = trackedFiles()
  // canon spells a moved file by its old path, so an exclusion written at the
  // new path is live when that old spelling is tracked or the file is there.
  const exclusionLive = (f) => liveTree.has(f) || liveTree.has(canon(f)) || fs.existsSync(at(f))
  const deadExcluded = [
    ...[...CORPUS_EXCLUDED].filter((f) => !exclusionLive(f)),
    ...CORPUS_EXCLUDED_PREFIX.filter((p) => !liveList.some((f) => f.startsWith(p) || f.startsWith(canon(p)))),
  ]
  if (deadExcluded.length) {
    console.log(`\nFIXTURE VACUOUS: ${JSON.stringify(deadExcluded)} in CORPUS_EXCLUDED or CORPUS_EXCLUDED_PREFIX match no tracked file. An exclusion that names nothing is a destination waiting to be used: a file written there later leaves every cap with no diff to this file.`)
    return 1
  }

  const missingExtensions = (exts) => [...exts].filter((e) => !treeExts.has(e))
  const deadWeight = missingExtensions(NOT_A_DOCUMENT)
  if (deadWeight.length) {
    console.log(`\nFIXTURE VACUOUS: NOT_A_DOCUMENT lists ${deadWeight.length} extensions no tracked file has (${deadWeight.slice(0, 6).join(', ')}...). A blocklist that is not bounded by the tree is an allowlist wearing a different name.`)
    return 1
  }
  // The live list is bounded, so the refusal above is silent here and would
  // stay silent if its predicate stopped seeing a dead entry. The fixture
  // names an extension no tracked file has.
  pins += 1
  const deadFixtureRel = '.claude/workflows/fixtures/not_a_document_dead.json'
  let deadFixture = null
  try { deadFixture = JSON.parse(read(deadFixtureRel) ?? 'null') } catch { deadFixture = null }
  const planted = Array.isArray(deadFixture) ? deadFixture.filter((e) => typeof e === 'string' && e) : []
  const wouldRefuse = missingExtensions(new Set([...NOT_A_DOCUMENT, ...planted]))
  if (!planted.length || !planted.every((e) => wouldRefuse.includes(e))) {
    console.log(`\nFIXTURE VACUOUS: ${deadFixtureRel} does not make the blocklist bound refuse an extension no tracked file has (got ${JSON.stringify(planted)}). Deleting that bound would then change nothing this acceptance measures.`)
    return 1
  }
  // ... and the same list bounded from BELOW. Without this, `NOT_A_DOCUMENT`
  // gaining `txt` or `mdc` -- extensions the tree HAS, so `deadWeight` stays
  // silent -- reopens the route at rc=0 with every other pin green. Measured as
  // an accepted mutant by the round-six review, which is why it is a pin and
  // not a sentence.
  pins += 1
  const floorBreach = NEVER_NOT_A_DOCUMENT.filter((e) => NOT_A_DOCUMENT.has(e))
  if (floorBreach.length) {
    console.log(`\nFIXTURE VACUOUS: NOT_A_DOCUMENT contains ${JSON.stringify(floorBreach)}, which this corpus has already established are document formats. Blocklisting one carries every file with that extension out of every cap at once, and the dead-weight assertion above cannot see it because the tree HAS those extensions.`)
    return 1
  }

  // THE RESOLUTION AND THE BARE PASS, driven against a SYNTHETIC listing. Both
  // routes are invisible on a healthy tree -- no extensionless file the corpus
  // cites is an uncapped document. And every basename the corpus cites resolves to a file
  // that is capped or excluded. So neither had a witness, and the round-six
  // review measured the consequence. The bare pass could be unwired at its call
  // site, and a basename citation carried prose out of all five caps at rc=0,
  // both with the acceptance unchanged.
  pins += 3
  const synth = { set: new Set(['docs/NOTES', 'docs/only-here.md', 'a/dup.md', 'b/dup.md']) }
  synth.byBase = new Map()
  for (const f of synth.set) {
    const b = f.split('/').pop()
    if (!synth.byBase.has(b)) synth.byBase.set(b, [])
    synth.byBase.get(b).push(f)
  }
  const cited = citedTrackedPaths('see `only-here.md` and `docs/NOTES` and `dup.md`', synth)
  if (!cited.includes('docs/only-here.md')) {
    console.log(`\nFIXTURE VACUOUS: a document cited by its UNIQUE basename did not resolve to its tracked path (got ${JSON.stringify(cited)}). CLAUDE.md cites all thirty documents it indexes that way, and brief-citations.md calls it a resolvable citation, so this is the spelling the escape uses.`)
    return 1
  }
  if (!cited.includes('docs/NOTES')) {
    console.log(`\nFIXTURE VACUOUS: an extensionless tracked document went unreported (got ${JSON.stringify(cited)}), so the bare pass is unwired at its call site. The tree's only extensionless files are LICENSE, NOTICE and VERSION -- all data -- so this route has no witness on a healthy tree and deleting it costs nothing that any other pin measures.`)
    return 1
  }
  if (!cited.includes('a/dup.md') || !cited.includes('b/dup.md')) {
    console.log(`\nFIXTURE VACUOUS: an AMBIGUOUS basename resolved to fewer than all its candidates (got ${JSON.stringify(cited)}). Resolving it to NOTHING was a one-file escape: the colliding second file is the policy file itself, so a destination named after one left every cap in silence. The caller drops a candidate that is capped and measured, so reporting all of them reports only the one that is neither.`)
    return 1
  }
  // A listing carrying a pair that collides only when FOLDED -- the shape
  // `judge.md` and `tools/audit/round2/JUDGE.md` had in the real tree until this
  // branch deleted the second. No `pins` here: this builds the fixture, and the
  // assertions that use it count themselves. The one that used to sit here
  // pinned exact-case precedence, which resolving to all candidates made dead
  // code; it went with the code, and the count went with it.
  const foldPair = { set: new Set(['a/case.md', 'b/CASE.md', 'docs/only-here.md', 'docs/NOTES']) }
  foldPair.byBase = new Map()
  for (const f of foldPair.set) {
    const b = f.split('/').pop()
    if (!foldPair.byBase.has(b)) foldPair.byBase.set(b, [])
    foldPair.byBase.get(b).push(f)
  }
  // BOTH ambiguity branches, because they are separate code paths and only the
  // exact one had a witness: a mutant restoring "resolve a folded collision to
  // nothing" left all 55 pins green. `CaSe.md` matches no tracked file exactly,
  // so it reaches the fold, where it matches two -- and must report both.
  pins += 1
  const foldAmbig = citedTrackedPaths('see `CaSe.md`', foldPair)
  if (!foldAmbig.includes('a/case.md') || !foldAmbig.includes('b/CASE.md')) {
    console.log(`\nFIXTURE VACUOUS: a basename ambiguous only AFTER folding resolved to fewer than all its candidates (got ${JSON.stringify(foldAmbig)}). That is the same one-file escape as the exact case, one spelling further out.`)
    return 1
  }

  // no-gh in the allow-listed mapping file: the lossy arm fires, the general does not.
  pins += 1
  const mapped = checkNoGh('.claude/workflows/web-fragments.md', 'gh pr checks <n>\ngh issue list')
  if (mapped.length !== 1 || !mapped[0].message.includes('prints only the LATEST run')) {
    console.log(`\nFIXTURE VACUOUS: checkNoGh on the mapping file gave ${mapped.length} finding(s), want the lossy refusal alone`)
    return 1
  }

  // applyKnownBad over a synthetic ledger.
  const kbFinding = (check) => ({ severity: 'error', check, where: 'probe.md:1', message: 'probe' })
  const akb = (entries, findings) => {
    const prev = knownBadSource
    knownBadSource = () => ({ entries })
    try { return (applyKnownBad(findings).live ?? []).map((f) => f.check).join(',') } finally { knownBadSource = prev }
  }
  const entry = (check, count) => ({ key: keyOf(kbFinding(check)), count })
  for (const [what, got, want] of [
    ['unrecorded', akb([], [kbFinding('counts')]), 'counts'],
    ['recorded', akb([entry('counts', 1)], [kbFinding('counts')]), ''],
    ['grown', akb([entry('counts', 1)], [kbFinding('counts'), kbFinding('counts')]), 'known-bad'],
    ['gone', akb([entry('counts', 1)], []), 'known-bad'],
    ['never-suppressed', akb([entry('budgets', 1)], [kbFinding('budgets')]), 'budgets,known-bad'],
    ['recorded growth', akb([entry('ledger-growth', 1)], [kbFinding('ledger-growth')]), 'ledger-growth,known-bad'],
  ]) {
    pins += 1
    if (got === want) continue
    console.log(`\nFIXTURE VACUOUS: applyKnownBad on the ${what} case returned [${got}], want [${want}]`)
    return 1
  }

  // ledger-growth, driven over synthetic base and head ledgers.
  const growth = (base, head) => {
    const prev = [ledgerBaseSource, knownBadSource]
    ledgerBaseSource = () => ({ entries: base })
    knownBadSource = () => ({ entries: head })
    try { return ledgerGrowthOverTree().length } finally { [ledgerBaseSource, knownBadSource] = prev }
  }
  const at1 = { key: 'no-gh|a.md|m', count: 1 }
  const moved = { key: 'no-gh|b.md|m', count: 1 }
  for (const [what, got, want] of [
    ['growth', growth([], [at1]), 1],
    ['larger count', growth([at1], [{ ...at1, count: 2 }]), 1],
    ['rename', growth([at1], [moved]), 0],
    ['rename with a larger count', growth([at1], [{ ...moved, count: 2 }]), 1],
    ['two new keys for one removed', growth([at1], [moved, { ...moved, key: 'no-gh|c.md|m' }]), 1],
    ['shrink', growth([{ ...at1, count: 2 }, moved], [at1]), 0],
    ['unchanged', growth([at1], [at1]), 0],
  ]) {
    pins += 1
    if (got === want) continue
    console.log(`\nFIXTURE VACUOUS: ledger-growth on the ${what} case gave ${got} finding(s), want ${want}`)
    return 1
  }

  // The real base reader, which the drives above replace: git's empty tree holds
  // no ledger, and where a merge base exists its ledger is the one that is read.
  const EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'
  const mergeBase = git(['merge-base', 'origin/main', 'HEAD'], { allowFail: true }).trim()
  for (const [what, got, want] of [
    ['no ledger file', ledgerAt(EMPTY_TREE), { entries: [] }],
    ['the merge base', ledgerBaseSource(), mergeBase ? ledgerAt(mergeBase) : null],
  ]) {
    pins += 1
    if (JSON.stringify(got) === JSON.stringify(want)) continue
    console.log(`\nFIXTURE VACUOUS: the ledger read at ${what} is not the one git holds there`)
    return 1
  }

  // `named-docs` must not be suppressible by the ledger, and nothing said so
  // until a mutant took it off the list with every pin still green. An ESCAPE
  // recorded as a known defect is not a closure -- the reason `budgets` and
  // `coverage` are there. Asserted on the set rather than driven through
  // `applyKnownBad`. That is because a synthetic finding's key is absent from the real
  // ledger and would survive whatever the list said: the drive would be the
  // vacuous one, and this is the honest cheap pin.
  pins += 1
  if (!NEVER_SUPPRESSED.has('named-docs')) {
    console.log(`\nFIXTURE VACUOUS: named-docs is suppressible by policy_known_bad.json. A document sitting outside every cap would become a recorded defect, which makes the corpus smaller by agreement rather than by measurement.`)
    return 1
  }


  const citedCase = citedTrackedPaths('see `ONLY-HERE.md`', synth)
  if (!citedCase.includes('docs/only-here.md')) {
    console.log(`\nFIXTURE VACUOUS: a basename resolved case-SENSITIVELY (got ${JSON.stringify(citedCase)}). namedDocMatches lowercases an extension before judging it, so \`POLICY-NOTES.MD\` survives the scan and must survive the resolution too; case-sensitive, it was dropped and the file went unreported at rc=0.`)
    return 1
  }

  // THE PRODUCTION CALL SITE, not the seam. Every assertion above drives
  // `citedTrackedPaths` directly, and NONE of them says `unmeasuredNamedDocs`
  // calls it: the round-seven review measured the call site reverted to its
  // pre-r7 inline `listing.set.has(rel)` form with all 49 pins green and the
  // basename escape reopened at rc=0. That is round six's own block re-created
  // one level up by the fix for it, which is this branch's most repeated shape.
  //
  // Differential, and against the LIVE corpus rather than a fixture. The
  // negative control is the exact-path-only scan -- the mutant itself, written
  // out -- and the assertion is that production reports strictly more than it. A
  // fixture could not pin this: the caller reads `policyFiles()`, so only the
  // real corpus reaches it.
  pins += 1
  const live = trackedFiles()
  const exactOnly = new Set()
  for (const src of policyFiles()) {
    const raw = read(src)
    if (raw == null) continue
    for (const m of [...namedDocMatches(raw), ...bareNameCandidates(raw)]) if (live.set.has(m)) exactOnly.add(m)
  }
  const viaBasename = driveND({ files: {} }).map((f) => f.where).filter((w) => !exactOnly.has(w))
  if (!viaBasename.length) {
    console.log(`\nFIXTURE VACUOUS: with every document uncapped, unmeasuredNamedDocs reported nothing that the exact-path scan alone would not have reported. Either the caller no longer resolves basenames -- the escape, reopened -- or this corpus has stopped citing documents that way, in which case the assertion is measuring nothing and must be replaced rather than deleted.`)
    return 1
  }

  const ndFull = driveND({ files: Object.fromEntries(policyFiles().map((f) => [f, 1e9])) })
  const stray = ndFull.filter((f) => !corpusExcluded(f.where))
  if (stray.length && stray.length >= ndBare.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkNamedDocs reported ${stray.length} finding(s) with the whole corpus capped, e.g. ${JSON.stringify(stray[0].where)}`)
    return 1
  }

  const covRot = drive([rotPath, okPath])
  const covOk = drive([okPath])
  pins += 2
  if (covRot.length !== 1 || covRot[0].where !== rotPath || covRot[0].check !== 'coverage') {
    console.log(`\nFIXTURE VACUOUS: checkCoverage did not report ${rotPath}; a rule file with a digit in its name would leave the corpus unread, in silence`)
    return 1
  }
  if (covOk.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCoverage reported ${covOk.length} finding(s) on a covered file, e.g. ${JSON.stringify(covOk[0].where)}`)
    return 1
  }
  // The owner's per-dimension acceptance criteria live one directory below the
  // dimension briefs, which `dimensions/[A-Za-z0-9_.-]+\.md` does not reach. Dropping
  // the `dimensions/criteria/` glob reports the file as uncovered, and
  // a file two levels down (`criteria/sub/`) stays uncovered under it.
  const criteriaFile = 'dev/governance/dimensions/criteria/D10-criteria.md'
  const criteriaDeep = 'dev/governance/dimensions/criteria/sub/D10-criteria.md'
  const covCriteria = drive([criteriaFile])
  const covCriteriaDeep = drive([criteriaDeep])
  pins += 2
  if (covCriteria.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCoverage reported ${criteriaFile}: ${JSON.stringify(covCriteria[0].message)}. The criteria directory is a policy directory with its own glob.`)
    return 1
  }
  if (covCriteriaDeep.length !== 1 || covCriteriaDeep[0].where !== criteriaDeep) {
    console.log(`\nFIXTURE VACUOUS: checkCoverage did not report ${criteriaDeep}; the criteria glob must cover one directory level, not a subtree`)
    return 1
  }
  // R9-RO-5. A file under dev/governance/ that no glob names is the coverage
  // arm. Dropping `^dev/governance/` from POLICY_DIRS makes covStray empty,
  // which is the vacuous pass the directory constant existed to close. A
  // source rule the glob does name stays silent.
  const strayGov = 'dev/governance/notes.md'
  const sourceRule = 'dev/governance/rules/gate-scoping.md'
  const covStray = drive([strayGov])
  const covSource = drive([sourceRule])
  pins += 2
  if (covStray.length !== 1 || covStray[0].where !== strayGov || covStray[0].check !== 'coverage') {
    console.log(`\nFIXTURE VACUOUS: checkCoverage did not report ${strayGov}. A policy file outside every POLICY_GLOBS pattern is the coverage arm; a directory constant that does not see dev/governance/ leaves it unread.`)
    return 1
  }
  if (covSource.length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCoverage reported the rules source ${sourceRule}: ${JSON.stringify(covSource[0].message)}`)
    return 1
  }
  // The config arm: a grader's JSON data is not prose, and a document put
  // beside it still is.
  const configData = 'dev/governance/config/machinery_budgets.json'
  const configDoc = 'dev/governance/config/notes.md'
  pins += 2
  if (drive([configData]).length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCoverage reported the grader data ${configData}`)
    return 1
  }
  const covConfigDoc = drive([configDoc])
  if (covConfigDoc.length !== 1 || covConfigDoc[0].where !== configDoc) {
    console.log(`\nFIXTURE VACUOUS: checkCoverage did not report ${configDoc}; the config exclusion must cover JSON data only`)
    return 1
  }
  const agySkill = '.agents/skills/synthetic-probe/SKILL.md'
  const agyDoc = '.agents/skills/synthetic-probe/notes.md'
  pins += 3
  if (drive([agySkill]).length) {
    console.log(`\nFIXTURE OVER-FIRES: checkCoverage reported the generated Antigravity skill ${agySkill}`)
    return 1
  }
  const covAgyDoc = drive([agyDoc])
  if (covAgyDoc.length !== 1 || covAgyDoc[0].where !== agyDoc) {
    console.log(`\nFIXTURE VACUOUS: checkCoverage did not report ${agyDoc}; .agents/skills/ exclusion must cover SKILL.md only`)
    return 1
  }
  if (!corpusExcluded(agySkill) || corpusExcluded('.agents/notes.md')) {
    console.log(`\nFIXTURE VACUOUS: corpusExcluded must exclude ${agySkill} via GENERATED_PREFIX and not .agents/notes.md`)
    return 1
  }

  for (const [cls, spec] of Object.entries(REQUIRED_ROT)) {
    const n = got[cls] || 0
    pins += 1 + (spec.must?.length ?? 0)
    if (n < spec.count) {
      console.log(`\nFIXTURE VACUOUS: check '${cls}' produced ${n} error(s) on the rot fixtures, ${spec.count} required`)
      rc = 1
    }
    for (const sub of spec.must ?? []) {
      if ((msgs[cls] ?? []).some((m) => m.includes(sub))) continue
      console.log(`\nFIXTURE VACUOUS: check '${cls}' produced no error saying ${JSON.stringify(sub)}; that sub-claim refuses nothing the fixtures can produce`)
      rc = 1
    }
    for (const sub of spec.mustNot ?? []) {
      pins += 1
      if (!(msgs[cls] ?? []).some((m) => m.includes(sub))) continue
      console.log(`\nFIXTURE OVER-FIRES: check '${cls}' produced an error saying ${JSON.stringify(sub)}, which it must never collect`)
      rc = 1
    }
  }
  // The rot fixtures cannot pin `rulePaths`, because a rule's `paths:` block
  // decides which fixtures exist rather than what they say. Pin it against the
  // real rules instead: the parsed list must have one entry per `- "..."` line
  // in the frontmatter. This is the check that would have caught the parser
  // dropping every list's LAST path -- and reading a single-path rule as
  // unscoped, so it was charged to every session's floor -- while still
  // printing a number for each role.
  for (const f of policyFiles().filter((x) => RULE_FILE.test(x))) {
    const raw = read(f)
    const fm = /^---\n([\s\S]*?)\n---/.exec(raw)
    if (!fm || !/^paths:/m.test(fm[1])) continue
    const want = (fm[1].match(/^[ \t]*-[ \t]*"/gm) || []).length
    const got = (rulePaths(f) || []).length
    if (got === want) continue
    console.log(`\nFIXTURE VACUOUS: rulePaths(${f}) parsed ${got} of ${want} declared path globs; a rule read as less scoped than it is lands in the always-loaded floor, and one read as more scoped is charged to no role at all`)
    rc = 1
  }
  // D11-s1-71: the two shapes the sweep found `rules_sync.mjs`'s own regex
  // disagreeing with this reader on. They are a trailing comment on a path line, and
  // a list item under an unrelated key ahead of `paths:`. Both are pinned directly on
  // the shared parser, offline, rather than requiring a live rule file to
  // happen to carry either shape.
  pins += 2
  const pfbFail = []
  const trailingComment = pathsFromFrontmatterBody('description: x\npaths:\n  - "a/**"  # a comment\n  - "b/**"\n')
  if (trailingComment.length !== 2 || trailingComment[0] !== 'a/**' || trailingComment[1] !== 'b/**') pfbFail.push(`trailing-comment shape: got ${JSON.stringify(trailingComment)}`)
  const listUnderOtherKey = pathsFromFrontmatterBody('description: x\naliases:\n  - "not-a-path"\npaths:\n  - "a/**"\n')
  if (listUnderOtherKey.length !== 1 || listUnderOtherKey[0] !== 'a/**') pfbFail.push(`list-under-other-key shape: got ${JSON.stringify(listUnderOtherKey)}`)
  if (pfbFail.length) {
    console.log(`\nFIXTURE VACUOUS: pathsFromFrontmatterBody ${JSON.stringify(pfbFail)}. rules_sync.mjs's own regex collected list items under an unrelated key and dropped a path with a trailing comment (D11-s1-71); both readers must now agree because rules_sync imports this function.`)
    rc = 1
  }
  for (const cls of REQUIRED_SILENT) {
    pins += 1
    const noisy = silent[cls] ?? []
    if (!noisy.length) continue
    console.log(`\nFIXTURE OVER-FIRES: check '${cls}' produced ${noisy.length} finding(s) on its HEALTHY fixture, e.g. ${JSON.stringify(noisy[0].message.slice(0, 120))}`)
    rc = 1
  }
  // THE FAMILY FOLD (#1825). One fixture file, two windows, each pinned by
  // shape rather than through REQUIRED_ROT, because each pin is an assertion
  // about one window, not a count over the class. (1) The acceptance window
  // reproduces both measured holes in miniature: the VERDICT half, mutation 2
  // / mutation-vacuous 1 / unpinned-site 1 with the family at 4. The other is the
  // FRICTION-ID half, environment 2 + seat-environment 2 with that family at
  // 4 -- the environment siblings live in the id histogram, not the verdict
  // histogram, so both arms need their own witness. Exactly one family
  // would-open line per kind must print, and no exact-id line. (2) The
  // controls window: mutation's own id line fires at 3 and the family fires
  // nothing. That is because every occasion it holds (9305 included, carrying two
  // members) is one that line already counts (#2410). And families whose
  // members all sit below the threshold stay silent on both kinds. (3) The
  // double window, #2561 section 6's shape: a family that reaches the
  // threshold only by re-counting a member's filed occasions prints no line. (4)
  // The residual window: one family line, at the 3 occasions no member
  // line counts, the shared pull request out and a section 5 synonym in.
  {
    const famWins = read('.claude/workflows/fixtures/policy-loop/friction-families.json')
    if (famWins == null) {
      console.log('\nFIXTURE VACUOUS: fixtures/policy-loop/friction-families.json is missing or unreadable; the family fold is deletable in silence')
      return 1
    }
    const famDrive = (win) => {
      const fetched = new Map()
      for (const [k, v] of Object.entries(JSON.parse(famWins)[win])) {
        if (!k.startsWith('_')) fetched.set(k, v)
      }
      const prs = (JSON.parse(famWins)[win]._window ?? []).map((pr) => ({ pr }))
      return statsFindings({ prs, fetched, fetchError: null, classes: loop.classes })
        .filter((f) => f.message.startsWith('would open'))
        .map((f) => f.message)
    }
    const famOpen = famDrive('acceptance')
    const famCtl = famDrive('controls')
    pins += 1
    if (
      famOpen.filter((m) => m.includes('recurring friction: mutation (family)')).length !== 1 ||
      !famOpen.some((m) => m.includes('recurring friction: mutation (family)" -- verdict family at 4 in this window')) ||
      famOpen.some((m) => /recurring friction: mutation"/.test(m)) ||
      famOpen.some((m) => /recurring friction: mutation-vacuous"/.test(m)) ||
      famOpen.some((m) => /recurring friction: unpinned-site"/.test(m))
    ) {
      console.log("\nFIXTURE VACUOUS: the family fold did not fire exactly one `mutation (family)` would-open at 4 distinct pull requests over a window whose exact ids all sit below threshold (2/1/1 -- #1825's measured verdict-class hole), or it leaked an exact-id line beside it")
      rc = 1
    }
    pins += 1
    if (
      famOpen.filter((m) => m.includes('recurring friction: environment (family)')).length !== 1 ||
      !famOpen.some((m) => m.includes('recurring friction: environment (family)" -- friction family at 4 in this window')) ||
      famOpen.some((m) => /recurring friction: environment"/.test(m)) ||
      famOpen.some((m) => /recurring friction: seat-environment"/.test(m))
    ) {
      console.log('\nFIXTURE VACUOUS: the id half of the fold did not fire exactly one `environment (family)` would-open at 4 distinct pull requests over friction ids at 2/2 (the measured id-fragmentation hole), or it leaked an exact-id line beside it')
      rc = 1
    }
    pins += 1
    if (
      famCtl.some((m) => m.includes('recurring friction: mutation (family)')) ||
      famCtl.filter((m) => /recurring friction: mutation"/.test(m)).length !== 1 ||
      famCtl.some((m) => m.includes('recurring friction: environment (family)'))
    ) {
      console.log('\nFIXTURE VACUOUS: with mutation over threshold on every occasion the family holds, the family line fired anyway -- the same three pull requests filed twice (#2410) -- or the id line did not fire exactly once, or a family whose members all sit below threshold (environment + seat-environment at 2, on either kind) fired')
      rc = 1
    }
    pins += 1
    const famDouble = famDrive('double')
    if (
      famDouble.some((m) => m.includes('recurring friction: mutation (family)')) ||
      famDouble.filter((m) => /recurring friction: mutation-vacuous"/.test(m)).length !== 1
    ) {
      console.log("\nFIXTURE VACUOUS: the double window's family reaches 5 only by re-counting mutation-vacuous's 3 filed occasions, and it printed a family line (#2410, #2561 section 6), or the member's own line did not print exactly once")
      rc = 1
    }
    pins += 1
    const famResidual = famDrive('residual')
    if (
      famResidual.filter((m) => m.includes('recurring friction: mutation (family)')).length !== 1 ||
      !famResidual.some((m) => m.includes('recurring friction: mutation (family)" -- verdict family at 3 in this window')) ||
      famResidual.filter((m) => /recurring friction: mutation-vacuous"/.test(m)).length !== 1
    ) {
      console.log("\nFIXTURE VACUOUS: the residual window did not print exactly one `mutation (family)` line at 3 -- the occasions no member line counts (a fold re-counting 9333 reads 4, a union 6, a member list without test-vacuous 2) -- beside exactly one mutation-vacuous line")
      rc = 1
    }
    pins += 1
    // The exact-id record is untouched where no family is present: both
    // existing fixture windows carry no family member on either map, so the
    // family code must contribute nothing there and the output those windows
    // pin stays byte-identical. This pin refuses the day a fixture window
    // grows a family member -- which would silently un-anchor every exact-id
    // pin above -- rather than the day the fold itself misfires.
    {
      const vHist = statsHistogram(loop.prs, loop.fetched, loop.classes)
      const kHist = statsHistogram(loop.keysPrs, loop.keysFetched, loop.classes)
      if (
        statsFamilies(vHist.verdicts).length || statsFamilies(kHist.verdicts).length ||
        statsFamilies(vHist.friction).length || statsFamilies(kHist.friction).length
      ) {
        console.log('\nFIXTURE VACUOUS: a stats fixture window carries a family member; its exact-id pins are no longer the no-family null control they were recorded as')
        rc = 1
      }
    }
    pins += 5
    // A verdict below the first line, the group and lane rows, and the live-path
    // keys (#4509, #4510, #4512, D13-s2-04).
    {
      const bad = []
      const line = `Fix review: merge ${'a'.repeat(40)}`
      const hist = (rows) => statsHistogram(rows.map((_, i) => ({ pr: String(i + 1) })), new Map(rows.map(([title, body], i) => [String(i + 1), { title, body: '', comments: body ? [{ body }] : [] }])), loop.classes)
      const low = hist([['fix: a', `Summary.\n\n${line}`], ['fix: b', line], ['fix: c', 'No verdict here.']])
      if (low.verdicts.get('merge')?.entries !== 1 || low.unclassified.join('|') !== `#1 (issue comment, line 3): ${line.slice(0, 70)}`) bad.push(`a verdict on line 3 was counted or unreported: ${JSON.stringify(low.unclassified)}`)
      const lanes = hist([['R12-X: y'], ['fix(R12-X): z'], ['R12: notes'], ['record: rows'], ['ci: absorb']])
      const capped = (n) => statsCoverageClassLine({ byClass: new Map([['x', { window: Array(12).fill('1'), noVerdict: Array(n).fill('1') }]]) })
      if (!capped(COVERAGE_LIST_CAP + 1).endsWith(' #1 +1 more)') || capped(COVERAGE_LIST_CAP).includes('more')) bad.push(`a list past its cap does not say how many it leaves out: ${capped(COVERAGE_LIST_CAP + 1)}`)
      if (livePath('.claude/rules/no-such-rule.md') !== '.claude/rules/no-such-rule.md') bad.push('a path that is nowhere does not answer itself')
      if (!statsCoverageClassLine(lanes.coverage).includes('group 1 of 1 (#1)') || !statsCoverageClassLine(lanes.coverage).includes('(untyped) 1 of 1 (#3)')) bad.push(`group titles: ${statsCoverageClassLine(lanes.coverage)}`)
      if (!statsCoverageLaneLine(lanes.coverage).endsWith('fix and feature 2 of 2 (#1 #2); record and chore 1 of 1 (#4); bot cycles 1 of 1 (#5); other 1 of 1 (#3)')) bad.push(`lanes: ${statsCoverageLaneLine(lanes.coverage)}`)
      // Every contract and rule, under each spelling a body uses, files under the
      // one tracked path; a bare role name and an ambiguous README file nowhere.
      const governed = (dir) => execFileSync('git', ['ls-files', `dev/governance/${dir}`], { cwd: ROOT, encoding: 'utf8' }).split('\n').filter((f) => f.endsWith('.md') && !f.endsWith('/README.md'))
      const contracts = [...governed('roles'), ...governed('dimensions')]
      const policy = new Set(policyFiles().map(livePath))
      const misfiled = contracts.filter((f) => policy.has(f)).flatMap((f) => {
        const base = path.posix.basename(f, '.md')
        return [f, `${base}.md`, `${base}-step-5`, canon(f)].filter((id) => frictionKey(id) !== f).concat(frictionKey(base) === f ? [`bare ${base}`] : [])
      })
      const rules = governed('rules').filter((f) => policy.has(f)).flatMap((f) => [f, path.posix.basename(f), path.posix.basename(f, '.md'), canon(f)].filter((id) => frictionKey(id) !== f))
      if (contracts.length < 18 || !contracts.some((f) => policy.has(f)) || misfiled.length || rules.length) bad.push(`misfiled friction ids: ${JSON.stringify([...misfiled, ...rules])}`)
      if (frictionResolves('README') || frictionResolves('README.md') || frictionResolves('orchestrator') || !frictionResolves('fixer-step-5')) bad.push('README or a bare role name resolved, or a contract step did not')
      // #5342: yield line explicitly discloses posted verdicts only.
      const roundsTxt = statsRoundsLine({ rounds: { firstMerge: 1, oneRound: 1, reverify: { entries: 0, prs: new Set() }, repair: { entries: 0, prs: new Set() }, repeat: { entries: 0, prs: new Set() } }, coverage: { verdictPrs: new Set(['1']) } })
      if (!/posted verdicts only/i.test(roundsTxt)) bad.push(`statsRoundsLine does not disclose posted verdicts only: ${roundsTxt}`)
      // #5410: identical consecutive verdict comments (same first line and first 400 chars) collapse to one round;
      // differing verdict bodies at the same head and non-adjacent repeats stay counted.
      const vBody = `Fix review: merge ${'a'.repeat(40)}\n\nbus-nonce: ${'1'.repeat(32)}\n` + 'x'.repeat(420)
      const vOther = `Fix review: merge ${'a'.repeat(40)}\n\nbus-nonce: ${'2'.repeat(32)}\n` + 'y'.repeat(420)
      const vBlk = `Fix review: blocked ${'a'.repeat(40)} harness: x`
      const dupHist = statsHistogram(
        [{ pr: '1' }, { pr: '2' }, { pr: '3' }],
        new Map([
          ['1', { title: 'fix: a', body: '', comments: [{ body: vBody, created_at: '2026-01-01T00:00:00Z' }, { body: vBody, created_at: '2026-01-01T00:00:10Z' }] }],
          ['2', { title: 'fix: b', body: '', comments: [{ body: vBody, created_at: '2026-01-01T00:00:00Z' }, { body: vOther, created_at: '2026-01-01T00:00:10Z' }] }],
          ['3', { title: 'fix: c', body: '', comments: [{ body: vBody, created_at: '2026-01-01T00:00:00Z' }, { body: vBlk, created_at: '2026-01-01T00:01:00Z' }, { body: vBody, created_at: '2026-01-01T00:02:00Z' }] }],
        ]),
        loop.classes,
      )
      // PR 1 deduped -> 0 repeat (1 oneRound); PR 2 differing body at same head -> 1 repeat;
      // PR 3 blocked after merge at same head -> 1 repeat, then merge after blocked -> 1 repair.
      if (dupHist.rounds.oneRound !== 1 || dupHist.rounds.repeat.entries !== 2 || dupHist.rounds.repair.entries !== 1) {
        bad.push(`#5410 dedup wrong: oneRound=${dupHist.rounds.oneRound} repeat=${dupHist.rounds.repeat.entries} repair=${dupHist.rounds.repair.entries}`)
      }
      // #5425: enumerateMerges emits carried PRs naming their carrier and reconcileCarried joins merged API list by landing sha.
      const carrierSha = '1'.repeat(40)
      const carriedSha = '2'.repeat(40)
      const multiEnum = enumerateMerges([{ sha: carrierSha, subject: 'Merge pull request #10 from o/batch' }], new Map([[carrierSha, ['10', '11']]]))
      if (multiEnum.prs.length !== 2 || multiEnum.prs[1].pr !== '11' || multiEnum.prs[1].carrier !== '10') {
        bad.push(`#5425 multi enumerateMerges wrong: ${JSON.stringify(multiEnum.prs)}`)
      }
      const rec = reconcileCarried(
        { mode: 'api', prs: [{ pr: '10', subject: 'Merge pull request #10', sha: carrierSha }], gapShas: [], otherMerges: [] },
        [{ number: 10, merge_commit_sha: carrierSha, title: 'batch' }, { number: 11, merge_commit_sha: carriedSha, title: 'carried' }],
        new Map([[carrierSha, carrierSha], [carriedSha, carrierSha]]),
      )
      if (rec.prs.length !== 2 || rec.carried.length !== 1 || rec.carried[0].pr !== '11' || rec.carried[0].carrier !== '10' || !gapLine(rec).includes('1 carried')) {
        bad.push(`#5425 reconcileCarried/gapLine wrong: ${JSON.stringify(rec)} ${gapLine(rec)}`)
      }
      if (bad.length) {
        console.log(`\nFIXTURE VACUOUS: the stats readers ${JSON.stringify(bad)}`)
        rc = 1
      }
    }
    pins += 1
    // THE DERIVED AND THE ROOT-CAUSE FAMILIES (#2436, #2437), driven over
    // synthetic histograms: three untaught words on one pull request each fire
    // `other (untaught)` at 3 while no word reaches 3 alone. A taught word and
    // the passing verdict are not members (null control: every taught row stays
    // out, a window with no untaught word prints no row). A word that files on
    // its own is subtracted (#2410). And the three root-cause words fold to one
    // family that a taught-only window never prints.
    {
      const mk = (rows) => {
        const h = new Map()
        for (const [k, prs] of rows) for (const pr of prs) bump(h, k, pr)
        return h
      }
      const d = { taught: ['harness', 'other', 'class-open'], passing: 'merge' }
      const fam = (h, name) => statsFamilies(h, d).find((f) => f.name === name)
      const split = mk([['body-stale', [1]], ['figure-wrong', [2]], ['claim-drift', [3]], ['harness', [4, 5, 6, 7]], ['merge', [8, 9, 10]]])
      const u = fam(split, UNTAUGHT_FAMILY)
      const taughtOnly = mk([['harness', [1, 2, 3]], ['other', [4]], ['merge', [5]]])
      const filedAlone = mk([['ci-red', [1, 2, 3]], ['body-stale', [4]]])
      const f = fam(filedAlone, UNTAUGHT_FAMILY)
      const rcFam = fam(mk([['root-cause-unanswered', [1]], ['root-cause-detectable', [2]], ['root-cause-unrecorded', [3]]]), 'root-cause')
      const rcSpelled = fam(mk([['red-checks', [1]], ['root-cause-detectable', [2]], ['root-cause-unrecorded', [3]]]), 'root-cause')
      const rcNull = fam(mk([['root-cause-detectable', [1]], ['root-cause-unrecorded', [2]]]), 'root-cause')
      if (
        !rcSpelled || rcSpelled.prs.size !== 3 || !rcNull || rcNull.prs.size !== 2 ||
        !u || u.prs.size !== 3 || u.union !== 3 || fam(taughtOnly, UNTAUGHT_FAMILY) ||
        !f || f.prs.size !== 1 || f.union !== 4 || f.filed.join() !== 'ci-red' ||
        statsFamilies(split).some((x) => x.name === UNTAUGHT_FAMILY) ||
        !rcFam || rcFam.prs.size !== 3 || fam(taughtOnly, 'root-cause')
      ) {
        console.log('\nFIXTURE VACUOUS: the derived `other (untaught)` or the declared `root-cause` family did not fold as pinned (3 untaught words on 3 PRs -> 3; taught and passing words out; a word filing alone subtracted; no derived list given -> no row; root-cause 1+1+1 -> 3; `red-checks` is a member: red-checks+detectable+unrecorded -> 3, and the same window without it -> 2)')
        rc = 1
      }
    }
    pins += 1
    // THE WIRING, NOT THE FOLD (#2436, #2942): `statsFindings` is what the
    // governance cron files from, so the derived list it hands `statsFamilies`
    // is driven end to end over synthetic merged pull requests. Three untaught
    // words on three PRs yield exactly one `verdict family` would-open for
    // `other (untaught)`; three `mutation` siblings (the #2942 spellings) on
    // three PRs yield one for `mutation` and none for the derived family; a
    // taught-only window opens neither.
    {
      const h40 = 'a'.repeat(40)
      const win = (rows) => {
        const prs = []
        const fetched = new Map()
        rows.forEach((word, i) => {
          const pr = String(7100 + i)
          prs.push({ pr, subject: `x (#${pr})` })
          fetched.set(pr, { body: '', comments: [{ body: `Fix review: blocked ${h40} ${word}: x` }] })
        })
        return { prs, fetched }
      }
      const opens = (rows, extraTaught = []) => {
        const { prs, fetched } = win(rows)
        const blocks = ['harness', 'other', 'class-open', ...extraTaught]
        return statsFindings({ prs, fetched, fetchError: null, classes: ['merge', 'blocked'], blocks, passing: 'merge' })
          .filter((f) => /would open .*\(family\)" -- verdict family/.test(f.message))
          .map((f) => /recurring friction: ([^"]+) \(family\)/.exec(f.message)[1])
      }
      const untaught = opens(['body-stale', 'figure-wrong', 'claim-drift'])
      const mutWords = ['mutation-unpinned', 'unpinned-site', 'vacuous-test']
      const mut = opens(mutWords, mutWords)
      const taughtOnly = opens(['harness', 'harness', 'other'])
      // A friction-id row: three distinct untaught friction rule ids on three
      // PRs. The derived family is the VERDICT table's; applied to friction
      // ids it would file a spurious `other (untaught)` friction family.
      const frictionWin = { prs: [], fetched: new Map() }
      ;['zz-alpha', 'zz-beta', 'zz-gamma'].forEach((id, i) => {
        const pr = String(7200 + i)
        frictionWin.prs.push({ pr, subject: `x (#${pr})` })
        frictionWin.fetched.set(pr, { body: `## Friction\n\n- \`${id}\`: \`cost\`: x.\n`, comments: [] })
      })
      const frictionFam = statsFindings({ ...frictionWin, fetchError: null, classes: ['merge', 'blocked'], blocks: ['harness', 'other', 'class-open'], passing: 'merge' })
        .filter((f) => /would open .*\(family\)" -- friction family/.test(f.message))
      if (
        untaught.join('|') !== UNTAUGHT_FAMILY || mut.join('|') !== 'mutation' || taughtOnly.length || frictionFam.length
      ) {
        console.log(`\nFIXTURE VACUOUS: statsFindings did not file the families end to end (3 untaught words on 3 PRs -> ${JSON.stringify(untaught)}, want one \`${UNTAUGHT_FAMILY}\`; mutation-unpinned + unpinned-site + vacuous-test -> ${JSON.stringify(mut)}, want one \`mutation\`; a taught-only window -> ${JSON.stringify(taughtOnly)}, want none; 3 untaught friction ids -> ${frictionFam.length} friction-family would-open(s), want none)`)
        rc = 1
      }
    }
    pins += 1
    // `cmdStats` reads the network, so its table wiring is pinned by shape: the
    // verdict table's family call must take the shared derived input, or the
    // `other (untaught)` row vanishes from `--stats` with every count unchanged.
    if (!/statsFamilies\(verdicts, derivedInput\(blocks, passingVerdict\(\)\)\)/.test(read('tools/policy/policy_lint.mjs') ?? '')) {
      console.log('\nFIXTURE VACUOUS: cmdStats no longer builds the verdict table\'s families from derivedInput(blocks, passingVerdict()); the derived `other (untaught)` row would drop from --stats in silence')
      rc = 1
    }
    pins += 1
    // A family that contains the passing verdict would open rework as
    // friction -- the one class the histogram withholds from its own row. The
    // declared set must never do it, and the pin is here so the next declared
    // family is checked rather than trusted.
    if (FRICTION_FAMILIES.some((f) => f.members.includes(passingVerdict()))) {
      console.log('\nFIXTURE VACUOUS: a declared friction family contains the passing verdict; the family arm would open rework as recurring friction')
      rc = 1
    }
  }
  if (!rc) console.log(`\nFIXTURE ok: ${found.length} error(s) hold ${pins} pins across ${Object.keys(REQUIRED_ROT).length} check classes on fixtures/policy-rot/ and fixtures/policy-loop/`)
  return rc
}

// The loop fixtures, loaded once. Returns null rather than throwing so the
// acceptance reports a missing fixture directory as VACUOUS. That is the same way it
// already reports a missing policy-rot/. It does not die with a stack trace
// that reads like a bug in the linter.
function loopFixtures() {
  const dir = '.claude/workflows/fixtures/policy-loop'
  try {
    const subjects = read(`${dir}/merged-subjects.txt`).split('\n').filter(Boolean)
    const payloads = JSON.parse(read(`${dir}/pr-payloads.json`))
    const prs = mergedPRs(subjects)
    const fetched = new Map()
    for (const [k, v] of Object.entries(payloads)) {
      if (k.startsWith('_')) continue
      fetched.set(k, v)
    }
    const healthy = new Set(payloads._healthy ?? [])
    const classes = verdictClasses()
    if (!classes) return null
    // The keying window. Its pull-request numbers are NOT in
    // merged-subjects.txt, on purpose. That list is also `record`'s
    // undispositioned-merge witness. So numbers added there would move
    // checkRecord's rot count and need matching rows in dispositions-healthy.md
    // to keep its silent arm silent. statsFindings is pure over injected
    // inputs, so this window is handed to it directly.
    const keys = JSON.parse(read(`${dir}/friction-keys.json`))
    const keysFetched = new Map()
    for (const [k, v] of Object.entries(keys)) {
      if (k.startsWith('_')) continue
      keysFetched.set(k, v)
    }
    const keysPrs = (keys._window ?? []).map((pr) => ({ pr }))
    if (!keysPrs.length) return null
    return {
      prs,
      healthyPrs: prs.filter((p) => healthy.has(p.pr)),
      fetched,
      keysPrs,
      keysFetched,
      classes,
      dispositionsRotten: read(`${dir}/dispositions-rotten.md`),
      dispositionsHealthy: read(`${dir}/dispositions-healthy.md`),
      sunsetRot: [{ file: `${dir}/sunset-rules.md`, text: read(`${dir}/sunset-rules.md`) }],
      sunsetHealthy: [{ file: `${dir}/sunset-healthy.md`, text: read(`${dir}/sunset-healthy.md`) }],
      friction: statsHistogram(prs, fetched, classes).friction,
      // Empty on purpose: the guard being pinned is "a detector with zero
      // recorded fires is held", and a fixture that inherited the real ledger's
      // fires would pin it only for as long as that ledger stayed the same shape.
      fires: new Set(),
      // Fixed, so `SUNSET: 2020-01-01` is past on every machine and every day,
      // and `2099-01-01` is future. A `new Date()` here would make the
      // acceptance's verdict depend on the calendar.
      today: new Date('2026-09-07T00:00:00Z'),
    }
  } catch {
    return null
  }
}

// --record-known-bad. `measuredRecord` says whether this reseed actually read
// merged history (it did iff --since was passed). When it did not, every
// `record|` entry is CARRIED FORWARD untouched: a reseed that measured no
// history has no evidence those defects were fixed. Dropping them would let
// an undispositioned merge back in unseen. That is the silent drain the whole ledger
// exists to prevent, arriving through the tool that maintains it.
function cmdRecord(findings, { measuredRecord = false } = {}) {
  const raw = read(KNOWN_BAD_FILE)
  const doc = raw ? JSON.parse(raw) : {}
  const before = new Map(
    (doc.entries ?? []).map((e) => (typeof e === 'string' ? [e, 1] : [e.key, e.count ?? 1]))
  )
  const counts = new Map()
  for (const f of findings) {
    if (NEVER_SUPPRESSED.has(f.check)) continue
    const k = keyOf(f)
    counts.set(k, (counts.get(k) ?? 0) + 1)
  }
  if (!measuredRecord) {
    for (const [k, c] of before) if (RECORD_KEY(k) && !counts.has(k)) counts.set(k, c)
  }
  const after = [...counts.keys()].sort().map((key) => ({ key, count: counts.get(key) }))
  const added = after.filter((e) => !before.has(e.key))
  const dropped = [...before.keys()].filter((k) => !counts.has(k))
  const moved = after.filter((e) => before.has(e.key) && before.get(e.key) !== e.count)
  doc._comment =
    'Defects present when policy_lint landed, each with its recorded number of occurrences. A finding not listed here is an error; MORE occurrences of a listed one is an error; fewer is an error until re-recorded; an entry that no longer fires is an error. The list may only shrink: ledger-growth refuses a new entry or a larger count against the merge base. After a fix, re-record with --record-known-bad.'
  // `sha`, not `at`: a local `at` shadowed the module's `at(path)` below.
  const sha = recordedAtSha()
  if (!sha) {
    console.log(`refusing to record: no merge base with origin/main, so ${KNOWN_BAD_FILE} would carry a provenance SHA nobody can resolve`)
    process.exit(2)
  }
  doc.recorded_at = sha
  doc.entries = after
  fs.writeFileSync(at(KNOWN_BAD_FILE), JSON.stringify(doc, null, 2) + '\n')
  const total = [...counts.values()].reduce((a, b) => a + b, 0)
  console.log(`recorded ${after.length} entr(ies), ${total} occurrence(s), to ${KNOWN_BAD_FILE}: +${added.length} -${dropped.length} ~${moved.length}`)
  for (const e of added) console.log(`  + ${e.count}x ${e.key}`)
  for (const k of dropped) console.log(`  - ${k}`)
  for (const e of moved) console.log(`  ~ ${before.get(e.key)} -> ${e.count} ${e.key}`)
  for (const f of ledgerGrowth(doc)) console.log(`  the next run REFUSES this [${f.check}]: ${f.message}`)
}

// ---------------------------------------------------------------------------
// pr-body. The evidence sections a pull request owes were honour-system, and on
// one day seven policy and gate pull requests merged with no independent verdict
// at their final head. Nothing at the merge boundary noticed, because the
// repository has no required check and no code-owner rule. This is the half of
// that gap a file in the repository can close: the body must SAY the things, in
// a shape a script reads, and CI re-executes the parts that are re-executable.
//
// It refuses an empty section rather than accepting silence, and accepts an
// explicit `n/a: <reason>` -- a reason a reviewer can disagree with beats a
// heading with nothing under it.

const REQUIRED_H2 = ['Head', 'Mutation proof', 'Null control', 'Figures', 'Red checks', 'Forward-carry', 'Friction']
const POLICY_H2 = ['Approval']
const FRICTION_EVENTS = ['unclear', 'contradiction', 'unenforced', 'stale', 'cost']
// A body writing `none` in backticks means the same thing as one writing none,
// and refusing the first would teach seats to write the second while meaning
// neither. Leading list markers and emphasis are stripped for the same reason.
const STRIP = "[-*\\s`_\"']*"
// A section IS `none` only when the `none`/`n/a` is the WHOLE section. The
// `[^\n]*$` tail is load-bearing: without it `^` matched at the start of the
// string and the pattern had no end anchor. So a section that opened with
// `None` on its first line and then carried real entries matched anyway. Then
// `frictionEntries` returned `[]` and every entry below the declaration was
// dropped. And a malformed entry there was accepted rather than refused
// (#1139). A `none`/`n/a` line that is not the whole section is a DECLARATION,
// not an entry; `frictionEntries` drops it so the entries below it are read. Callers
// pass trimmed text (`frictionEntries`, the `Forward-carry` read), so
// the tail cannot be a bare newline.
const isNone = (text) => new RegExp(`^${STRIP}(none|n/a)\\b[^\\n]*$`, 'i').test(text)
// `n/a` and `none` are not the same answer. `none` IS the content -- there were
// no red checks, nothing was carried. `n/a` says the section does not apply to
// this change, which is a judgement, and the whole point of the section is that
// a reviewer can disagree with it. A bare `n/a` gives them nothing to disagree
// with: six of them plus the right SHA satisfied the entire contract, exit 0.
const isBareNa = (text) => {
  const t = text.trim()
  if (!new RegExp(`^${STRIP}n/a\\b`, 'i').test(t)) return false
  const after = t.replace(new RegExp(`^${STRIP}n/a\\b`, 'i'), '').replace(/^[:\-\s]+/, '')
  return after.length < 3
}

// THE ONE FRICTION GRAMMAR. `.github/PULL_REQUEST_TEMPLATE.md` prescribes
// `none`, or one line per event: `<policy file>: <unclear|contradiction|
// unenforced|stale|cost>: <evidence>`, the id one `frictionResolves`
// accepts. `checkPrBody` refuses against this and the `--stats`
// histogram keys against it, through this one function, because two readings
// of the same section disagreed in silence (the measurement is at
// `frictionIds`).
//
// Tokenising: an entry OPENS on a list marker, on an `id: event:` shape, or on
// a near-miss `word:` shape; any other line CONTINUES the entry above it. The
// continuation rule is load-bearing -- this corpus wraps at eighty columns, so
// evidence longer than a few words spans lines, and treating each physical
// line as an entry refused the first well-formed body this check ever saw. The
// near-miss rule refuses `index: Cost:` and `index: unenforced but no
// second colon` instead of folding them into the entry above, where a
// malformed second entry cost nothing. The list-marker rule is the newest: a
// line that starts with `- ` or `* ` is a second event by the template's own
// words, whatever follows the marker. Before it existed, an unlabelled
// bullet after a labelled entry folded into that entry's evidence. It was accepted
// by the contract, counted as unlabelled by the histogram, visible to nobody.
//
// The id charset admits `#`, `/` and a LEADING `.`, so `CLAUDE.md#budgets` and
// a repo-relative path (`.claude/skills/steward/SKILL.md`) parse as ids: the
// template constrains the class, not the id, and the class is the half that
// carries meaning. The leading dot is #1305: a path is the most explicit
// spelling of the file it names, and a grammar that could not start on `.`
// dropped it into the unlabelled bucket, where it named no budget file at all. Backticks
// around the id and the class are tolerated because every other
// policy file writes an identifier that way. A
// section that is `none` has no entries; that is the contract's accept path
// and the histogram's zero, and it is decided here so neither caller can read
// `none` as one unparseable entry.
const FRICTION_ID = '[A-Za-z.][A-Za-z0-9_.#/-]*'
const FRICTION_ENTRY_RE = new RegExp(`^[-*]?\\s*\`?(${FRICTION_ID})\`?\\s*:\\s*\`?([a-z-]+)\`?\\s*:\\s*(.+)$`)
const FRICTION_OPENS_RE = new RegExp(`^[-*]?\\s*\`?${FRICTION_ID}\`?\\s*:\\s*\`?[a-z-]+\`?\\s*:`)
const FRICTION_NEAR_MISS_RE = new RegExp(`^[-*]?\\s*\`?${FRICTION_ID}\`?\\s*:`)
const FRICTION_BULLET_RE = /^[-*]\s/

// A TRAILER LINE IS NOT FRICTION (#1238, D13-01). The lines a tool or an
// assistant appends to a body are not. Examples are the Claude Code attribution, a
// `Co-Authored-By:` git trailer, GitHub's `Closes #N`-family keyword lines. These
// can OPEN entries under the rules above (a list-marked bullet; a `word:`
// near-miss). They name no rule and no event. So at the round-5 baseline 13
// of 54 merged bodies fed the unlabelled bucket 13 entries of boilerplate no
// seat wrote, 11 of them the attribution alone. And that bucket was the
// histogram's TOP ROW: the row `friction_issues.mjs` would have filed
// "[policy] recurring friction: (unlabelled friction bullet)" on. Dropped
// here, like a `none` declaration, so the histogram never counts one. The
// attribution lines among them are refused by `checkPrBody`'s attribution arm
// (R10-FLY-NO-FOOTERS); a `Closes #N` line is not. The drop is keyed on the LINE'S OWN SHAPE, a
// closed list: an attribution line, the one git co-author trailer token, and
// the closing/linking keywords GitHub itself defines, each before an issue
// number. None of the shapes is `<rule_id>: <event>: <evidence>`, so the drop
// cannot swallow a well-formed entry; the null control in tests/entities.py
// drives the same words mid-evidence, where no line-anchored shape matches,
// and the entry survives. The cloud harness appends one more, its session
// link alone on a line, which opened a `https:` near-miss and refused 8 body
// pushes over 5 topics in round 10 (dev/audit/rca/R10-RCA-BODY-LINT.md).
const FRICTION_TRAILER_RE =
  /^[-*]?\s*(?:(?:🤖\s*)?generated with\b|co-authored-by:\s|(?:closes?|closed|fixes?|fixed|resolves?|resolved|reverts?|refs|part of|supersedes)\s+#\d+\b|<?https:\/\/claude\.ai\/code\/session_[A-Za-z0-9]+>?\s*$)/i

// A `## Friction` `none` IS `none` only when nothing follows it: the
// vocabulary of `tools/audit/carry_audit.py`'s `NONE_ITEM` (#2341). That tool is the other
// reader of this section, so `none -- nothing to carry` is one entry to both
// rather than no entry here and an unrouted item there (#3766). `isNone`'s
// wider shape stays for the `Forward-carry` read, which carry_audit does not
// share with this one.
const FRICTION_NONE_RE = /^\W*(?:none|n\/a)\W*$|^\W*n\/a\s*:/i
const isFrictionNone = (text) => FRICTION_NONE_RE.test(text)

function frictionEntries(text) {
  const section = String(text ?? '').trim()
  if (!section || isFrictionNone(section)) return []
  const lines = []
  for (const raw of section.split('\n').map((l) => l.trim()).filter(Boolean)) {
    // A `none`/`n/a` line that is not the whole section is a DECLARATION, not
    // an entry -- the section below it carries the content. The whole-section
    // case returned above, so reaching here means entries follow; reading the
    // declaration as one unparseable entry would refuse a body whose entries
    // are well-formed, and dropping the section instead lost them (#1139).
    if (isFrictionNone(raw)) continue
    if (FRICTION_TRAILER_RE.test(raw)) continue
    const opens = FRICTION_BULLET_RE.test(raw) || FRICTION_OPENS_RE.test(raw) || FRICTION_NEAR_MISS_RE.test(raw)
    if (opens || !lines.length) lines.push(raw)
    else lines[lines.length - 1] += ' ' + raw
  }
  return lines.map((line) => {
    const m = FRICTION_ENTRY_RE.exec(line)
    if (!m || !FRICTION_EVENTS.includes(m[2])) return { line, id: null, event: null, evidence: null }
    return { line, id: m[1], event: m[2], evidence: m[3] }
  })
}

function sections(body) {
  const out = new Map()
  let cur = null
  let inFence = false
  for (const line of body.split('\n')) {
    if (CODEFENCE.test(line)) inFence = !inFence
    const m = inFence ? null : /^##\s+(.+?)\s*$/.exec(line)
    if (m) {
      cur = m[1]
      out.set(cur, [])
      continue
    }
    if (cur) out.get(cur).push(line)
  }
  for (const [k, v] of out) out.set(k, v.join('\n').trim())
  return out
}

// Reading the path list is separated from using it so the REFUSALS can be
// pinned. They are the fix's headline property -- a list that cannot be derived
// must not read as "touches no policy file". And round one found them
// unpinned. Deleting the empty-list refusal left the acceptance green and turned
// the empty case fail-open, which is the defect this keying exists to close.
function pathsFromFile(pathsFile) {
  let raw
  try {
    raw = fs.readFileSync(pathsFile, 'utf8')
  } catch {
    return { error: `--paths-file ${pathsFile}: unreadable. The approval gate reads the diff; a list that cannot be read is not an empty diff.` }
  }
  const paths = raw.split('\n').map((x) => x.trim()).filter(Boolean)
  if (!paths.length) {
    return { error: `--paths-file ${pathsFile} is empty. A pull request changes at least one file; an empty list means the derivation failed.` }
  }
  return { paths: canonList(paths) }
}

// `## Approval` is keyed on the DIFF, not on the title. It was keyed on
// `/^policy:/` against `github.event.pull_request.title` -- a string written by
// the same seat the section exists to constrain, so a one-word title change
// switched the requirement off. R3-D11-03 measured the hole rather than arguing
// it: one body, one head, only --title changed, exit 1 against exit 0. The
// title arm is KEPT as well: a seat that calls its change policy is taken at
// its word even when the diff touches no globbed path. Widening POLICY_GLOBS --
// which does not contain this file, nor .github/workflows/ -- is a policy
// question and the owner's, and is named in the body rather than taken here. AN
// AUTOFIX COMMIT MOVES THE HEAD WITHOUT MOVING THE EVIDENCE. `closures-autofix`
// `claims-autofix` and `mutation-autofix` (tests.yml) push onto a pull request after its body was
// written. So `## Head` names the seat's commit while CI runs on the bot's, and
// the body had to be edited and the run waited out again (#1107, run
// 35220336323 at b1afbcf). A chain of such commits directly on top of a commit
// the section names is accepted when EVERY commit in it has:
//   - author and committer both the bot identity the jobs configure;
//   - a whole message that is exactly one of the three autofix messages;
//   - exactly one parent;
//   - a diff against that parent that only MODIFIES the files that message's
//     job stages -- and, for the claims job, which only empties lists, adds no
//     line. The
// identity is git metadata anyone can write, and GitHub offers nothing
// better here. The bot's pushes are unsigned (`verification.reason` is
// `unsigned` on both #1107 commits). And a push with the PAT is attributed to
// the PAT's owner, a seat (run 35220336323's actor). So the other three carry
// the weight. A forged closures commit is a GATE_FILES change, so the `closures`
// job re-derives every closure at that head and refuses an under-scoped one. A
// forged claims commit can only delete claims. Then `fast`'s golden drift check
// refuses if a fixture really drifts. A forged pin commit is not re-checked:
// it can add a `killed_by` entry no run measured, exactly as a seat's own ledger
// edit can, and no check re-drives a pinned site at that head. Accepting the head asserts nothing
// about either file -- every other required context still runs at the real head.
//
// The constants are held here rather than read from tests.yml because this
// runs in the pull request's own checkout: a branch that edited the workflow
// would widen what it is excused for. tests/entities.py pins their agreement.
const AUTOFIX_BOT_COMMITS = {
  name: 'github-actions[bot]',
  email: '41898282+github-actions[bot]@users.noreply.github.com',
  messages: {
    // tests/closures_recorded/: one recording per script (tests/closure.py RECORDED_REL).
    'ci: re-record closures': { paths: ['tests/closures.json', 'tests/closures_recorded/'], mayAdd: true },
    'ci: drop inherited claims': {
      paths: ['tests/golden/claimed_drift.txt', 'tests/golden/card_claimed_drift.txt'], mayAdd: false },
    // A path ending in `/` is a directory the commit may add files under
    // (mayAdd only): the mutation ledger keeps one file per pinned site.
    'ci: pin killed mutants': { paths: ['tests/mutation_budgets.json', 'tests/mutation_ledger/'], mayAdd: true },
    // The merge-main bot (R9-CI-2b, .github/workflows/merge-main.yml): main
    // merged into the head with no resolution. Two parents; the tree must be
    // git's own merge of them outside main's merge-driver files, the carry
    // rule `app_approve.sh --carry` applies (#1667). The chain walks on down
    // the first parent, the pull request's own.
    'ci: merge main': { merge: true },
  },
}

// One commit's answer: `{ parent, message }` when it is an autofix commit, or
// `{ why }` naming the first condition it fails. Fail-closed: a commit this
// clone cannot read is refused, never assumed.
function autofixCommit(sha) {
  const bot = `${AUTOFIX_BOT_COMMITS.name} <${AUTOFIX_BOT_COMMITS.email}>`
  const short = sha.slice(0, 7)
  if (!/^[0-9a-f]{40}$/.test(sha)) return { why: `${short} is not a full commit SHA` }
  const meta = git(['show', '-s', '--format=%an <%ae>%x00%cn <%ce>%x00%P%x00%B', sha], { allowFail: true, quiet: true })
  if (!meta) return { why: `${short} is not a commit in this clone` }
  const [author, committer, parents, raw] = meta.split('\0')
  if (author !== bot || committer !== bot) return { why: `${short} is not authored and committed as ${bot}` }
  const message = raw.trim()
  if (!Object.hasOwn(AUTOFIX_BOT_COMMITS.messages, message)) return { why: `${short}'s message is not an autofix message` }
  const rule = AUTOFIX_BOT_COMMITS.messages[message]
  const ps = parents.trim().split(/\s+/).filter(Boolean)
  if (rule.merge) return autofixMerge(sha, short, message, ps)
  if (ps.length !== 1) return { why: `${short} has ${ps.length} parents` }
  const status = git(['diff', '--no-renames', '--name-status', ps[0], sha], { allowFail: true, quiet: true })
    .split('\n').filter(Boolean).map((l) => l.split('\t'))
  const numstat = git(['diff', '--no-renames', '--numstat', ps[0], sha], { allowFail: true, quiet: true })
    .split('\n').filter(Boolean).map((l) => l.split('\t'))
  if (!status.length) return { why: `${short} changes no file` }
  const underDir = (p) => rule.paths.some((r) => r.endsWith('/') && p.startsWith(r))
  const outside = status.map(([, p]) => p).filter((p) => !rule.paths.includes(p) && !underDir(p))
  if (outside.length) return { why: `${short} changes ${outside.join(', ')}, outside what "${message}" stages` }
  if (status.some(([s, p]) => s !== 'M' && !(s === 'A' && rule.mayAdd && underDir(p)))) return { why: `${short} does not only modify its files` }
  if (!rule.mayAdd && numstat.some(([added]) => added !== '0')) return { why: `${short} adds lines, and "${message}" only removes them` }
  return { parent: ps[0], message }
}

// A bot merge is accepted when its tree is git's own merge of its two parents
// outside the files main's .gitattributes routes to a driver. The files the
// driver resolved are re-checked by the gates that own them, as a seat's are.
function autofixMerge(sha, short, message, ps) {
  if (ps.length !== 2) return { why: `${short} has ${ps.length} parents, and "${message}" is a merge of two` }
  // Main, and main's attributes, never the parent's (#2059 round 1): a merge
  // of a branch that is not main is not a merge of main. Neither is one whose side routes a file to a driver
  // so a hand edit hides in the excluded set.
  if (!git(['rev-parse', '--verify', '--quiet', 'origin/main'], { allowFail: true, quiet: true }).trim()) {
    return { why: `${short}: this clone has no origin/main to check "${message}"'s second parent against` }
  }
  try {
    execFileSync('git', ['merge-base', '--is-ancestor', ps[1], 'origin/main'], { cwd: ROOT, stdio: 'ignore' })
  } catch { return { why: `${short} merges ${ps[1].slice(0, 7)}, which is not on origin/main` } }
  let out = ''
  try {
    out = execFileSync('git', ['merge-tree', '--write-tree', '--no-messages', ps[0], ps[1]],
      { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })
  } catch (e) { out = e.stdout ?? '' }
  const tree = out.split('\n')[0].trim()
  if (!/^[0-9a-f]{40}$/.test(tree)) return { why: `${short}: git merge-tree gave no tree for its parents` }
  const drivers = git(['show', 'origin/main:.gitattributes'], { allowFail: true, quiet: true }).split('\n')
    .filter((l) => !l.startsWith('#') && / merge=/.test(l)).map((l) => `:(exclude)${l.split(/\s+/)[0]}`)
  const moved = git(['diff', '--no-renames', '--name-only', tree, sha, '--', '.', ...drivers], { allowFail: true, quiet: true }).trim()
  if (moved) return { why: `${short} is not the automatic merge of its parents (${moved.split('\n').join(', ')})` }
  return { parent: ps[0], message }
}

// Walks down from the head while each commit is an autofix commit, stopping at
// the first parent `names` accepts. `{ base, accepted }` or `{ why }`.
function autofixChain(head, names) {
  const accepted = []
  for (let sha = head; ;) {
    const c = autofixCommit(sha)
    if (c.why) return { why: c.why }
    accepted.unshift({ sha, message: c.message })
    if (names(c.parent)) return { base: c.parent, accepted }
    sha = c.parent
  }
}

// A HEAD THE BODY DOES NOT NAME IS STILL DESCRIBED WHEN THE REVIEW CARRIES TO IT
// (R11-RECARRY-HEAD-RULE; PC-1113-10, PC-1113-19). A recarry (`remerge_main.sh`,
// `app_push.sh --recarry`) or the merge-main bot moves the head under a body that
// names the one measured, and pr-contract refused every such head until a seat
// re-described it (#3556, #3561, #3569). The question is the one the ruling
// already answers for a verdict -- "if there are no code changes, the previous
// review can be carried" (tvofi, 2026-10-27). So it is asked of its one
// predicate, `review_carry.py` (`app_approve.sh --carry` beneath it), never
// copied: CARRY from a commit `## Head` names is a head the body describes. Asked
// only of a named commit the head descends from and origin/main does not
// hold (`git rev-list <head> --not origin/main`). The predicate answers its own fork question (a head no branch of origin
// holds carries only the automatic merge of main). Anything but its exit 0
// -- FRESH-REVIEW, cannot decide, no such program -- leaves the refusal. `{
// base, why }` on a carry, `{ why }` otherwise. `root` is the tree whose
// review_carry.py answers: in CI the base's, which pr-contract restores.
function carriedHead(head, names, root = ROOT) {
  // The candidates are the head's own commits outside origin/main that `names`
  // -- the direct check's own rule, a full SHA or its 7-character prefix --
  // finds in the section: one naming rule for `## Head`, not a second grammar.
  const named = git(['rev-list', head, '--not', 'origin/main'], { allowFail: true, quiet: true })
    .split('\n').map((x) => x.trim()).filter((sha) => /^[0-9a-f]{40}$/.test(sha) && sha !== head && names(sha))
  if (!named.length) return { why: 'the section names no commit this head descends from that origin/main does not hold' }
  const whys = []
  for (const sha of named) {
    const r = spawnSync('python3', [path.join(root, 'tools', 'audit', 'seat', 'review_carry.py'), sha, head, '--main', 'origin/main'],
      { cwd: ROOT, encoding: 'utf8', timeout: 300000 })
    const lines = `${r.stdout ?? ''}`.split('\n').map((x) => x.trim()).filter(Boolean)
    const why = (lines.find((x) => x.startsWith('why: ')) ?? '').slice(5) || (r.stderr || String(r.error ?? `rc ${r.status}`)).trim().split('\n').pop()
    if (r.status === 0 && lines[lines.length - 1] === 'review_carry: CARRY') return { base: sha, why }
    whys.push(`${sha.slice(0, 7)}: ${why}`)
  }
  return { why: `review_carry.py carries from none it names (${whys.join('; ')})` }
}

// ---------------------------------------------------------------------------
// THE `## Red checks` OBLIGATION IS OVER EVERY HEAD, NOT ONLY THIS ONE (#1144).
//
// `fix-review.md` step 11 reads a red on ANY head as an answer the body owes. The
// CI wiring that supplies `red` -- `.github/workflows/pr-contract.yml`,
// "List the red checks at this head" -- queries `commits/${PR_HEAD}/check-runs`. So
// a check that failed at an earlier head and was cleared by a later push
// leaves NO check-run record against the current head at all. The red is gone
// before this check ever sees it, and a body that never named it passes. The
// instrument was head-only while the rule was not.
//
// This derivation reads the commits BETWEEN the merge base with `origin/main`
// and the head this run is at, instead. Those are the branch's own commits, and
// each push moves the head to one of them, so the red a later push cleared is
// still in the range after it has gone green. Commits `main` absorbed by a merge
// are NOT in it: merging moves the merge base to `main`'s tip. The list comes
// from the clone (`rev-list`), not from the API, which is what keeps it cheap
// and what keeps a red that `main` itself carried out of this pull request's
// obligation -- the `nightly-status` precedent in `fix-review.md` step 11.
//
// It needs the API -- a check run is not in the git clone -- and therefore a
// credential. Where the history cannot be read the check says which heads went
// UNCHECKED rather than reading the absence as a clean one, which is the
// fail-open this file refuses everywhere else. Where it could be read and the
// read failed, the run is REFUSED, on `--paths-file`'s own argument.
//
// `checkPrBody` itself does not change: `red` is still a list of names, and the
// refusal it drives is the one #956 wired. A
// check run's name is `<caller> / <job>` under the umbrella (DESIGN-P2 2.1),
// so the contract's own is `pr-contract / pr-contract`. The check `gate` is red
// whenever any required check is. Both are excluded from the red history, or
// the body would be asked to answer the verdict it feeds (N4). U6 forward-carry.
const PR_CONTRACT_CHECK = 'pr-contract / pr-contract'
const OWN_VERDICT_CHECKS = new Set([PR_CONTRACT_CHECK, 'gate'])
// THE REPORTERS THAT GRADE `main`, NOT THIS HEAD. `nightly-status` reports
// main's last scheduled run and `delivery-status` main's rowless merges; both
// run on every pull request so a stopped lane or batch is seen. Owing a
// `## Red checks` answer for them made every open pull request re-explain one
// fact about `main` (the 2026-09-24 CI census: most "red and not named"
// refusals were these two). Their tick stays red on the pull request; clearing
// it is the orchestrator's, on `main` (defect-root-cause.md). The set is read
// from the base's copy of this file, so a pull request cannot widen it.
//
// BUT BOTH RUN THE PULL REQUEST'S OWN CHECKOUT, so a diff that reaches what
// they read can redden them itself: deleting a merged pull request's row turns
// `delivery-status` OVERDUE, and nothing else refuses that before the merge
// (the #1592 review). The exemption is therefore VOID when the diff touches a
// reporter input: a path in REPORTER_INPUTS, or a delivery row that already
// existed at the base. Adding the pull request's own row is not a touch, which
// is why `existing` (the paths the base already had) is separate from `paths`;
// without it every row counts. So a caller that cannot say which rows are new
// loses the exemption rather than gaining it. No paths at all voids it too.
const MAIN_STATE_REPORTERS = new Set(['tests / nightly-status', 'governance / delivery-status'])
const REPORTER_INPUTS = new Set([
  'tests/delivery_status.py', 'tests/nightly_status.py',
  '.github/workflows/ci.yml', '.github/workflows/tests.yml', '.github/workflows/governance.yml',
  // nightly-status reads nightly.yml's runs since R10-CI-LAYOUT PR 1.
  '.github/workflows/nightly.yml',
  'docs/plan-2026-09-open-issues.md', 'docs/HANDOVER.md',
  'dev/programme/plan-2026-09-open-issues.md', 'dev/programme/HANDOVER.md',
])
// Both homes, as RECORD_CLASS_RES does: rows moved to dev/programme/delivery/
// and a reader of an older base still sees docs/delivery/.
const DELIVERY_ROW = /^(?:docs|dev\/programme)\/delivery\/[^/]+\.md$/

function reporterInputsTouched(paths, existing) {
  if (!paths.length) return ['(no changed-path list, so none can be ruled out)']
  const rows = (existing ?? paths).filter((p) => DELIVERY_ROW.test(p))
  return [...new Set([...paths.filter((p) => REPORTER_INPUTS.has(p)), ...rows])].sort()
}
// ONLY A REQUIRED RED OWES AN ANSWER (owner ruling tvofi, 2026-11-07: "not
// having anything block because of unnamed reds that is non required"). The
// required set is the one the merge train judges -- merge_train.py's `judged`
// over `gating_names` of main-protect-checks, read live -- and it is read
// through that owner (`merge_train.py owed-reds`), never a list copied here. A
// red is owed when its name is in that set, or is the job half of a name in
// it (prepr.sh's offline predictions ride `--red budget-raise-gate` and
// `--red mutation`. Those are the jobs of `budget-raise-gate / budget-raise-gate` and
// `tests / mutation`). Or it is a code-scanning alert (alert_list.py's lines:
// no check run, and owner ruling R-10 B made each one a red to answer). A set
// that cannot be read leaves every red owed, MAIN_STATE_REPORTERS' exemption
// included, which is the rule as it stood: the relaxation fails closed.
const ALERT_RED = /^code-scanning alert \d+ /
function redOwed(name, required) {
  if (ALERT_RED.test(name) || required.has(name)) return true
  for (const r of required) if (r.split(' / ').length === 2 && r.split(' / ')[1] === name) return true
  return false
}

// The reds of `names` that owe an answer, for either contract. `required` is the
// set or the thunk that reads it, called only when there is a red to judge.
function owedReds(names, required, touched) {
  const req = names.length && typeof required === 'function' ? required() : required
  return names.filter((name) => (req instanceof Set ? redOwed(name, req) : !MAIN_STATE_REPORTERS.has(name) || touched.length > 0))
}

// The live set, through its owner; { names } or { why }. `--required-file`
// (one name per line) replaces the read for a caller that already holds it.
// `root` is the tree whose merge_train.py answers: the checkout (in CI, the
// base's copy, which pr-contract restores), or the acceptance's stub tree.
function requiredFromTrain(root = ROOT) {
  const r = spawnSync('python3', [path.join(root, 'tools', 'audit', 'seat', 'merge_train.py'), 'owed-reds'],
    { cwd: root, encoding: 'utf8', timeout: 120000 })
  const names = (r.stdout ?? '').split('\n').map((x) => x.trim()).filter(Boolean)
  if (r.status !== 0 || !names.length) return { why: (r.stdout || r.stderr || String(r.error ?? `rc ${r.status}`)).trim().split('\n').pop() }
  return { names }
}

// checkPrBody's `required` thunk body: the Set, or null (every red owed) with a
// skip note when neither the file nor the owner yields a name.
function requiredSet(requiredFile, notes, root = ROOT) {
  let got
  if (requiredFile != null) {
    try { got = { names: fs.readFileSync(requiredFile, 'utf8').split('\n').map((x) => x.trim()).filter(Boolean) } } catch { got = { why: `--required-file ${requiredFile}: unreadable` } }
  } else got = requiredFromTrain(root)
  if (got.names?.length) return new Set(got.names)
  notes.push(`  skip    required-set: ${got.why ?? 'empty'} -- every red is owed an answer this run, as before the 2026-11-07 ruling`)
  return null
}

const RED_HISTORY_PAGE = 100
const RED_HISTORY_MAX_PAGES = 10

// Pure over run objects, so the acceptance drives it with no network and no
// token. RED is the corpus's own predicate -- conclusion `failure` on a
// COMPLETED run -- so skipped, cancelled, timed-out, neutral and still-running
// are not red, while a run that failed and then succeeded at the SAME commit
// still is. This job's own runs are excluded by the check-run NAME and nothing
// else, which is #956's argument: an id-keyed exclusion lets this job's prior
// red back in and deadlocks the body.
function failingCheckNames(runs) {
  const names = new Set()
  for (const run of Array.isArray(runs) ? runs : []) {
    if (run?.status !== 'completed' || run?.conclusion !== 'failure') continue
    if (OWN_VERDICT_CHECKS.has(run?.name)) continue
    if (typeof run?.name === 'string' && run.name.trim()) names.add(run.name)
  }
  return [...names].sort()
}

// The union over the commits, with the per-commit read injected so this is a
// pure function of its inputs -- the acceptance drives it with fixture runs. THE
// LOOP IS THE FIX, and the mutation proof is against it: it reads EVERY
// commit. A loop over the tip alone (`.slice(-1)`), which is what a head-only
// derivation amounts to, drops exactly the red this exists to keep. A read that
// fails is returned as a failure rather than skipped. A commit whose runs could
// not be read is an unmeasured commit. And a union over the measured ones alone
// would report a clean history it did not establish.
function redsOverCommits(commits, fetchRuns) {
  const reds = new Set()
  const byCommit = new Map()
  for (const sha of commits) {
    const got = fetchRuns(sha)
    if (!got.ok) return { ok: false, why: `check-runs at ${String(sha).slice(0, 7)}: ${got.why}` }
    const names = failingCheckNames(got.runs)
    byCommit.set(sha, names)
    for (const name of names) reds.add(name)
  }
  return { ok: true, reds: [...reds].sort(), commits: commits.length, byCommit }
}

// A RED MAIN GAVE THE BRANCH (PC-1113-20). A main-side defect (the weekend clock,
// PR 3444, fixed by PR 3578) turns a required lane red on every branch commit
// that ran in its window. And the history walk above keeps that red owed on each
// open head after the fix is merged in and the lane is green. A check registered
// in inherited_reds.json is answered by its RCA instead, and only when this
// head's own history shows it: not red at `head`, red only on commits that do
// not contain `fixed_by`, and `head` contains it. Anything else stays owed: a
// red on a commit carrying the fix is the branch's own. Pure: `isAncestor(a, b)`
// is handed in, so the acceptance drives it without a clone.
function inheritedReds(byCommit, head, entries, isAncestor) {
  const out = new Map()
  for (const e of entries) {
    if (out.has(e.check) || (byCommit.get(head) ?? []).includes(e.check) || !isAncestor(e.fixed_by, head)) continue
    const on = [...byCommit].filter(([, names]) => names.includes(e.check)).map(([sha]) => sha)
    if (on.length && on.every((sha) => !isAncestor(e.fixed_by, sha))) out.set(e.check, { ...e, commits: on.length })
  }
  return out
}

const INHERITED_REDS_DATA = path.join(HERE, 'inherited_reds.json')
// Fail-closed: an unreadable or malformed registry answers nothing, so every red stays owed.
function readInheritedReds(file = INHERITED_REDS_DATA) {
  try {
    const d = JSON.parse(fs.readFileSync(file, 'utf8'))
    return (Array.isArray(d.entries) ? d.entries : []).filter((e) =>
      typeof e?.check === 'string' && /^[0-9a-f]{40}$/.test(e?.fixed_by ?? '') && typeof e?.rca === 'string')
  } catch {
    return []
  }
}

function inheritedRedLine(name, e) {
  return `  answered inherited-red         \`${name}\` is red on ${e.commits} commit(s) before ${e.fixed_by.slice(0, 10)}, main's fix this head contains, and not at this head: answered by ${e.rca}`
}

// The credential. `ghGet` reads `GITHUB_TOKEN` by default, and a seat's own runs
// hold `GH_TOKEN`. The `gh` command reads the
// same two. This helper is what the red-history walk passes to
// `ghGet` explicitly, so the gate and the fetch agree on one credential and a
// seat's own push gate can read the history it is about to be judged on. Neither
// variable is a licence to print one: the value goes into curl's `-K -` config
// on stdin, exactly as `ghGet` sends it.
function ghCredential() {
  return process.env.GITHUB_TOKEN || process.env.GH_TOKEN || ''
}

// One bounded page-walk over a listing endpoint. These are read on a seat's
// push gate, so an unbounded walk against an endpoint that always returns a
// full page would hang it. `pick` unwraps the two shapes in play: a bare array,
// and `/commits/<sha>/check-runs`'s `{check_runs: []}`.
function ghGetList(pathname, pick = (d) => (Array.isArray(d) ? d : []), token) {
  const out = []
  for (let page = 1; page <= RED_HISTORY_MAX_PAGES; page++) {
    const got = ghGet(`${pathname}${pathname.includes('?') ? '&' : '?'}per_page=${RED_HISTORY_PAGE}&page=${page}`, token)
    if (!got.ok) return { ok: false, why: got.why }
    const arr = pick(got.data)
    out.push(...arr)
    if (arr.length < RED_HISTORY_PAGE) return { ok: true, data: out }
  }
  return { ok: false, why: `more than ${RED_HISTORY_PAGE * RED_HISTORY_MAX_PAGES} entries at ${pathname}` }
}

const RED_HISTORY_PICK_RUNS = (d) =>
  Array.isArray(d?.check_runs) ? d.check_runs : Array.isArray(d) ? d : []

// `{ok: true, data}` with the reds, or `{ok: true, none: <why>}` when there is
// no history to read (not a failure; a first push has no earlier head). Or it returns
// `{ok: false, why}` when the read failed and the run must be refused.
function redHistoryForHead(head, slug) {
  const base = git(['merge-base', 'origin/main', head], { allowFail: true }).trim()
  if (!/^[0-9a-f]{40}$/.test(base)) {
    return { ok: true, none: `origin/main and ${head.slice(0, 7)} share no merge base in this clone` }
  }
  const listed = git(['rev-list', `${base}..${head}`], { allowFail: true }).trim()
  const shas = listed ? listed.split('\n').map((s) => s.trim()).filter(Boolean) : []
  if (!shas.length) return { ok: true, none: `no commit sits between origin/main and ${head.slice(0, 7)}` }
  // ONE PROBE before the walk, and it is the line that separates an outage from
  // an unpushed commit: a repository resource that will not answer means no
  // later 404 can be read as "this commit has no runs".
  const token = ghCredential()
  const probe = ghGet(`/repos/${slug}`, token)
  if (!probe.ok) return { ok: false, why: probe.why }
  const union = redsOverCommits(shas, (sha) => {
    const got = ghGetList(`/repos/${slug}/commits/${sha}/check-runs`, RED_HISTORY_PICK_RUNS, token)
    if (got.ok) return { ok: true, runs: got.data }
    // 404/422 on a commit the clone has but GitHub does not: it is not pushed
    // yet, so it has no runs. That is a skip, not a failure -- a seat's push
    // gate runs BEFORE its push, and its own new head is exactly this case.
    if (/\b(404|422)\b/.test(got.why || '')) return { ok: true, runs: [] }
    return { ok: false, why: got.why }
  })
  if (!union.ok) return { ok: false, why: union.why }
  return { ok: true, commits: union.commits, reds: union.reds, byCommit: union.byCommit }
}

// The two lines this derivation prints, pinned on SHAPE in the acceptance for
// `enumSkipLine`'s reason: they carry no finding, so no count above can see
// them. The skip line's job is to make an unread history UNCHECKED rather than
// clean (the exact fail-open #1144 is about). And the record line names what
// was read, so a head that went red and then green is still on the record after
// the red is gone.
function redHistoryRecordLine(commits, reds) {
  return `  record   red-history           ${commits} commit(s) between origin/main and this head, every failure conclusion across them: ${reds.length ? reds.join(', ') : 'none'}`
}

function redHistorySkipLine(why) {
  return `  skip     red-history           ${why}; every head before the one this ran on is UNCHECKED this run, not confirmed clean -- a red a later push cleared would not be named here`
}

// TOOL ATTRIBUTION IS REFUSED (R10-FLY-NO-FOOTERS, widened by R12-INSTR-REF-PRIVACY-ATTRIB / P805).
// The owner's ruling (tvofi, 2026-10-22): "please have your seats not post claude code footers, especially
// not with direct links to sessions", then "make this ban persistent". The
// grammar's first reader is tools/audit/seat/ref_privacy.py's ATTRIBUTION,
// which the push guard judges commit messages with; this one is kept here
// because pr-contract runs only programs restored from the base, and
// agreement.mjs's `attribution` pair holds the two to one answer. Hence the
// same terms as there: ASCII case folding, explicit word edges, and
// [^\r\n\u2028\u2029] so JS matches Python after line-separator normalisation.
const ATTRIB_TOOL_NAME =
  '(?:Claude|Cursor|Codex|ChatGPT|Copilot|GitHub[ \\t]+Copilot|OpenAI[ \\t]+Codex' +
  '|Gemini|Antigravity|Google[ \\t]+Antigravity|Google[ \\t]+Jules|google-labs-jules' +
  '|copilot-swe-agent|devin-ai-integration|chatgpt-codex-connector|gemini-code-assist|gemini-cli' +
  '|cursor-agent|cursoragent|Devin[ \\t]+AI|Aider|Roo[ \\t]*Code|Roomote|OpenCode|Windsurf|Codeium' +
  '|Qwen[ \\t-]?Coder|Kilo[ \\t]*Code|Factory[ \\t]+Droid|Sweep[ \\t]+AI|sweep-ai|ZCode' +
  '|Sourcegraph[ \\t]+Cody|GPT-[0-9]+)'
const ATTRIB_AMBIG_TOOL = '(?:Devin|Jules|Cline|Cody|Amp|Kiro|Droid|Cascade|Augment)'
const ATTRIB_TOOL_BOT_NAME =
  '(?:claude|copilot|cursor|codex|devin|jules|gemini|antigravity' +
  '|aider|cline|opencode|windsurf|augment|sweep|factory|qwen|zcode)[A-Za-z0-9_-]*\\[bot\\]'
// The lookbehind names the local part's own characters, as ref_privacy.py's does, so a run is entered once.
const ATTRIB_EMAIL_AGENT_DOMAIN =
  '(?<![A-Za-z0-9._%+\\[\\]-])[A-Za-z0-9._%+\\[\\]-]+@(?:[A-Za-z0-9-]+\\.)*' +
  '(?:aider\\.chat|cline\\.bot|roocode\\.com|opencode\\.ai|ampcode\\.com|devin\\.ai|sweep\\.dev)'
const ATTRIB_EMAIL_VENDOR =
  '(?:noreply|no-reply|agent|bot|ai|swe-agent|claude|codex|chatgpt|cursoragent|cursor-agent' +
  '|cursor|copilot|devin|jules|gemini|antigravity|windsurf|codeium|augment|droid|cody|qwen-coder|zcode)' +
  '(?:[-_]?(?:bot|agent|ai|cli|code|swe-agent))?(?:\\[bot\\])?' +
  '@(?:[A-Za-z0-9-]+\\.)*(?:anthropic\\.com|openai\\.com|chatgpt\\.com|cursor\\.(?:com|sh)|anysphere\\.co' +
  '|cognition(?:-labs)?\\.ai|cognition-labs\\.com|codeium\\.com|windsurf\\.(?:com|ai)|augmentcode\\.com' +
  '|factory\\.ai|sourcegraph\\.com|alibabacloud\\.com|z\\.ai)'
const ATTRIB_EMAIL_EXPLICIT =
  '(?:cursoragent|cursor-agent|copilot-swe-agent|devin-ai-integration|google-labs-jules' +
  '|chatgpt-codex-connector|gemini-code-assist|gemini-cli|claude-code|factory-droid|sweep-ai)' +
  '(?:\\[bot\\])?@[A-Za-z0-9.-]+' +
  '|(?:gemini|jules|antigravity)@google\\.com' +
  '|copilot(?:\\[bot\\])?@github\\.com'
const ATTRIB_EMAIL_GH_NOREPLY =
  '(?:[0-9]+\\+)?(?:' +
  '(?:claude|claude-code|copilot|copilot-swe-agent|cursor|cursor-agent|cursoragent' +
  '|codex|chatgpt-codex-connector|devin-ai-integration|google-labs-jules' +
  '|gemini-code-assist|gemini-cli|antigravity|aider|opencode|windsurf' +
  '|codeium|augmentcode|factory-droid|sweep-ai|qwen-coder|zcode)(?:\\[bot\\])?' +
  '|(?:devin|jules|cline|cody|amp|kiro)\\[bot\\]' +
  ')@users\\.noreply\\.github\\.com'
const ATTRIB_TOOL_EMAIL =
  '(?<![A-Za-z0-9._+-])(?:' +
  ATTRIB_EMAIL_AGENT_DOMAIN + '|' + ATTRIB_EMAIL_VENDOR + '|' +
  ATTRIB_EMAIL_EXPLICIT + '|' + ATTRIB_EMAIL_GH_NOREPLY +
  ')(?![A-Za-z0-9.-])'
const ATTRIBUTION = [
  ['session-link', new RegExp(
    '(?<![A-Za-z0-9-])(?:' +
    'claude\\.ai/code/session_' +
    '|cursor\\.com/agents/[A-Za-z0-9_]' +
    '|chatgpt\\.com/(?:codex/tasks|share)/[A-Za-z0-9_]' +
    '|chatgpt\\.com/s/t_[A-Za-z0-9_]' +
    '|codex\\.openai\\.com/tasks/[A-Za-z0-9_]' +
    '|devin\\.ai/sessions/[A-Za-z0-9_]' +
    '|jules\\.google\\.com/(?:session|task)s?/[A-Za-z0-9_]' +
    '|opencode\\.ai/s/[A-Za-z0-9_]' +
    '|ampcode\\.com/threads/[A-Za-z0-9_]' +
    '|factory\\.ai/sessions/[A-Za-z0-9_]' +
    '|github\\.com/copilot/tasks/[A-Za-z0-9_]' +
    '|copilot-workspace\\.githubnext\\.com/[A-Za-z0-9_]' +
    '|github\\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/tasks/[A-Za-z0-9_]' +
    ')', 'i')],
  ['session-trailer', new RegExp(
    '^[ \\t]*(?:Claude|Cursor|Codex|ChatGPT|Copilot|Gemini|Antigravity' +
    '|Devin|Jules|Aider|Cline|OpenCode|Windsurf|Amp|Augment|ZCode)-Session[ \\t]*:', 'im')],
  ['co-author-trailer', new RegExp(
    '^[ \\t]*Co-Authored-By[ \\t]*:(?:' +
    '[ \\t]*(?:' + ATTRIB_TOOL_NAME + '|' + ATTRIB_TOOL_BOT_NAME + ')(?![A-Za-z0-9_])' +
    '|[ \\t]*' + ATTRIB_AMBIG_TOOL + '(?=[ \\t]*(?:\\[bot\\]|(?:AI|Bot|Agent|CLI|Code)(?![A-Za-z0-9_])|$))' +
    '|[^\\r\\n\\u2028\\u2029]*' + ATTRIB_TOOL_EMAIL +
    ')', 'im')],
  ['generated-footer', new RegExp(
    '^[^A-Za-z0-9\\r\\n\\u2028\\u2029]*Generated (?:with|by) \\[?(?:' +
    'Claude(?:[ \\t]+Code)?|Cursor|Codex|OpenAI[ \\t]+Codex|ChatGPT|Copilot|GitHub[ \\t]+Copilot' +
    '|Gemini(?:[ \\t]+(?:CLI|Code[ \\t]+Assist))?|Antigravity|Google[ \\t]+Antigravity' +
    '|Devin|Google[ \\t]+Jules|Aider|Cline|Roo[ \\t]*Code|OpenCode|Windsurf' +
    '|Augment(?:[ \\t]+Code)?|Amp(?:[ \\t]+Code)?|Factory[ \\t]+Droid|Sweep[ \\t]+AI|ZCode' +
    ')(?![A-Za-z0-9_])', 'im')],
]
export function attributionClasses(text) {
  return ATTRIBUTION.filter(([, re]) => re.test(String(text))).map(([c]) => c)
}

// THE BACKTRACKING PROBE'S CASES COME FROM THE EXPRESSION (P805): a hand-written
// list of runs passed two quadratic shapes. backtrackingCases returns the
// [lead, unit] pairs whose `lead + unit * n` drives every repeated class of
// `src`, on ref_privacy.py backtracking_cases's rule. That rule takes each character the class
// accepts, that character's kind against every other kind, and the lead itself,
// where a kind is the characters the expression cannot tell apart. Syntax the
// walk does not read throws, so a new construct is never left unprobed.
const PROBE_CHARS = [...new Set(['a', ...Array.from({ length: 94 }, (_, i) => String.fromCharCode(33 + i)), ' ', '\t', '\u00e9'])]
const GROUP_OPENERS = ['(?<!', '(?<=', '(?:', '(?=', '(?!', '(']
function backtrackingCases(src) {
  const contexts = [], classes = [], literals = new Set()
  let pos = 0
  const accepts = (cls, c) => new RegExp(`^${cls}$`, 'i').test(c)
  const take = (re) => { re.lastIndex = pos; const m = re.exec(src); if (m) pos = re.lastIndex; return m?.[0] }
  const branch = (lead) => {
    let text = lead
    while (pos < src.length && !'|)'.includes(src[pos])) {
      const opened = GROUP_OPENERS.find((o) => src.startsWith(o, pos))
      let atom, cls = null
      if (opened) {
        pos += opened.length
        const reached = group(text)
        atom = opened === '(' || opened === '(?:' ? reached.slice(text.length) : ''
      } else {
        const token = take(/\[\^?(?:\\.|[^\]\\])+\]|\\[^A-Za-z0-9]|[^\\[.{}*+?]/y)
        if (!token) throw new Error(`unread syntax at ${src.slice(pos, pos + 12)}`)
        if (token[0] === '[') {
          classes.push(cls = token)
          atom = PROBE_CHARS.find((c) => accepts(cls, c))
        } else {
          atom = '^$'.includes(token) ? '' : token.at(-1)
          if (atom) literals.add(atom)
        }
      }
      const quant = take(/[*+?]/y)
      if (quant && quant !== '?' && cls) contexts.push([text, cls])
      if (quant && quant !== '+') atom = ''
      text += atom
    }
    return text
  }
  const group = (lead) => {
    const found = [branch(lead)]
    while (src[pos] === '|') { pos++; found.push(branch(lead)) }
    pos++
    return found.reduce((a, b) => (b.length < a.length ? b : a))
  }
  group('')
  if (pos !== src.length + 1) throw new Error(`unbalanced group at ${pos}`)
  const kinds = new Map()
  for (const c of PROBE_CHARS) {
    const key = JSON.stringify([/\W|_/.test(c) && literals.has(c) && c, ...classes.map((k) => accepts(k, c))])
    if (!kinds.has(key)) kinds.set(key, c)
  }
  const cases = new Map()
  for (const [lead, cls] of contexts) {
    const units = PROBE_CHARS.filter((c) => accepts(cls, c))
    for (const x of kinds.values()) if (accepts(cls, x)) for (const y of kinds.values()) if (x !== y) units.push(x + y)
    for (const unit of lead ? [...units, lead] : units) cases.set(JSON.stringify([lead, unit]), [lead, unit])
  }
  return [...cases.values()]
}

const PROBE_LEN = 60000
const PROBE_CPU_MS = 250
// The first case of each [name, regex] that costs PROBE_CPU_MS of CPU, and the cases run per name.
export function slowCases(patterns = ATTRIBUTION, len = PROBE_LEN) {
  const slow = [], probed = {}
  for (const [name, re] of patterns) {
    const cases = backtrackingCases(re.source)
    probed[name] = cases.length
    for (const [lead, unit] of cases) {
      const text = lead + unit.repeat(Math.ceil(len / unit.length)).slice(0, len) + '!'
      const start = process.cpuUsage()
      re.test(text)
      const { user, system } = process.cpuUsage(start)
      if (user + system >= PROBE_CPU_MS * 1000) { slow.push([name, lead, unit, Math.round((user + system) / 1000)]); break }
    }
  }
  return { slow, probed }
}

// THE RAISE JUSTIFICATION IS THE GATE'S OWN READ (Triage P-F;
// dev/audit/rca/R10-RCA-RAISE-GATE-GRAMMAR.md). A mandated raise merges only
// when budget_raise_gate.py's justification() accepts the body's
// `## Raise justification` section, and three bodies this check passed were
// refused there at merge time (#2633 on the payments clause, #2647 on the score
// clause, twice). So the body is handed to `budget_raise_gate.py --check-body`,
// the function itself, never a copy of its regexes here: a mirror drifts, and
// covers only the clauses someone has already been refused on. Two triggers: the
// heading, and a diff that touches a `*_budgets.json` (C2) -- then the gate
// reads `--base...--head` with its own raises_between and refuses a raise whose
// body has no section. REFUSED, NOT WARNED: the train refuses that body
// identically under any mandate. A warning under a green check is read by no
// one (the RCA's refused M2). And the owner's own route costs one section,
// which is the list of payments fixer.md already owes a raise. A budget path
// with no base or head to read is refused, never skipped. The heading test is
// the gate's own -- Python's `splitlines()` boundaries and `strip()`
// whitespace, which JS's `split('\n')` and `trim()` are not -- and
// agreement.mjs's raise-justification concept drives both over the cases where
// they part. Returns the refusal, or null.
const PY_LINE_BREAK_RE = /\r\n|[\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/
const PY_STRIP_RE = /^[\t\n\v\f\r \x1c-\x1f\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+|[\t\n\v\f\r \x1c-\x1f\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$/g
function raiseJustification(bodyPath, body, { base = '', head = '', paths = [] } = {}) {
  const heading = body.split(PY_LINE_BREAK_RE).some((ln) => ln.replace(PY_STRIP_RE, '') === '## Raise justification')
  const budgets = paths.filter((f) => f.endsWith('_budgets.json'))
  if (!heading && !budgets.length) return null
  const diff = budgets.length && base && /^[0-9a-f]{40}$/i.test(head) && !/^0{40}$/.test(head)
  if (budgets.length && !diff) return `the diff touches ${budgets.join(', ')}, and no \`--base\` and \`--head\` name it, so whether it raises a cap -- and owes \`## Raise justification\` -- was not read. Pass both.`
  const r = spawnSync('python3', ['-I', path.join(HERE, 'budget_raise_gate.py'), '--check-body', bodyPath, ...(diff ? ['--base', base, '--head', head] : [])],
    { cwd: ROOT, encoding: 'utf8' })
  const said = `${r.stdout ?? ''}${r.stderr ?? ''}`.trim()
  if (r.status === 0) return null
  if (r.status === 1) return `${said} -- budget_raise_gate.py refuses this body at merge time, so it is refused here: a raise's body carries \`## Raise justification\` with a \`Payments tried: <what>\` line and an \`Architecture score: dS <n> <IMPROVES|NULL|WORSENS>\` line inside it, before the next \`#\` or \`##\` heading.`
  return `budget_raise_gate.py --check-body could not judge this body's \`## Raise justification\` or the raise it owes it for (${r.error ? r.error.message : `exit ${r.status}`}${said ? `: ${said.slice(0, 160)}` : ''}). A raise nobody checked is not one the gate will accept.`
}

// .github/dependabot.yml as the BASE has it (the pull request cannot widen what
// it is admitted under); '' when unreadable, which configures nothing.
function dependabotYmlAt(base) {
  if (base) return git(['show', `${base}:.github/dependabot.yml`], { allowFail: true, quiet: true })
  try { return fs.readFileSync(path.join(ROOT, '.github', 'dependabot.yml'), 'utf8') } catch { return '' }
}

// THE CONTRIBUTION LICENCE (owner order, 2026-12-03; docs/CONTRIBUTING.md,
// "The licence of what you contribute"). Every body but Dependabot's carries
// `## Contribution licence`: one ticked box naming the licence, which
// certifies that section's three points, and a `Third-party:` line naming each
// included work and its licence, or none. Not a REQUIRED_H2 heading: those take
// `n/a: <reason>`, and a licence statement has no not-applicable form. An
// App-authored body carrying a commit an allowlisted outside contributor
// authored (decision 0017's `outside_contributors.json`, at the base) is not
// that contributor's own statement, so it also links theirs: a
// `Contributor certification:` line holding a GitHub pull-request or comment
// URL. Presence is checked; what the link shows is the reviewer's to read.
const LICENCE_H2 = 'Contribution licence'
const LICENCE_BOX = /^\s*[-*]\s+\[([ xX])\]\s+(.*)$/
const THIRD_PARTY = /^\s*(?:[-*]\s+)?Third-party:[ \t]*(\S.*)?$/m
const CERT_LINK = /^\s*(?:[-*]\s+)?Contributor certification:.*https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/(?:pull|issues)\/\d+(?:#issuecomment-\d+)?\b/m
function outsideLoginsAt(base) {
  const rel = 'dev/governance/config/outside_contributors.json'
  let raw = ''
  if (base) raw = git(['show', `${base}:${rel}`], { allowFail: true, quiet: true })
  else try { raw = fs.readFileSync(path.join(ROOT, rel), 'utf8') } catch { raw = '' }
  try {
    const list = JSON.parse(raw).contributors
    if (Array.isArray(list)) return new Set(list.map((c) => String(c.login ?? '').toLowerCase()).filter(Boolean))
  } catch { /* refused by the caller */ }
  return null
}
function licenceProblems(secs, { author = null, commits = null, outsideLogins = null, base = '' } = {}) {
  const where = 'docs/CONTRIBUTING.md\'s licence section'
  if (!secs.has(LICENCE_H2)) {
    return [`no \`## ${LICENCE_H2}\` section. Add it with a ticked box certifying the three points of ${where} and a \`Third-party:\` line naming each included work and its licence, or none.`]
  }
  const text = secs.get(LICENCE_H2) ?? ''
  const msgs = []
  const boxes = text.split('\n').map((l) => LICENCE_BOX.exec(l)).filter((m) => m && /licen[cs]e/i.test(m[2]))
  if (!boxes.length) msgs.push(`\`## ${LICENCE_H2}\` holds no checkbox naming the licence; it is the certification of the three points of ${where}.`)
  else if (!boxes.some((m) => m[1] !== ' ')) msgs.push(`\`## ${LICENCE_H2}\`'s box is unticked: tick it to certify the three points of ${where}, or do not submit the change.`)
  const tp = THIRD_PARTY.exec(text)
  if (!tp || !tp[1]) msgs.push(`\`## ${LICENCE_H2}\` has no \`Third-party:\` line naming each included work and its licence, or none.`)
  const ours = author === 'app/hpo-author' || author === 'hpo-author[bot]'
  if (ours && Array.isArray(commits) && commits.length) {
    const logins = outsideLogins ?? outsideLoginsAt(base)
    if (logins == null) {
      msgs.push('dev/governance/config/outside_contributors.json is unreadable at the base, so whether this pull request carries an outside contribution is unknown; a carried one owes a `Contributor certification:` link.')
    } else {
      const theirs = [...new Set(commits.map((c) => c.author).filter((a) => logins.has(String(a).toLowerCase())))]
      if (theirs.length && !CERT_LINK.test(text)) {
        msgs.push(`this pull request carries commits by the outside contributor ${theirs.map((a) => `\`${a}\``).join(', ')}, and \`## ${LICENCE_H2}\` links no certification of theirs. Add \`Contributor certification: <url>\`: their ticked box on the fork pull request, or their comment.`)
      }
    }
  }
  return msgs
}

// A body stores no figure block (tools/pr/figure_block.py owns the rule and its
// `verify_text` is the other reader; agreement.mjs holds the two to one answer). A
// rendered block names the head it was rendered at, so every head move no
// seat made left it false; pr-contract renders the registered instruments into
// its job summary instead. Any marker line is refused: rendered, empty, typed,
// malformed or unclosed, and a close marker with no block above it.
const FIGURE_OPEN = /^<!-- figure-block: ([a-z][a-z0-9-]*)((?: [a-z]+=[0-9a-f]{40})*) -->$/
function figureBlockProblems(body) {
  const msgs = []
  let opened = false
  body.split('\n').forEach((line, i) => {
    if (line.startsWith('<!-- figure-block')) {
      const m = FIGURE_OPEN.exec(line)
      opened = true
      msgs.push(`line ${i + 1}: a stored figure block (${m ? `\`${m[1]}\`` : 'its marker does not parse'}); a body stores no rendered figure -- pr-contract renders the registered instruments at the head it grades into its job summary. Delete the block: \`figure_block.py strip <body>\``)
    } else if (line.startsWith('<!-- /figure-block')) {
      if (!opened) msgs.push(`line ${i + 1}: a figure-block close marker with no block above it; delete the line`)
      opened = false
    }
  })
  return msgs
}

// AN OUTSIDE CONTRIBUTOR'S PULL REQUEST (decision 0017). For an author that is
// neither App nor Dependabot. Only when the caller hands in the pulls
// API's answer as a file and the base ref, tools/pr/outside.py (pinned with
// this file in pr-contract: `tools/pr/*.py`) judges it offline, with no token. Exit
// 0 admits the author, 3 says not an outside pull request (the ordinary
// author rule stands). Anything else is a refusal whose lines are reported. This
// is pr-contract's early signal; `bus.sh adopt` is the gate.
function outsideAdmission({ author, pullFile, ref, repo, run = null }) {
  const none = { admitted: false, problems: [] }
  if (author == null || author === 'app/hpo-author' || author === 'hpo-author[bot]' || DEPENDABOT_AUTHORS.has(author)) return none
  if (!pullFile || !ref || !repo) return none
  let n = null
  try {
    n = JSON.parse(fs.readFileSync(pullFile, 'utf8')).number
  } catch { /* judged below */ }
  if (!Number.isInteger(n)) return { admitted: false, problems: [`the pull request file \`${pullFile}\` is unreadable, so the outside-contributor contract (decision 0017) could not judge this author`] }
  const spawn = run ?? ((args) => spawnSync('python3', ['-I', at('tools/pr/outside.py'), ...args], { cwd: ROOT, encoding: 'utf8' }))
  const r = spawn(['check', '--repo', repo, '--pr', String(n), '--ref', ref, '--early', '--no-fetch', '--pull-json', pullFile])
  if (r.status === 0) return { admitted: true, problems: [] }
  if (r.status === 3) return none
  const said = String(r.stdout ?? '').split('\n').map((x) => x.trim()).filter(Boolean).slice(0, 12).join('; ')
  return { admitted: false, problems: [`the outside-contributor contract (decision 0017, tools/pr/outside.py) refuses this pull request: ${said || `it exited ${r.status} and said nothing`}`] }
}

function checkPrBody(bodyPath, { base = '', head = '', title = '', red = [], paths = [], existing = null, notes = [], author = null, outsideAuthor = null, commits = null, required = null, outsideLogins = null } = {}) {
  // A Dependabot pull request answers the dependency-bump contract instead
  // (tools/policy/dependabot_contract.mjs); every other author, the full one.
  if (author != null && DEPENDABOT_AUTHORS.has(author)) {
    notes.push('DEPENDABOT: judged on the dependency-bump contract (tools/policy/dependabot_contract.mjs)')
    const owed = owedReds(red, required, reporterInputsTouched(paths, existing))
    return dependencyBumpProblems({ paths, commits, red: owed, manifests: dependabotManifests(dependabotYmlAt(base)) })
      .map((message) => ({ severity: 'error', check: 'pr-body', where: bodyPath, message }))
  }
  const out = []
  // The REST `/pulls/{n}` `.user.login` reports the App as `hpo-author[bot]`
  // while the GraphQL `author.login` reports `app/hpo-author`; accept both. An
  // outside contributor's pull request (decision 0017): `--outside-author`
  // is passed only after tools/pr/outside.py admitted this author's pull
  // request, and it names that one login. It relaxes this arm and nothing else.
  if (author != null && author !== 'app/hpo-author' && author !== 'hpo-author[bot]'
      && !(outsideAuthor != null && outsideAuthor !== '' && author === outsideAuthor)) {
    out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
      message: `the pull request author is \`${author}\`; a pull request is authored by the hpo-author App (decision 0011) — re-open it via tools/audit/app_push.sh, never push.sh` })
  }
  let body
  try {
    body = fs.readFileSync(bodyPath, 'utf8')
  } catch {
    return [{ severity: 'error', check: 'pr-body', where: bodyPath, message: 'unreadable' }]
  }
  const attribution = attributionClasses(body)
  if (attribution.length) {
    out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
      message: `the body carries a tool's attribution (${attribution.join(', ')}). The owner bans it (2026-10-22): delete the footer, the session link and any trailer.` })
  }
  const raise = raiseJustification(bodyPath, body, { base, head, paths })
  if (raise) out.push({ severity: 'error', check: 'pr-body', where: bodyPath, message: raise })
  const secs = sections(body)
  const byTitle = /^policy:/.test(title.trim())
  const policyPaths = paths.filter((f) => POLICY_GLOBS.some((re) => re.test(f)))
  const isPolicy = byTitle || policyPaths.length > 0
  const why = policyPaths.length
    ? `this diff touches ${policyPaths.length === 1 ? '' : `${policyPaths.length} policy files, including `}\`${policyPaths[0]}\``
    : 'the title declares this a policy change'
  const want = [...REQUIRED_H2, ...(isPolicy ? POLICY_H2 : [])]

  for (const h of want) {
    if (!secs.has(h)) {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: POLICY_H2.includes(h)
          ? `no \`## ${h}\` section, and ${why}. The owner approves a policy change before it merges; the section is where that is recorded.`
          : `no \`## ${h}\` section. Every one is content or an explicit "n/a: <reason>"; a missing heading is neither.` })
      continue
    }
    if (!secs.get(h)) {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: `\`## ${h}\` is empty. Write the evidence, or "n/a: <reason>" a reviewer can disagree with.` })
      continue
    }
    if (isBareNa(secs.get(h))) {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: `\`## ${h}\` is a bare "n/a". Say why it does not apply: "n/a: <reason>". \`none\` is an answer; \`n/a\` alone is a heading with the work left out.` })
    }
  }

  // The head the body claims must be the head CI is running. A body describing
  // an older head is the shape fix-review.md calls `head-moved` -- except where
  // everything between the two is the autofix jobs' own repair (`autofixChain`).
  const headSec = secs.get('Head') ?? ''
  const names = (sha) => headSec.includes(sha) || headSec.includes(sha.slice(0, 7))
  if (head && headSec && !names(head)) {
    const chain = autofixChain(head, names)
    const carried = chain.base ? null : carriedHead(head, names)
    if (chain.base) {
      notes.push(`HEAD: \`## Head\` names ${chain.base.slice(0, 7)}; accepted autofix commit(s) on top of it: ${
        chain.accepted.map((c) => `${c.sha.slice(0, 7)} (${c.message})`).join(', ')}`)
    } else if (carried.base) {
      notes.push(`HEAD: \`## Head\` names ${carried.base.slice(0, 7)}; review_carry.py carries it to ${head.slice(0, 7)}: ${carried.why}`)
    } else {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: `\`## Head\` does not name ${head.slice(0, 7)}, which is the head this ran on. Evidence measured at another head describes another tree. Nor is it an autofix repair on a head the section names: ${chain.why}. Nor does the review carry to it: ${carried.why}.` })
    }
  }

  // A carry destination that does not exist is a carry nobody receives, which is
  // the failure .cursor/rules/finding-propagation.mdc was written for.
  const carry = (secs.get('Forward-carry') ?? '').trim()
  if (carry && !isNone(carry)) {
    const toks = new Set()
    for (const re of [PATH_TOKEN_RE, MDC_PATH_RE]) {
      re.lastIndex = 0
      let m
      while ((m = re.exec(carry))) toks.add(m[0])
    }
    if (!toks.size) {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: '`## Forward-carry` names no destination file. Write `none`, or the path of the brief, contract or roster the finding lands in.' })
    }
    for (const tok of toks) {
      if (resolvePathToken(tok)) continue
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: `\`## Forward-carry\` names \`${tok}\`, which is not in the tree. A carry to a file that does not exist is not a carry.` })
    }
  }

  // Friction is the input to the policy-evolution loop. An entry the grammar
  // does not parse is a signal the histogram can only bucket, never classify,
  // so it is refused here, where the seat that wrote it can still fix it. It
  // is refused by the same parser the histogram keys with (`frictionEntries`), so the
  // contract cannot accept what the histogram cannot read. Free prose after a
  // parsed entry is its wrapped evidence and passes; a first line of free
  // prose, a bullet that names no rule and no class, and a near-miss are each
  // an entry that does not parse. Merged bodies are never re-read: this runs
  // on `pull_request` events only.
  for (const e of frictionEntries(secs.get('Friction'))) {
    if (e.id && !frictionResolves(e.id)) {
      out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
        message: `\`## Friction\` id \`${e.id}\` names no policy file. Name one \`--normalize-friction-keys\` resolves: CLAUDE.md, a \`dev/governance/\` rule, a role as its file (\`fixer.md\`) or a step of it (\`fixer-step-5\`), never its bare name, or a skill.` })
      continue
    }
    if (e.id) continue
    out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
      message: `\`## Friction\` line does not parse: ${JSON.stringify(e.line.slice(0, 50))}. Write \`none\`, or \`<policy file>: <${FRICTION_EVENTS.join('|')}>: <evidence>\`.` })
  }

  // A red check the body does not name is a red check nobody answered. The
  // ANALYSIS stays honour -- a script cannot judge whether an answer is good --
  // but naming it is mechanical, and naming it is what gets skipped.
  const redSec = (secs.get('Red checks') ?? '').trim()
  const touched = reporterInputsTouched(paths, existing)
  const silent = red.filter((name) => !redSec.includes(name))
  for (const name of owedReds(silent, required, touched)) {
    const why = MAIN_STATE_REPORTERS.has(name)
      ? ` It grades \`main\`, but this diff touches what it reads (${touched.join(', ')}), so the red may be this pull request's own.`
      : ''
    out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
      message: `check \`${name}\` is red and \`## Red checks\` does not name it.${why} Name the failure and answer it: the cheaper detector and its standing cost, or the finding that none exists.` })
  }

  for (const message of figureBlockProblems(body)) out.push({ severity: 'error', check: 'pr-body', where: bodyPath, message })
  for (const message of licenceProblems(secs, { author, commits, outsideLogins, base })) out.push({ severity: 'error', check: 'pr-body', where: bodyPath, message })

  return out
}

function cmdPrBody(args) {
  const val = (flag) => {
    const i = args.indexOf(flag)
    return i >= 0 ? args[i + 1] : null
  }
  const bodyPath = val('--pr-body')
  // The pull request must be authored by the hpo-author App (decision 0011);
  // a PR authored as tvofi or any other identity is refused, fail-closed,
  // because an author cannot approve their own code-owned PR.
  const author = val('--author')
  const admission = outsideAdmission({ author, pullFile: val('--outside-pull'), ref: val('--outside-ref'), repo: process.env.GITHUB_REPOSITORY ?? '' })
  // `--outside-author` is adoption's form (bus.sh adopt, after main's outside.py admitted it).
  const outsideAuthor = val('--outside-author') ?? (admission.admitted ? author : null)
  // `--red` may be REPEATED, once per name. A LONE `--red` value is still
  // split on commas -- the form `prepr.sh --self-test` drives -- but each
  // value of a repeated `--red` is ONE name, verbatim: CI's pr-contract job
  // passes one flag per check-run name it derived (#956). The comma form
  // cannot carry a name that itself contains a comma (a matrix job named over
  // two dimensions splits into fragments neither the refusal nor
  // `## Red checks` can match). Duplicated names collapse: a head that failed
  // a check twice, or a caller passing both forms, asks the question once.
  const redVals = args.flatMap((a, i) => (a === '--red' && i + 1 < args.length ? [args[i + 1]] : []))
  const red = [...new Set(
    (redVals.length > 1 ? redVals : (redVals[0] ?? '').split(','))
      .map((x) => x.trim())
      .filter(Boolean))]
  // The changed paths decide whether `## Approval` is owed, so a path list that
  // could not be derived must REFUSE rather than pass. An empty list reads as
  // "touches no policy file", which is the fail-open this check exists to close.
  const pathsFile = val('--paths-file')
  let paths = []
  if (pathsFile != null) {
    const got = pathsFromFile(pathsFile)
    if (got.error) {
      console.log(`  ERROR   [pr-body] ${got.error}`)
      return 1
    }
    paths = got.paths
  }
  // The changed paths the base already had (`--diff-filter=a`), which may be
  // empty: a pull request can add every file it touches. Absent, it stays null
  // and `reporterInputsTouched` counts every delivery row; unreadable refuses,
  // on `--paths-file`'s own argument.
  const existingFile = val('--existing-file')
  let existing = null
  if (existingFile != null) {
    try {
      existing = fs.readFileSync(existingFile, 'utf8').split('\n').map((x) => x.trim()).filter(Boolean)
    } catch {
      console.log(`  ERROR   [pr-body] --existing-file ${existingFile}: unreadable. A list that cannot be read is not a diff that added everything.`)
      return 1
    }
  }
  // THE `## Red checks` OBLIGATION IS OVER EVERY HEAD (#1144). CI derives `red`
  // from `commits/$PR_HEAD/check-runs`, so a red a later push cleared has no
  // check-run record at the head this runs on and silently drops out of the
  // list. The derivation below is that predicate widened to the branch's own
  // commits, so a cleared red is RECORDED (the `record` line) and then enforced
  // by the loop in `checkPrBody`, instead of vanishing.
  const notes = []
  const head = (val('--head') ?? '').trim()
  let redAll = red
  if (!/^[0-9a-f]{40}$/i.test(head) || /^0{40}$/.test(head)) {
    notes.push(redHistorySkipLine('`--head` is not a commit sha, so this run is not at a head the red history can be read for'))
  } else if (!ghCredential()) {
    notes.push(redHistorySkipLine('neither GITHUB_TOKEN nor GH_TOKEN is set, so no check run could be read'))
  } else if (!repoSlug()) {
    notes.push(redHistorySkipLine('origin is not a GitHub remote'))
  } else {
    const hist = redHistoryForHead(head, repoSlug())
    if (!hist.ok) {
      console.log(`  ERROR   [pr-body] the red history could not be derived: ${hist.why}`)
      return 1
    }
    if (hist.none) notes.push(redHistorySkipLine(hist.none))
    else {
      notes.push(redHistoryRecordLine(hist.commits, hist.reds))
      redAll = [...new Set([...red, ...hist.reds])]
      const isAncestor = (a, b) => git(['merge-base', a, b], { allowFail: true }).trim() === a
      const inherited = inheritedReds(hist.byCommit, head.toLowerCase(), readInheritedReds(), isAncestor)  // mut:inherited
      for (const [name, e] of inherited) notes.push(inheritedRedLine(name, e))
      redAll = redAll.filter((name) => !inherited.has(name))
    }
  }
  // `pulls/{n}/commits` as `sha<TAB>author<TAB>committer<TAB>verified` lines,
  // read by the Dependabot and licence arms; unreadable refuses, like --paths-file.
  const commitsFile = val('--commits-file')
  let commits = null
  if (commitsFile != null) {
    try {
      commits = parseCommits(fs.readFileSync(commitsFile, 'utf8'))
    } catch {
      console.log(`  ERROR   [pr-body] --commits-file ${commitsFile}: unreadable.`)
      return 1
    }
  }
  // Read only when a red goes unnamed (checkPrBody calls it lazily), so a body
  // naming every red, or a run with none, reaches no network at all.
  const requiredFile = val('--required-file')
  const required = () => requiredSet(requiredFile, notes)
  const findings = checkPrBody(bodyPath, { base: (val('--base') ?? '').trim(), head, title: val('--title') ?? '', red: redAll, paths, existing, notes, author, outsideAuthor, commits, required })
  for (const message of admission.problems) findings.push({ severity: 'error', check: 'pr-body', where: bodyPath, message })
  for (const n of notes) console.log(n)
  printFindings(findings)
  console.log(`\nPR-BODY: ${findings.length} error(s) in ${bodyPath}`)
  return findings.length ? 1 : 0
}

function cmdList() {
  console.log('policy_lint checks:\n')
  for (const c of CHECKS) console.log(`  ${c.name.padEnd(12)} ${c.what}\n${' '.repeat(16)}fixture: ${c.fixture}`)
}

// Reads one path per line on stdin and prints back the subset POLICY_GLOBS
// matches. `tools/pr/preflight.sh` is the consumer: it needs to know whether
// a path `git diff` named is policy. Its rule that "a fourth definition of
// what is policy is its own defect" makes copying the globs into a shell regex
// the wrong answer.
//
// WHY A FILTER RATHER THAN A LIST. `policyFiles()` resolves the globs against
// the TRACKED tree. So a policy file that exists on origin/main and not in this
// checkout (exactly the shape of a corpus that has fallen behind)
// is absent from it. A consumer intersecting with that list would go quiet
// on the case it most needs to see. A filter is a pure function of the path.
//
// ALWAYS READS STDIN, never a filename. A mode that reads stdin only sometimes
// blocks when it is handed a filename instead, the process is killed, and the
// kill reports success: that is how three merge bodies were once "verified"
// clean against preflight.sh (#605). One input channel, no branch to get wrong.
function cmdCorpusFilter() {
  let raw = ''
  try {
    raw = fs.readFileSync(0, 'utf8')
  } catch {
    raw = ''
  }
  for (const line of raw.split('\n')) {
    const f = line.trim()
    if (f && POLICY_GLOBS.some((re) => re.test(canon(f)))) console.log(f)
  }
}

// Reads one friction rule id per line on stdin and prints `<raw>\t<key>`, one
// row per input line, in order. Same channel and same argument as
// `--corpus-filter` above: friction_issues.mjs needs to know which key an
// ALREADY-FILED issue's title normalizes to before it can say that key is below
// threshold. A second copy of the normalization there would be a second
// definition of what one rule is. A blank line is skipped; every other line
// answers, so a consumer can check the row count against what it sent and
// refuse a partial answer rather than read a short list as "no match".
function cmdNormalizeKeys() {
  let raw = ''
  try {
    raw = fs.readFileSync(0, 'utf8')
  } catch {
    raw = ''
  }
  for (const line of raw.split('\n')) {
    const id = line.trim()
    if (!id) continue
    console.log(`${id}\t${frictionKey(id)}`)
  }
}

function cmdVerdictAliases() {
  const aliases = blockClassAliases()
  if (!aliases) {
    console.error(`policy_lint: could not read VERDICT_ALIASES from ${WAVE_SCRIPT}`)
    process.exit(1)
  }
  console.log(JSON.stringify(aliases))
}

// The word a poster asks about before a blocked verdict leaves its seat (#4511).
// An alias folds on read and is refused here: `survivor_list.py` reads the
// literal `mutation-vacuous:`, so an accepted `test-gap` would skip it. The
// answer is the last line printed, which the posters quote.
function cmdVerdictClass(word) {
  const taught = blockClasses()
  const aliases = blockClassAliases()
  if (!word || !taught || !aliases) {
    console.error(`policy_lint: --verdict-class needs a word, and VERDICT_CLASSES and VERDICT_ALIASES readable in ${WAVE_SCRIPT}`)
    return 2
  }
  if (taught.includes(word)) return 0
  console.error(Object.hasOwn(aliases, word)
    ? `policy_lint: \`${word}\` is an alias; write \`${aliases[word]}\``
    : `policy_lint: \`${word}\` is not a taught class word; use one of ${taught.join(', ')}`)
  return 1
}

function cmdBudgets(files) {
  const b = policyBudgets()
  const rows = sizes(files)
  console.log('file'.padEnd(46), 'lines', 'cap', ' ~tokens', ' cap', 'always')
  let alwaysTokens = 0
  for (const r of rows.sort((a, c) => c.lines - a.lines)) {
    const cap = b && b.files[r.file] != null ? String(b.files[r.file]) : '-'
    const tcap = b && b.files_tokens && b.files_tokens[r.file] != null ? String(b.files_tokens[r.file]) : '-'
    if (r.always) alwaysTokens += Math.round(r.bytes / 4)
    // A moved file's cap is keyed at its OLD path (`canon`), so the row prints
    // where the file lives and names the key. A reader grepping the live path
    // finds its cap here, which the budget file alone does not give them.
    const live = livePath(r.file)
    const key = live === r.file ? '' : `  key ${r.file}`
    console.log(live.padEnd(46), String(r.lines).padStart(5), cap.padStart(4), String(Math.round(r.bytes / 4)).padStart(8), tcap.padStart(5), (r.always ? '  yes' : '') + key)
  }
  // The band is printed on every aggregate row, not once in a footer. A seat
  // reads one line to decide whether it is refused, and a cap that now sits
  // below the measurement is only honest beside the ceiling it is half of.
  const band = bandOf(b)
  const agg = (cap) => (cap == null ? 'cap -' : band ? `cap ${cap} +band ${band} = ${cap + band}` : `cap ${cap}`)
  console.log(`\nalways-loaded: ~${alwaysTokens} tokens, ${agg(b ? b.always_loaded_tokens : null)}`)
  // The floor alone reads as the corpus cost; printing the three together is
  // what stops a re-record of one being mistaken for an improvement in all.
  const corpusTokens = rows.reduce((n, r) => n + Math.round(r.bytes / 4), 0)
  console.log(`corpus:        ~${corpusTokens} tokens, ${agg(b ? b.corpus_tokens : null)}`)
  for (const [role, spec] of Object.entries((b && b.roles) || {})) {
    console.log(`role ${role.padEnd(9)} ~${roleTokens(rows, spec.opens)} tokens, ${agg(spec.cap)}`)
  }
  if (band) console.log(`\nThe working band applies to the five aggregate caps only; every per-file cap above is compared exactly. Re-record an aggregate down when it falls more than ${band} below its cap, and on any reclassification.`)
}

// A HOOK THAT IS NOT WIRED, OR WIRED TO A FILE THAT IS NOT THERE, IS INDISTIN-
// GUISHABLE FROM ONE THAT WORKS. It fires silently, or not at all, and the seat
// it was written to catch never learns either way -- `defect-root-cause.md`
// records that this corpus already claimed a hook it had never built.
//
// TWO HALVES, and the first was missing when this sentence was first written. Iterating
// `.claude/settings.json` can only judge what is IN it: deleting an
// entry left this reporting `HOOKS ok: 2 wired hook(s)` and rc=0, and pointing
// `PreToolUse` at `session-start.sh` left it green at three. A check over a set
// the defect can shrink is a check over an empty set in the limit. So REQUIRED
// pins the roster by MEMBERSHIP -- event AND script, not a count, because a
// count is satisfied by a duplicate and by a swap (#614 round 3).
//
// The second half: for every `command` in the file, the script exists, and
// `--self-test` exits 0. The self-test is the substance --
// existence alone would have passed the first draft of `pre-edit.sh`, whose
// python read its own heredoc as the payload and fell open on every path it was
// written to refuse. Nine ALLOW controls passed. Only the refusals caught it.
function cmdHooks(settingsPath) {
  const rel = settingsPath || '.claude/settings.json'
  const abs = path.join(ROOT, rel)
  let parsed
  try {
    parsed = JSON.parse(fs.readFileSync(abs, 'utf8'))
  } catch (e) {
    console.log(`HOOKS: ${rel} does not parse: ${e.message}`)
    return 1
  }
  // D11-s2-02: this check used to read only whether a script was wired, never
  // whether the group's own `matcher` (a PreToolUse-only field) or a hook's own
  // `type` could ever let that script run. A PreToolUse group whose matcher
  // names no edit tool passed as wired. Claude Code never fires it on an
  // edit. And the RCA carry-in (I3) found the same blind leaf in `type`: a
  // hook whose `type` is not `command` is never executed either, on any of
  // the three events. Both are checked against the actual tool contract, not
  // against this file's own fixture, so a wrong value in either field is
  // caught the same way a missing script is. The
  // tools a PreToolUse hook script exists to judge, keyed on the SCRIPT: a
  // matcher is blind when it cannot fire on any tool its own script reads. One
  // list for every script made `pre-bash.sh` under a `Bash` matcher read as
  // blind, and passed it wired to the edit tools -- where it never sees a
  // command. A PreToolUse script not named here is tested against the edit
  // tools, the contract this check was written for.
  const EDIT_TOOLS = ['Edit', 'Write', 'MultiEdit', 'NotebookEdit']
  const HOOK_TOOLS = { '.claude/hooks/pre-bash.sh': ['Bash'] }
  const rows = []
  for (const [event, groups] of Object.entries(parsed.hooks || {})) {
    for (const g of groups || []) {
      for (const h of g.hooks || []) {
        if (h.type !== 'command') { rows.push({ event, script: h.command || '(none)', verdict: 'BAD TYPE', why: `type ${JSON.stringify(h.type ?? null)} is not "command", so this entry never runs` }); continue }
        // The command is a shell line with $CLAUDE_PROJECT_DIR and quoting in
        // it. The SCRIPT is what this checks, so pull the one repository path
        // out of the line rather than trying to run the line.
        const m = String(h.command || '').match(/[.\w/-]*\.claude\/hooks\/[\w.-]+\.sh/)
        if (!m) { rows.push({ event, script: h.command || '(none)', verdict: 'UNREADABLE', why: 'no .claude/hooks/*.sh path in the command line' }); continue }
        const script = `.claude/hooks/${m[0].split('/').pop()}`
        if (event === 'PreToolUse') {
          // A missing matcher, `""` and `"*"` are Claude Code's own "match every
          // tool" spellings (docs/settings reference), not a pattern to compile. Feeding
          // `"*"` to `RegExp` throws (an unquantified `*` at the
          // start), which this used to read as MATCHER BLIND on a group that in
          // fact fires on every tool. Claude Code itself tests a matcher
          // unanchored, so this does too rather than requiring a whole-string
          // match a real config was never written to satisfy.
          const tools = HOOK_TOOLS[script] || EDIT_TOOLS
          let fires = g.matcher == null || g.matcher === '' || g.matcher === '*'
          if (!fires) {
            try { fires = tools.some((t) => new RegExp(g.matcher).test(t)) } catch { fires = false }
          }
          if (!fires) rows.push({ event, script, verdict: 'MATCHER BLIND', why: `matcher ${JSON.stringify(g.matcher)} cannot fire on ${tools.join(', ')}, the tools ${script} judges, so it never sees one` })
        }
        if (!fs.existsSync(path.join(ROOT, script))) { rows.push({ event, script, verdict: 'MISSING', why: 'the command names a file that is not in the tree' }); continue }
        let out = ''
        let code = 0
        try {
          out = execFileSync('bash', [script, '--self-test'], { cwd: ROOT, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] })
        } catch (e) {
          code = e.status === undefined ? 1 : e.status
          out = `${e.stdout || ''}${e.stderr || ''}`
        }
        const tail = out.trim().split('\n').pop()
        rows.push({ event, script, verdict: code === 0 ? 'ok' : 'SELF-TEST FAILED', why: tail })
      }
    }
  }
  if (!rows.length) {
    console.log(`HOOKS: ${rel} wires no hooks at all. A settings file with an empty \`hooks\` key reads exactly like one that works.`)
    return 1
  }
  // Each hook stands in for a rule whose cheaper detector this corpus otherwise
  // pays CI or a release stamp for; losing one silently is losing that rule.
  const REQUIRED = [
    ['SessionStart', '.claude/hooks/session-start.sh'],
    ['PreToolUse', '.claude/hooks/pre-edit.sh'],
    ['PreToolUse', '.claude/hooks/pre-bash.sh'],
    ['Stop', '.claude/hooks/stop-selfcheck.sh'],
  ]
  const absent = REQUIRED.filter(([e, sc]) => !rows.some((r) => r.event === e && r.script === sc))
  for (const [e, sc] of absent) {
    rows.push({ event: e, script: sc, verdict: 'NOT WIRED', why: `${rel} wires no ${e} hook running this script, so the rule it stands in for is enforced nowhere before CI` })
  }
  for (const r of rows) console.log(`  ${r.verdict.padEnd(17)} ${r.event.padEnd(13)} ${r.script}  ${r.why}`)
  const bad = rows.filter((r) => r.verdict !== 'ok')
  console.log(bad.length
    ? `\nHOOKS REFUSED: ${bad.length} of ${rows.length} hook(s) checked is not wired, missing, unreadable, or fails its own --self-test`
    : `\nHOOKS ok: ${rows.length} wired hook(s) exist and pass their own --self-test`)
  return bad.length ? 1 : 0
}

// `--since <ref>` and `--window-cache <file>` take a value, so the value must
// not fall through to the positional list and be linted as a file path. Parsed
// explicitly rather than by filtering on a leading `--`.
function parseArgs(argv) {
  const flags = []
  const positional = []
  const valued = { since: null, 'window-cache': null }
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    const name = Object.keys(valued).find((k) => a === `--${k}` || a.startsWith(`--${k}=`))
    if (name) {
      valued[name] = a.includes('=') ? a.slice(a.indexOf('=') + 1) : (argv[++i] ?? null)
      continue
    }
    ;(a.startsWith('--') ? flags : positional).push(a)
  }
  return { flags, positional, since: valued.since, windowCache: valued['window-cache'] }
}

// ---------------------------------------------------------------------------
// The loop-mode drivers. Each prints and then exits: none of them lints the
// corpus, and none of them runs the acceptance, which belongs to the CI path.

// THE OTHER HALF OF THE WINDOW GUARD, and the sibling of `enumSkipLine` above. That
// marker covers a dead FETCH -- git listed the window's commits and the
// commit-to-PR map would not answer. This one covers a bad REF, which is the
// arm BEFORE it. There, `git log <ref>..origin/main` is fatal, `firstParentCommits`
// returns [], `fetchPullsBySha` over zero commits succeeds trivially. Then
// the enumeration reports `api` mode with an empty window and no marker of any
// kind. The bad-ref arm is marker-less by construction, which is why it needed
// its own.
//
// Measured at d1a531b: `--since 6.5.0` (the contents of VERSION -- the release
// TAG is `v6.5.0`, so the composition the dispatch briefs prescribe names no
// revision) printed `RECORD: 0 merged pull request(s)` and `TOTAL: 0 error(s)`
// at rc=0, byte-identical in shape to `--since origin/main`, a ref that DOES
// resolve over a genuinely empty window. Two opposite claims, one output.
//
// Pure over its three arguments so the acceptance drives it without a
// repository, and listed in LOOP_CHECK_NAMES so emptying it is a mutation the
// mutants lane refuses rather than a silent string change.
export function badRefLine(ref, mode, range) {
  return `  refuse   since-ref             ${mode} was given --since ${ref}, which names no revision here, so \`git log ${range}\` is fatal and the window could not be DERIVED; measuring nothing rather than printing a zero -- a zero over a window that was never derived and a zero over a window derived and found empty are opposite claims, and only one of them is a reason to stop looking`
}

// `^{commit}` rather than a bare `--verify`: it peels an annotated tag to the
// commit `git log` will actually walk, and refuses a name that resolves to a
// tree or a blob -- which `git log <ref>..` would also reject. What this asks
// is exactly what the range needs, not a weaker proxy for it.
function resolvesToCommit(ref) {
  return !!git(['rev-parse', '--verify', '--quiet', `${ref}^{commit}`], { allowFail: true }).trim()
}

// A window that was not given and a window that cannot be derived are the same
// CALLER error -- "there is no window to measure" -- so they share this seat and
// they share rc=2. Deliberately not rc=1 on `--record`, whose rc IS its error
// count: a bad ref found no undispositioned merge, and returning 1 would report
// a corpus defect that nothing measured. Deliberately not rc=0 with a marker
// either, which is #957's discipline for an UNREACHABLE API -- a transient,
// external condition on a required context, where reddening would gate every
// pull request on GitHub's availability. A bad ref is none of that: it is
// deterministic, local, reproducible, and fixed by typing a different argument. Nothing
// has to recover for the next run to succeed, so the outage precedent
// does not transfer and the `requireSince` precedent -- caller error, exit 2 --
// does.
function requireSince(since, mode) {
  if (since) {
    if (resolvesToCommit(since)) return since
    console.log(badRefLine(since, mode, `${since}..${mainRef()}`))
    process.exit(2)
  }
  console.log(`${mode} needs a window: pass --since <ref>. It measures pull requests merged in <ref>..origin/main, and without a ref there is no window to measure.`)
  process.exit(2)
}

// AN UNSET TOKEN IS A CALLER ERROR, NOT AN OUTAGE, and the two are the same
// `{ok:false}` to `ghGet` while being opposite things to whoever reads the run.
//
// `--record` reads the window's merges through `/commits/<sha>/pulls`. With no
// token `ghGet` refuses before it calls `curl`, `mergedPRsFromWindow` falls
// back to subject mode, and the mode judges none of the numbers it lists: it
// prints `RECORD: n/a` and exits 0. That is the whole check standing down over a
// window it never looked at. `enumSkipLine` says UNCHECKED
// out loud beside it, and a loud line is what a human reads; rc=0 is what the
// job's `continue-on-error` step, the run summary's verdict and any `&&` after
// it read. All three read it as "no undispositioned merge".
//
// WHY THIS DOES NOT REOPEN #957. That discipline keeps rc=0 for an UNREACHABLE
// API -- transient, external, nothing the caller can do -- because reddening a
// required context on GitHub's availability gates every pull request on an
// outage. An unset token is none of those: deterministic, local, reproducible,
// and fixed by setting one variable. It is exactly the class `requireSince`
// already exits 2 on. And it takes the same rc for the same reason. The
// caller was misconfigured. So the mode measured nothing and says so, rather
// than reporting an error count nothing produced (rc=1) or a clean window
// nothing read (rc=0). An HTTP failure, a rate limit, a 403 on a token that IS
// set: unchanged, still the skip line and still rc=0.
//
// SCOPED TO `--record` AND NOTHING ELSE, because it is the mode whose zero is a
// verdict. `--stats` is run `|| true` by design and `--record-known-bad` with a
// window writes a ledger a reviewer reads in the diff; widening this to either
// is a separate change with its own callers to check.
//
// THE CALLERS. The rule, so a reader re-derives the set rather than trusting a
// number that ages. It is every tracked file that invokes this script with `--record`
// as an argument. Run `git grep -n -- '--record' -- .github .claude tools tests
// docs`. From those, take away the hits that are this file's own usage banner or prose about
// the mode, and those of `--record-known-bad`, a different mode this guard does
// not touch. Run at the head of the pull request that added the guard, that
// rule names two invokers, and an earlier draft of this comment claimed one:
//
//   `.github/workflows/governance.yml`, the `Every merged pull request has a
//   disposition` step. It sets `GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}`, so
//   it takes the authenticated path and is unaffected.
//
//   `tools/policy/policy_lint_envmatrix.mjs`, twice: the `since-ref` bad-ref
//   row and that row's own null control. Both now pass a fixture token in the
//   child's env, so the matrix stays drivable by a seat with no token -- which
//   it had stopped being, and which is how the false enumeration was found.
//
// Neither is a cron. A future caller that cannot hold a token belongs in that
// list with its arm, not in a widened guard.
function requireToken(mode) {
  if (process.env.GITHUB_TOKEN) return
  console.log(`${mode} needs GITHUB_TOKEN. It enumerates the window's merged pull requests through the GitHub API, and unauthenticated it enumerates nothing -- which this mode would otherwise print as a window with no undispositioned merge in it. Set GITHUB_TOKEN and re-run; an API that is reachable but failing still reports and exits 0, because that is an outage rather than a misconfiguration.`)
  process.exit(2)
}

function cmdRecordDispositions(since, cacheFile) {
  requireToken('--record')
  const enumerated = mergedPRsFromWindow(since, cacheFile)
  const prs = enumerated.prs
  console.log(`RECORD_ENUM: ${enumerated.read ?? enumerated.mode}${enumerated.why ? ` (${enumerated.why})` : ''}`)
  console.log(windowCacheLine(cacheFile, [['commit-to-PR map', enumerated.fromCache]]))
  // The enumeration guard's loud half (#957 discipline -- see enumSkipLine).
  // RECORD_ENUM alone states the MODE, not the confidence. After a failed
  // enumeration no disposition is judged, and only the checks below that read the
  // tree set the exit code.
  const judged = !enumerated.why
  if (enumerated.why) console.log(enumSkipLine(enumerated.why))
  console.log(gapLine(enumerated))
  // THE RECORD-CLASS PARTITION. The bar (`checkRecord`, unchanged) is applied
  // to the ordinary merges only; a record-class merge is listed, with its
  // number and title, and is not counted as `without a disposition`. The
  // listing is the whole of the visibility: an exemption nobody can see is a
  // widened bar waiting to be relied on, so each exempt merge prints on its
  // own line in the same shape the pending list uses. `checkRecord` itself is
  // untouched -- the fixture acceptance still drives it over EVERY merge, and
  // the partition lives here, where the git evidence is.
  const rcByPr = new Map(judged ? prs.map((p) => [p.pr, mergeRecordClass(p.sha)]) : [])
  const recordClass = prs.filter((p) => rcByPr.get(p.pr))
  const ordinary = prs.filter((p) => !rcByPr.get(p.pr))
  const { region, sectionFound } = recordRegionOverTree()
  const all = sectionFound
    ? checkRecord(ordinary, region)
    : [{ severity: 'error', check: 'record', where: DISPOSITION_FILES[0],
         message: `no \`## ${RECORD_SECTION}\` section, so the record has no region to read and every merge in the window would report as undispositioned. Restore the heading, or change RECORD_SECTION with it.` }]
  const applied = judged ? applyKnownBad(all, RECORD_KEY) : { live: [] }
  // Counted and printed apart from the record findings: `all.length` is the
  // undispositioned-merge count and folding a different class into it would
  // make that sentence false.
  const split = DISPOSITION_FILES.flatMap((rel) => {
    const t = read(rel)
    return t ? checkTableSplit(rel, t) : []
  })
  // Only the cap rule runs here. The other eight were driven over these two
  // documents before this was wired and reported four figures, every one a
  // quotation of history inside a disposition row -- the genre these files are
  // made of. The cap rule reported one, and it was true.
  const caps = DISPOSITION_FILES.flatMap((rel) => {
    const t = read(rel)
    return t ? checkCounts(rel, t, { caps: derivations().caps }) : []
  })
  const rendered = DISPOSITION_FILES.flatMap((rel) => {
    const t = read(rel)
    return t ? checkRender(rel, t) : []
  })
  const rCounts = DISPOSITION_FILES.reduce((acc, rel) => {
    const t = read(rel)
    if (!t) return acc
    const s = inspectRender(t)
    acc.tables += s.tables
    acc.rows += s.rows
    acc.lists += s.lists
    acc.items += s.items
    return acc
  }, { tables: 0, rows: 0, lists: 0, items: 0 })
  console.log(!judged ? `RECORD: n/a (${enumerated.why}); ${prs.length} merge(s) read from subjects, not judged` : `RECORD: ${prs.length} merged pull request(s) in ${since}..${mainRef()}; ${all.length} without a disposition in ${DISPOSITION_FILES.join(', ')} or ${ROW_DIR}/`)
  for (const p of recordClass) {
    console.log(`  self-disposing (record-class)  #${p.pr}  ${mergeTitle(p.sha, p.subject).slice(0, 72)}`)
  }
  if (judged) console.log(`RECORD_CLASS: ${recordClass.length} record-class merge(s) self-disposing (record-class), listed above and not counted; ${ordinary.length} merge(s) under the disposition bar`)
  console.log(`TABLES: ${split.length} split table(s) across ${DISPOSITION_FILES.length} disposition document(s)`)
  console.log(`CAPS: ${caps.length} stated cap(s) disagreeing with policy_budgets.json across ${DISPOSITION_FILES.length} disposition document(s)`)
  console.log(`RENDER: ${rCounts.tables} table(s), ${rCounts.rows} row(s), ${rCounts.lists} list(s), ${rCounts.items} item(s) across ${DISPOSITION_FILES.length} disposition document(s)`)
  printFindings([...applied.live, ...split, ...caps, ...rendered])
  if (judged) console.log(`\nKNOWN-BAD: ${applied.suppressed} of ${applied.total} recorded record-class defect(s) still present, in ${applied.occurrences} recorded occurrence(s)`)
  const errors = [...applied.live, ...split, ...caps, ...rendered].filter((f) => f.severity === 'error').length
  console.log(`\nTOTAL: ${errors} error(s) over ${judged ? `${prs.length} merged pull request(s)` : 'the tree alone; no merge was judged'}`)
  process.exit(errors > 0 ? 1 : 0)
}

function cmdStats(since, cacheFile) {
  const enumerated = mergedPRsFromWindow(since, cacheFile)
  const prs = enumerated.prs
  const classes = verdictClasses()
  // BOTH HALVES OF THE GRAMMAR, or nothing: the words the reviewer prompt
  // teaches and the parser the wave acts on (#1472, D13-02). With the parser
  // unreadable every `Fix review:` line would land outside the grammar and this
  // mode would print a histogram of zeroes. That is the opposite-claims shape the
  // fetch guard below exists to refuse. So it withholds, as it does for the
  // words.
  if (!classes || !waveVerdictRe()) {
    console.log(`STATS: could not read the verdict grammar from ${WAVE_SCRIPT}; classifying nothing rather than against a list typed here.`)
    process.exit(0)
  }
  const blocks = blockClasses()
  // The enumeration guard: the loud half first (enumSkipLine), then the failure
  // rides the SAME fetchError channel a window-fetch failure rides. So
  // statsFindings prints its opposite-claims finding ("Printing no histogram
  // rather than a histogram of zeroes") and carries the `could not fetch
  // pull-request bodies and comments` phrase friction_issues.mjs refuses on. The
  // filer, unchanged, then refuses a marked output instead of filing
  // nothing in silence. fetchWindow is skipped entirely. A histogram over a
  // window that could not be enumerated is a partial-window claim, the exact
  // shape fetchWindow's own any-failure abort exists to prevent.
  if (enumerated.why) console.log(enumSkipLine(enumerated.why))
  console.log(gapLine(enumerated))
  const { fetched, fetchError, fromCache } = enumerated.why
    ? { fetched: new Map(), fetchError: enumerated.why, fromCache: false }
    : fetchWindowShared(prs, since, cacheFile)
  console.log(windowCacheLine(cacheFile, [['commit-to-PR map', enumerated.fromCache], ['per-PR reads', fromCache]]))
  console.log(`STATS: ${prs.length} merged pull request(s) in ${since}..${mainRef()}; verdict grammar ${JSON.stringify(classes)}${blocks ? ` over block classes ${JSON.stringify(blocks)}` : ' (VERDICT_CLASSES unreadable)'} read from ${WAVE_SCRIPT}; retries=${ghRetries}`)
  if (!fetchError) {
    const { verdicts, friction, rework, coverage, endpoints, rounds } = statsHistogram(prs, fetched, classes)
    // The coverage line, under `STATS:` and above the tables it describes
    // (#1406, D13-02): the verdict table's denominator is the pull requests
    // that carried a verdict, and until this line existed the mode printed only
    // the window's merge count. So a merge with no verdict read as one more
    // row of a full window rather than as a gap in the table's population.
    console.log(statsCoverageLine(coverage))
    console.log(statsCoverageClassLine(coverage))
    console.log(statsCoverageLaneLine(coverage))
    // ...and the endpoint census beside it (#1471, D13-01): the coverage line
    // says how many merges carried a verdict. This one says which of the two
    // endpoints they arrived on, so a reviews row at zero is read as "none were
    // posted" over a reader that does ask for them.
    console.log(statsEndpointLine(endpoints))
    // ...and the yield under both rules, with the rounds split (#1549).
    console.log(statsRoundsLine({ rounds, coverage }))
    // Both counts in the table, threshold on the left one, because a reader who
    // sees only "4" cannot tell 4 occasions from one body written four times. THE
    // FAMILY ROWS (#1825), additive beside the id rows: one row per
    // declared family present in the window, under the same threshold marker,
    // over BOTH maps (FRICTION_FAMILIES: mutation's siblings are verdict
    // classes, environment's are friction rule ids). A window with no family
    // member prints none, and stays byte-identical to the pre-fold counter.
    const families = { 'verdict class': statsFamilies(verdicts, derivedInput(blocks, passingVerdict())), rework: [], 'friction rule id': statsFamilies(friction) }
    for (const [label, hist] of [['verdict class', verdicts], ['rework', rework], ['friction rule id', friction]]) {
      console.log(`\n${label} (PRs / entries):`)
      const rows = [...hist.entries()].sort((a, b) => b[1].prs.size - a[1].prs.size || b[1].entries - a[1].entries)
      if (!rows.length) console.log('  (none in this window)')
      for (const [k, cell] of rows) {
        const n = cell.prs.size
        console.log(`  ${String(n).padStart(4)} / ${String(cell.entries).padEnd(4)}  ${k}${n >= FRICTION_THRESHOLD ? '   <- at or over threshold' : ''}`)
      }
      for (const fam of families[label]) {
        const n = fam.prs.size
        console.log(`  ${String(n).padStart(4)} / ${String(fam.entries).padEnd(4)}  ${fam.name} (family)${fam.filed.length ? ` (of ${fam.union}; ${fam.filed.join(', ')} ${fam.filed.length === 1 ? 'files its' : 'file their'} own)` : ''}${n >= FRICTION_THRESHOLD ? '   <- at or over threshold' : ''}`)
      }
      // The machine-readable census, tab-separated with the key LAST because
      // one key -- the unlabelled bucket -- carries spaces. The job friction_issues.mjs
      // reads it to re-measure the keys of issues it already filed: the
      // would-open lines alone name only the keys still over the threshold, and
      // a close path needs the count of the ones that are not. The family rows
      // are additive CENSUS rows of their own, kind `verdict family` /
      // `friction family`, keyed `<name> (family)` -- the exact key the family
      // arm's would-open line names. So the close path can re-measure a
      // family issue against the same fold that filed it. The summary counts
      // them.
      for (const [k, cell] of rows) console.log(`CENSUS\t${label}\t${cell.prs.size}\t${cell.entries}\t${k}`)
      for (const fam of families[label]) console.log(`CENSUS\t${label.replace(' class', ' family').replace('rule id', 'family')}\t${fam.prs.size}\t${fam.entries}\t${fam.name} (family)`)
    }
    console.log(`\nCENSUS: ${verdicts.size + rework.size + friction.size + families['verdict class'].length + families['friction rule id'].length} key(s)`)
  }
  const found = statsFindings({ prs, fetched, fetchError, classes, blocks })
  console.log(`\nthreshold: ${FRICTION_THRESHOLD} or more of one key in the window opens "[policy] recurring friction: <key>". Nothing is opened here.`)
  printFindings(found)
  console.log(`\nWOULD OPEN: ${found.filter((f) => f.message.startsWith('would open')).length} issue(s)`)
  process.exit(0)
}

function cmdSunset(since, cacheFile) {
  // #1050's residual 1, taken here rather than left: this line dropped
  // `.why` on the floor, so `--sunset` was the one loop mode that stayed silent
  // on a dead fetch while its two siblings printed the marker. #1050 classed it
  // informational-lane-only and that was defensible then. It stopped being
  // defensible in THIS pull request, which makes `--sunset` refuse a bad ref
  // loudly through `requireSince`. A mode that shouts about an underivable
  // window and says nothing about an unenumerable one teaches the reader that
  // silence here means measured. The marker is `enumSkipLine` unchanged -- the
  // same words on the same lane, not a second vocabulary.
  const enumerated = mergedPRsFromWindow(since, cacheFile)
  const prs = enumerated.prs
  if (enumerated.why) console.log(enumSkipLine(enumerated.why))
  const classes = verdictClasses()
  const { fetched, fetchError, fromCache } = enumerated.why
    ? { fetched: new Map(), fetchError: enumerated.why, fromCache: false }
    : fetchWindowShared(prs, since, cacheFile)
  console.log(windowCacheLine(cacheFile, [['commit-to-PR map', enumerated.fromCache], ['per-PR reads', fromCache]]))
  const friction = fetchError || !classes ? null : statsHistogram(prs, fetched, classes).friction
  const fires = detectorFires(friction)
  const rows = policyFiles().map((f) => ({ file: f, text: read(f) }))
  const found = checkSunset(rows, { friction, fires, today: new Date() })
  console.log(`SUNSET: ${rows.length} policy file(s) over ${since}..${mainRef()}${fetchError ? `; no friction data (${fetchError}), so honour rules are not evaluated` : ''}`)
  // What the zeroes below are a zero OF (#1469, D11-03): the class reads markers
  // a rule declares for itself. So it says which of them the corpus carries
  // before it prints the counts that would otherwise read as a swept clean.
  console.log(sunsetMarkerLine(rows))
  const propose = found.filter((f) => f.propose)
  const held = found.filter((f) => !f.propose)
  console.log(`\nproposed for sunset (${propose.length}) -- this mode changes nothing:`)
  if (!propose.length) console.log('  (none)')
  for (const f of propose) console.log(`  ${f.where}: ${f.message}`)
  console.log(`\nheld (${held.length}):`)
  if (!held.length) console.log('  (none)')
  for (const f of held) console.log(`  ${f.where}: ${f.message}`)
  process.exit(0)
}

function main() {
  const argv = process.argv.slice(2)
  // Before `derivations`: a poster asks one word, and needs none of the corpus.
  if (argv[0] === '--verdict-class') process.exit(cmdVerdictClass(argv[1]))
  const { flags, positional, since, windowCache } = parseArgs(argv)
  const has = (f) => flags.includes(f)
  const derived = derivations()

  if (argv[0] === '--list') return cmdList(), process.exit(0)
  if (argv[0] === '--corpus-filter') return cmdCorpusFilter(), process.exit(0)
  if (argv[0] === '--normalize-friction-keys') return cmdNormalizeKeys(), process.exit(0)
  if (argv[0] === '--rule-binding') return cmdRuleBinding(), process.exit(0)
  if (argv[0] === '--verdict-aliases') return cmdVerdictAliases(), process.exit(0)

  // Exact-string, and --record-known-bad is tested FIRST, so the reseed can
  // never be reached by a typo of --record or the other way round.
  if (has('--record-known-bad') && has('--record')) {
    console.log('--record and --record-known-bad are different modes: the first refuses an undispositioned merge, the second reseeds the ledger. Pass one.')
    process.exit(2)
  }
  if (has('--record')) return cmdRecordDispositions(requireSince(since, '--record'), windowCache)
  if (has('--stats')) return cmdStats(requireSince(since, '--stats'), windowCache)
  if (has('--sunset')) return cmdSunset(requireSince(since, '--sunset'), windowCache)

  const all = policyFiles()
  const files = positional.length ? positional.map((a) => path.relative(ROOT, path.resolve(a))) : all
  const defaultRun = !positional.length

  if (has('--budgets')) return cmdBudgets(files), process.exit(0)
  // `--hooks` takes an OPTIONAL settings path, and `parseArgs` puts a bare value
  // in `positional` -- so the path arrives there, and its absence leaves
  // `cmdHooks` on its own default. Written in the loop branch's shape: that
  // branch renamed main's argument array to `argv` and reads flags through
  // `has()`, so the merge follows the rename rather than reviving `args`.
  if (has('--hooks')) process.exit(cmdHooks(positional[0]))
  if (has('--pr-body')) process.exit(cmdPrBody(argv))

  // The reseed's window is read before the lint, so one that cannot be read
  // refuses at once and writes nothing.
  const reseed = has('--record-known-bad') && since ? mergedPRsFromWindow(requireSince(since, '--record-known-bad')) : null
  if (reseed?.why) {
    console.log(enumSkipLine(reseed.why))
    console.log(`refusing to record: ${KNOWN_BAD_FILE} would store an unread window as a measurement`)
    process.exit(2)
  }

  let findings = []
  for (const f of files) findings.push(...lintFileGuarded(f, derived))
  if (defaultRun) {
    for (const fn of CORPUS_CHECKS) findings.push(...fn(all))
  }

  if (has('--record-known-bad')) {
    // A reseed may also re-measure the record class, but only when it was given
    // a window: `--record-known-bad --since <ref>`. Through
    // `requireSince` like the three loop modes, not around it: this is
    // the fourth consumer of a caller-supplied ref. A reseed that re-measured
    // the record class over a window it could not derive would write `0` into
    // the known-bad file as a MEASUREMENT. `requireSince` only refuses a ref
    // that was given, so the no-window reseed below is unaffected.
    if (reseed) findings.push(...checkRecord(reseed.prs, recordRegionOverTree().region))
    return cmdRecord(findings, { measuredRecord: !!since }), process.exit(0)
  }

  let suppressed = 0
  let occurrences = 0
  let known = 0
  if (defaultRun) {
    const applied = applyKnownBad(findings)
    findings = applied.live
    suppressed = applied.suppressed
    occurrences = applied.occurrences
    known = applied.total
  }
  printFindings(findings)
  const errors = findings.filter((f) => f.severity === 'error').length
  if (defaultRun) console.log(`\nKNOWN-BAD: ${suppressed} of ${known} recorded defect(s) still present, in ${occurrences} recorded occurrence(s)`)
  console.log(`\nTOTAL: ${errors} error(s) across ${files.length} policy file(s)`)
  if (has('--report')) {
    const by = {}
    for (const f of findings) by[f.check] = (by[f.check] || 0) + 1
    console.log('\nby check:', JSON.stringify(by))
    console.log('derivations:', JSON.stringify(derived))
  }
  const rc = defaultRun ? assertAcceptance(derived) : 0
  process.exit(errors > 0 || rc ? 1 : 0)
}

// Exported for `policy_lint_mutants.mjs`, which empties one check at a time and
// demands this acceptance go red. The mutation lane must learn WHICH checks
// exist from production rather than from a list of its own. A second copy of
// either enumeration is the same defect one level up, and a regex over this
// file's source would re-derive it from spelling. `CORPUS_CHECK_NAMES` and
// `LOOP_CHECK_NAMES` are the two enumerations -- the corpus checks and the
// record mode's -- `assertAcceptance` is the thing under test, and
// `derivations` is its only argument. I4
// carry-in (RCA, 2026-09-26): the merged-PR reader, exported so F11.4's
// agreement lane imports it rather than re-parsing this file's source text or
// loading it as a temp module. `resolvePrFromCommit` is the one place either
// merge-commit shape is read, by the API mode's gap recovery and by
// `enumerateMerges`'s offline `subject` mode alike.
export { mergedPRsFromWindow, enumerateMerges, resolvePrFromCommit, rulePaths }

export { CORPUS_CHECK_NAMES, LOOP_CHECK_NAMES, assertAcceptance, derivations, frictionEntries, frictionResolves, AUTOFIX_BOT_COMMITS, figureBlockProblems }

// For policy_lint_mutants.mjs's record-known-bad arm (#2408): the reseed's
// writer, driven with its write captured, because the default run and its
// acceptance never reach it.
export { cmdRecord, KNOWN_BAD_FILE }

// For agreement.mjs's raise-justification concept: the body contract's half.
export { raiseJustification }

// For field_coverage.mjs's budgets arm (class I3), which drives the real
// per-file comparison on a perturbed file rather than a temp copy of this module.
export { checkBudgets, sizes, policyBudgets, CHECKS }

// For tests/entities.py's cited-program arm (#2227): which policy text names a
// program to run is POLICY_GLOBS's question, so the arm asks this module.
export { policyFiles }

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main()
}
