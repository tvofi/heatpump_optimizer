#!/usr/bin/env node
// The filing half of `policy_lint --stats` (#959, option B).
//
// WHAT THIS IS. The stats histogram has always PRINTED what it would open and
// opened nothing -- its own line says so ("Not opened here: a seat measures and
// files, a report does not") -- and the audit's finding (#959) was that the
// report reached nobody: both informational lanes ran under `|| true`, no
// contract obliged a seat to read either, and a class sat over its own
// threshold in silence. The owner's option B (#201 comment 5670207248, item 4)
// makes the cron ACT on exactly one thing: when the histogram prints a
// would-open verdict, the lane files `[policy] recurring friction: <key>`
// itself. The grant is `issues: write` on the one `record` job, owner-approved;
// the informational lanes (`--sunset`, and the histogram's own printing) keep
// their `|| true` and stay informational. This script is the deliberate path,
// and it runs unsuppressed (alongside its fixture-refusal self-test step).
//
// THE TRIGGER TEXT IS THE HISTOGRAM'S OWN LINE, not a re-derivation. This
// script does not recount friction and does not classify verdicts: it parses
// the `would open "[policy] recurring friction: <key>"` lines out of a stats
// output the job has already produced. The classifier -- the verdict grammar
// read from web-fix-wave.js, the threshold of three, and the exclusion that
// withholds the passing verdict from its own row, while the rework that row
// cannot show is counted on its own `head-moved (rework)` row -- stays in
// exactly one place, policy_lint.mjs, and this script cannot fire on a class
// that classifier excluded, because an excluded class prints `not opened:` and
// never `would open "`. The rework row is NOT excluded (it is the rework the
// passing verdict spells), so this lane can and will file on it: that is the
// row's whole purpose, and a window at the threshold opens
// `[policy] recurring friction: head-moved (rework)` like any other. The bare
// `head-moved` key is the verdict-class row, the blocked verdicts a reviewer
// wrote with that class word (#2221).
//
// IDEMPOTENCE IS THE WHOLE SAFETY ARGUMENT. A cron with `issues: write` and no
// memory would file one issue per beat per key, and a flaky API that made the
// search fail open would file one per retry. The control is per window and per
// key: search before creating, scoped to the exact title, and on a hit update
// the existing issue's BODY in place rather than filing again. The body is a
// pure function of the measurement (key, kind, count, threshold, window), so
// two runs of the same window with the same counts produce byte-identical
// bodies and the second run is a no-op -- no create, no edit, no comment. A
// moved measurement within the window (a count that grew) edits an open body
// once; over a CLOSED issue it files only past the count disposed (`decide`).
//
// FAIL CLOSED ON EVERY UNKNOWN. A search that errored, that printed prose, or
// that returned a shape this parser does not recognise is `unknown`, and
// `unknown` refuses: treating it as "no existing issue" is precisely the
// flaky-API double-file this exists to prevent. The same rule closes the
// no-data trap on the input side: a stats output whose fetch failed carries a
// zero that means "no data", not "no friction", and this script refuses it
// rather than filing nothing in silence. A missing `WOULD OPEN:` summary line
// means the file is not a histogram at all, and that refuses too.
//
//   node tools/policy/friction_issues.mjs --stats-file <path> --since <ref>
//   node tools/policy/friction_issues.mjs --stats-file <path> --since <ref> --dry-run
//   node tools/policy/friction_issues.mjs --self-test
//   node tools/policy/friction_issues.mjs --window <iso>   # the weekly window's start, one SHA
//
// --dry-run performs the read-only half against the live repository (the
// search) and prints the decision and the exact body it would file, writing
// nothing. --self-test drives the decisions offline over fixture shapes,
// network-free, the same pattern as push.sh's and gh_comment.py's.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { execFileSync, spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const FRICTION_PREFIX = '[policy] recurring friction: '
// The same two homes the workflows' `if test -f` probes. One constant both
// spawns and is quoted as an issue's derivation command, so the command a
// filed issue carries is a file (#2004, dev/audit/rca/R9-RCA-2004.md).
const STATS_TOOL = fs.existsSync('.claude/workflows/policy_lint.mjs') ? '.claude/workflows/policy_lint.mjs' : 'tools/policy/policy_lint.mjs'
const STATS_RUN = STATS_TOOL

// --- the pure decisions ------------------------------------------------------
// Everything a run decides, decided here so the self-test can drive it without
// a network and the demonstrations can quote it without re-running the lane.

// Parse a `--stats` output into the entries its would-open verdicts name.
//
// REFUSED, not empty, when the output is not evidence: no `WOULD OPEN:`
// summary line means policy_lint did not complete a histogram (an unreadable
// verdict grammar exits before printing one); the fetch-failure marker means
// the API would not answer, and a zero over no data is the opposite claim of a
// zero over no friction -- the distinction the --record fetch guard exists to
// keep and this lane must not lose on its way to a write.
const WOULD_OPEN_RE =
  /would open "\[policy\] recurring friction: (.+?)" -- (.+?) at (\d+) in this window, threshold (\d+)\./
// The per-key census policy_lint prints beside the would-open lines: one
// tab-separated row per key, the key LAST because one key (the unlabelled
// bucket) carries spaces. The would-open lines alone name only the keys still
// AT or over the threshold, so a lane that also has to speak about the keys
// that are not -- the close path below -- reads this instead of recounting.
const CENSUS_RE = /^CENSUS\t([^\t]*)\t(\d+)\t(\d+)\t(.*)$/
const CENSUS_SUMMARY_RE = /^CENSUS: (\d+) key\(s\)$/m
// The threshold is READ, never typed here, for the same reason the classifier
// is not reimplemented: one number, in policy_lint.mjs, printed by the run this
// lane is acting on.
const THRESHOLD_RE = /^threshold: (\d+) or more of one key/m

export function parseHistogram(text) {
  const out = { ok: false, why: '', entries: [], census: new Map(), threshold: null }
  if (!/WOULD OPEN: \d+ issue\(s\)/.test(text)) {
    out.why = 'no WOULD OPEN summary line: this is not a completed stats histogram'
    return out
  }
  if (/could not fetch pull-request bodies and comments/.test(text)) {
    out.why = 'the histogram window could not be fetched: no data is not no friction, and a filing lane must not act on an empty measurement'
    return out
  }
  // Both refusals are the same argument as the one above, one step along: a
  // census that is absent and a census that is empty are opposite claims, and
  // the close path writes on the strength of a key being BELOW threshold --
  // which an absent census would assert about every key at once.
  if (!CENSUS_SUMMARY_RE.test(text)) {
    out.why = 'no CENSUS summary line: this histogram carries no per-key census, so no key can be shown to be below threshold rather than merely unmentioned'
    return out
  }
  const win = /^STATS: (\d+) merged pull request\(s\) in /m.exec(text)
  if (!win) {
    out.why = 'the histogram does not say how many pull requests its window holds, and a window whose size is unknown cannot be shown capable of reaching the threshold'
    return out
  }
  const th = THRESHOLD_RE.exec(text)
  if (!th) {
    out.why = 'the histogram does not print its own threshold, and this lane does not carry a second copy of it'
    return out
  }
  const entries = []
  const census = new Map()
  let censusRows = 0
  for (const line of String(text).split('\n')) {
    const m = line.match(WOULD_OPEN_RE)
    if (m) entries.push({ key: m[1], kind: m[2], count: Number(m[3]), threshold: Number(m[4]), line: line.trim() })
    const c = line.replace(/\r$/, '').match(CENSUS_RE)
    if (c) {
      // One KEY can head rows of two kinds (`harness` is both a verdict class
      // and a friction rule id), so the Map's size is not the row count: the
      // summary's `N key(s)` counts rows. The Map keeps the larger PR count
      // for a shared key, because a lookup that finds the smaller would call
      // a key below threshold that another kind has at or over it.
      censusRows += 1
      const cell = { kind: c[1], prs: Number(c[2]), entries: Number(c[3]) }
      const prior = census.get(c[4])
      if (!prior || cell.prs > prior.prs) census.set(c[4], cell)
    }
  }
  const declared = Number(CENSUS_SUMMARY_RE.exec(text)[1])
  if (censusRows !== declared) {
    out.why = `the census summary declares ${declared} key(s) and ${censusRows} row(s) parsed: a partial census is not a measurement of the keys it is missing`
    return out
  }
  out.ok = true
  out.entries = entries
  out.census = census
  out.threshold = Number(th[1])
  out.windowPrs = Number(win[1])
  return out
}

// --- the weekly window -------------------------------------------------------
// The filer's window is a week, not a release (#4605): releases are cut several
// times a week, so an id that recurs across them reaches the threshold in none.
// The cron fires on Mondays at 07:00 UTC, so weeks counted from there tile, and
// a run that starts hours late measures the same one. The start is one week
// before the latest Monday 07:00 UTC at or before `iso`; null when `iso` is not
// a full date and time with a zone (`Date.parse` rolls February 30 into March).
const WEEK_MS = 7 * 24 * 60 * 60 * 1000
const A_MONDAY_0700 = Date.UTC(1970, 0, 5, 7)
export function weekStart(iso) {
  if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$/.test(iso ?? '')) return null
  const at = Date.parse(iso)
  const day = iso.slice(0, 10)
  if (Number.isNaN(at) || new Date(`${day}T00:00:00Z`).toISOString().slice(0, 10) !== day) return null
  return new Date(A_MONDAY_0700 + (Math.floor((at - A_MONDAY_0700) / WEEK_MS) - 1) * WEEK_MS)
}

function printWindow(iso) {
  const start = weekStart(iso)
  if (!start) {
    console.error('usage: friction_issues.mjs --window <iso>, for example 2026-12-21T07:00:00Z')
    return 2
  }
  const git = (...args) => spawnSync('git', args, { encoding: 'utf8' })
  const ref = git('rev-parse', '--verify', '--quiet', 'origin/main^{commit}').status === 0 ? 'origin/main' : 'HEAD'
  // `--before` includes its own second; a commit made at the start is in the window.
  const last = git('rev-list', '-1', '--first-parent', `--before=${new Date(start - 1000).toISOString()}`, ref)
  const found = last.status === 0 && !last.stdout ? git('rev-list', '--first-parent', '--max-parents=0', ref) : last
  if (found.status !== 0) {
    console.error(`friction_issues.mjs --window: git could not walk ${ref}: ${String(found.stderr).trim()}`)
    return 1
  }
  console.log(found.stdout.trim())
  return 0
}

// --- the close path ----------------------------------------------------------
// The filer creates and edits and never closes, so an issue filed off a window
// that has since moved past it stays open with nothing saying so. This half
// re-measures every open `[policy] recurring friction:` issue on each beat and,
// where the key is below threshold in the CURRENT window, says so once, with
// the measurement. It does not close: CLAUDE.md's "fix it; if you cannot,
// verify it independently; only then file it" makes a disposition a seat's act,
// the issue owes one in the Delivery-status table, and a bot that closed its
// own issues would dispose of them by deleting the question. `issues: write` is
// already the grant the `record` job holds; a comment needs nothing wider.
//
// SILENCE WHERE IT CANNOT SPEAK HONESTLY. Three cases are skipped rather than
// commented on: a key still at or over threshold; a key the current run would
// open (the same thing, said from the other side); and -- the one that is not
// obvious -- a key at or over threshold that the classifier WITHHELD, which is
// the passing verdict and, while the grammar is binary, the whole verdict arm.
// Those issues are open and their keys are not below anything, so "below
// threshold in the current window" would be false about them.
// `normalize` maps an issue's OWN title key to the key the histogram would use
// today. It matters because an issue filed before the keying was fixed carries
// the spelling a seat typed -- #1095 is `gate-scoping`, #1087 is `fixer.md` --
// while the census is keyed on the policy file, so a raw lookup would find
// nothing for them and call every one of them below threshold while the rule
// behind them recurs. It is not a second copy of the normalization: it is
// produced by `policy_lint.mjs --normalize-friction-keys`, which is the same
// `frictionKey` the histogram keys with. An id the map does not carry is used
// as written.
export function belowThreshold({ openIssues, census, wouldOpenKeys, threshold, normalize = new Map() }) {
  const out = []
  for (const row of openIssues) {
    const title = String(row?.title ?? '')
    if (!title.startsWith(FRICTION_PREFIX)) continue
    const key = title.slice(FRICTION_PREFIX.length)
    const canonical = normalize.get(key) ?? key
    if (wouldOpenKeys.has(key) || wouldOpenKeys.has(canonical)) continue
    const cell = census.get(canonical) ?? census.get(key)
    const prs = cell ? cell.prs : 0
    if (prs >= threshold) continue
    out.push({
      number: row.number,
      key,
      canonical,
      prs,
      entries: cell ? cell.entries : 0,
      measured: Boolean(cell),
    })
  }
  return out
}

export function issueKeys(openIssues) {
  return openIssues
    .map((r) => String(r?.title ?? ''))
    .filter((t) => t.startsWith(FRICTION_PREFIX))
    .map((t) => t.slice(FRICTION_PREFIX.length))
}

// The normalizer's answer, checked before it is used: one row per id sent, in
// the `<raw>\t<key>` shape. A short or malformed answer is `unknown` and
// refuses, for the same reason an unanswered search does -- reading a partial
// mapping as "these ids normalize to themselves" would put the whole sweep back
// where it started, and silently.
export function parseNormalization(rc, stdout, sent) {
  if (rc !== 0) return 'unknown'
  const map = new Map()
  for (const line of String(stdout).split('\n')) {
    if (!line.trim()) continue
    const i = line.indexOf('\t')
    if (i < 0) return 'unknown'
    map.set(line.slice(0, i), line.slice(i + 1).replace(/\r$/, ''))
  }
  for (const id of sent) if (!map.has(id)) return 'unknown'
  return map
}

// The idempotence control, and the reason the marker carries the window: one
// comment per issue per WINDOW. The same window re-measured on the next beat
// finds its own marker and writes nothing; a new window (the week turned) is a
// new measurement and earns one new comment. The marker is an HTML comment so
// a reader sees the prose and the parser sees the key.
export function markerFor(key, since) {
  return `<!-- friction-below-threshold key:${key} window:${since}..origin/main -->`
}

export function commentFor(entry, since, threshold, tool = STATS_TOOL) {
  const seen = entry.measured
    ? `${entry.prs} distinct pull request(s) (${entry.entries} entr${entry.entries === 1 ? 'y' : 'ies'} in all)`
    : 'no pull request at all'
  return [
    markerFor(entry.key, since),
    `Re-measured by the governance cron's friction step: this key is BELOW the`,
    `threshold in the current window.`,
    ``,
    `## Measurement`,
    ``,
    `- key: \`${entry.key}\``,
    ...(entry.canonical && entry.canonical !== entry.key
      ? [`- re-measured as: \`${entry.canonical}\` (this issue's title predates the keying fix; the histogram now keys a friction id on the policy file it names, so every spelling of this rule counts here)`]
      : []),
    `- window: \`${since}..origin/main\``,
    `- in this window: ${seen}`,
    `- threshold: ${threshold} or more DISTINCT pull requests in the window`,
    `- derivation command: \`node ${tool} --stats --since ${since}\``,
    ``,
    `## What this is not`,
    ``,
    `This is not a close. The bot files and re-measures; a seat disposes, per`,
    `\`CLAUDE.md\` and \`.claude/rules/delivery-status-tracking.md\`. A key below`,
    `the threshold in one window is not a fixed problem -- the window moves every`,
    `Monday, and the friction may simply be older than it. Close`,
    `this if the underlying friction is dealt with; leave it open if it is not.`,
    ``,
    `One comment per issue per window: the next beat over this same window finds`,
    `this marker and writes nothing.`,
    ``,
  ].join('\n')
}

// `existingComments` is the ARRAY of comment bodies, or the string 'unknown'
// when the read did not answer. Unknown refuses: a comment thread that could
// not be read is exactly the flaky-API repeat this control exists to prevent,
// and the same fail-closed rule the search already follows.
export function decideComment(existingComments, marker) {
  if (existingComments === 'unknown' || !Array.isArray(existingComments)) return 'refuse'
  return existingComments.some((b) => String(b).includes(marker)) ? 'no-op' : 'comment'
}

// Any gh JSON call's three outcomes, decided from the TEXT rather than from an
// absence of error -- push.sh's measured reason: gh exits 0 with empty output
// for `--jq` filters that match nothing, so a filter bug and "no such issue"
// print the same bytes. The parsed JSON value confirms the call answered;
// the string 'unknown' means it did not, and a caller that files on 'unknown'
// is the flaky-API double-file.
export function jsonCall(rc, stdout) {
  if (rc !== 0) return 'unknown'
  try {
    return JSON.parse(String(stdout))
  } catch {
    return 'unknown'
  }
}

// The search's outcome additionally asserts the ARRAY shape `issue list`
// prints; anything else -- prose, a single object -- is `unknown` and refuses.
export function searchOutcome(rc, stdout) {
  const parsed = jsonCall(rc, stdout)
  return Array.isArray(parsed) ? parsed : 'unknown'
}

// The exact-title filter the search's own scoping is checked against: the
// query is issued as `"<title>" in:title`, and GitHub's phrase search can still
// return issues whose titles merely CONTAIN the phrase (a key that is a prefix
// of another key, "blocked" inside "blocked-on-review"), so the create/update
// decision keys on byte equality of the whole title. Among exact matches, OPEN
// sorts before CLOSED, then lowest number -- the same preference `pickNormalized`
// applies -- because a reopen files a fresh OPEN issue beside the disposed
// CLOSED one, the next beat's search returns both with no ordering guarantee,
// and a first-match pick would file a third byte-identical issue every run
// (#1468).
export function pickExact(rows, title) {
  const openRank = (r) => (String(r?.state).toUpperCase() === 'OPEN' ? 0 : 1)
  const sorted = [...rows].sort((a, b) => openRank(a) - openRank(b) || (a?.number ?? 0) - (b?.number ?? 0))
  for (const r of sorted) {
    if (r && typeof r.title === 'string' && r.title === title) {
      return { number: r.number, state: r.state, body: r.body }
    }
  }
  return null
}

// THE FALLBACK, additional to `pickExact` and never a replacement for it: an
// issue whose OWN title key -- exactly as a seat typed it, before #1119's
// keying fix -- normalizes to the key being filed today. `pickExact`'s byte
// equality only ever finds an issue already spelled the way the histogram
// spells things now; #1070 ("ratchet-budgets.md") and #1127
// (".claude/rules/ratchet-budgets.md") both being open, for one rule, is that
// guard doing exactly its job and nothing more -- it is not the guard's job to
// see across a keying change, and this is the lookup that does.
//
// `normalize` is `policy_lint.mjs --normalize-friction-keys`'s answer, the
// SAME `frictionKey` the histogram itself keys with (never a second
// definition), and the caller is responsible for it being complete: an id
// missing from the map here is read as normalizing to itself, which is correct
// only when the map was built from every title this listing carries -- the
// caller's job, not this pure function's.
//
// DETERMINISTIC when more than one existing issue already normalizes to the
// same key -- the #1070/#1127 shape itself, and, measured live while building
// this fix, a THIRD: "gate-scoping" (#1095, open), "gate-scoping.md" (#1093,
// closed) and the canonical ".claude/rules/gate-scoping.md" (no issue yet) all
// name one rule. OPEN issues sort before CLOSED ones -- updating a closed
// issue's body while a live one sits open under a different spelling is not a
// disposer's problem this lookup should manufacture -- and within one state,
// rows are tried lowest-number first regardless of listing order. So a repair
// converges on the earliest-filed OPEN issue, never on whichever one an API
// happened to list first, and never opens a third.
export function pickNormalized(rows, key, normalize) {
  const openRank = (r) => (String(r?.state).toUpperCase() === 'OPEN' ? 0 : 1)
  const sorted = [...rows].sort((a, b) => openRank(a) - openRank(b) || (a?.number ?? 0) - (b?.number ?? 0))
  for (const r of sorted) {
    if (!r || typeof r.title !== 'string' || !r.title.startsWith(FRICTION_PREFIX)) continue
    const rawKey = r.title.slice(FRICTION_PREFIX.length)
    const canonical = normalize.has(rawKey) ? normalize.get(rawKey) : rawKey
    if (canonical === key) return { number: r.number, state: r.state, body: r.body }
  }
  return null
}

// THE COMPOSITION `fileEntries` calls, and the only place it is written: exact
// first, the normalized fallback only when the exact guard found nothing,
// never the reverse. `getNormalizedLookup` is a thunk so the lazy, at-most-
// once-per-run load stays lazy -- called only on the `!exact` branch, exactly
// as `fileEntries` needs it.
//
// Exported so the self-test asserts on THIS function rather than re-composing
// `pickExact` and `pickNormalized` in its own body: round 1 of #1132 did the
// latter (`pickExact(...) ?? pickNormalized(...)` written a second time inside
// `selfTest`), so deleting the real fallback call in `fileEntries` -- the
// production line the PR exists to add -- left the self-test at 84 passed, 0
// failed while the live dry-run reverted to filing a duplicate. Calling this
// function from both places closes that gap: the composition under test and
// the composition `fileEntries` runs are the same object.
export function resolveExisting(rows, title, key, getNormalizedLookup) {
  const exact = pickExact(rows, title)
  if (exact) return exact
  const lookup = getNormalizedLookup()
  return pickNormalized(lookup.rows, key, lookup.normalize)
}

// THE PER-ENTRY PIPELINE `fileEntries` runs, end to end, parameterized by the
// three gh-shaped calls it needs -- never reimplemented by a caller. Round 2
// (#1132) exported `resolveExisting` and drove IT directly, which caught a
// mutation of `resolveExisting`'s own body but not a mutation of the call
// SITE inside `fileEntries` (`resolveExisting(...)` -> `pickExact(...)`,
// #1132's round-1 defect in a narrower form): the self-test never called
// `fileEntries`, so nothing exercised that line. This function IS the body
// `fileEntries` used to carry inline -- search, resolve, read, decide -- so a
// self-test that drives `planEntry` is driving the composition production
// runs, not a reconstruction of it.
export function planEntry(entry, since, { search, getNormalizedLookup, readBody }) {
  const title = titleFor(entry.key)
  const body = bodyFor(entry, since)
  const searched = search(title)
  if (searched.unknown) {
    return { refuse: true, why: `the exact-title search for ${JSON.stringify(title)} did not answer: treating an unanswered search as "no existing issue" is the flaky-API double-file, so nothing is filed` }
  }
  const existing = resolveExisting(searched.rows, title, entry.key, getNormalizedLookup)
  let currentBody = null
  if (existing) {
    const read = readBody(existing.number)
    if (read.unknown) {
      return { refuse: true, why: `issue #${existing.number} carries the exact or normalized title but its body could not be read; filing a second issue beside an unreadable one is the duplicate this exists to prevent` }
    }
    currentBody = read.body
  }
  const action = decide({ existing, currentBody, body })
  if (action === 'refuse') {
    return { refuse: true, why: `issue #${existing.number} exists but its body is unreadable, so the idempotence check cannot compare` }
  }
  // The resolved row is the lowest-numbered closed one, which may be an older
  // window's (#1128 beside #1494 under the fixer.md title). ANY closed
  // exact-title row that disposed this window at no lower a count suffices.
  if (action === 'create' && existing && existing.state !== 'OPEN') {
    for (const r of searched.rows) {
      if (r?.title !== title || r.number === existing.number || r.state === 'OPEN') continue
      const read = readBody(r.number)
      if (read.unknown) return { refuse: true, why: `closed issue #${r.number} carries the exact title but its body could not be read, so whether it disposed this window is unknown` }
      if (decide({ existing: r, currentBody: read.body, body }) === 'no-op') return { refuse: false, action: 'no-op', existing: r, body, title }
    }
  }
  return { refuse: false, action, existing, body, title }
}

// The issue body: a PURE function of the measurement. No timestamp, no run id,
// no ref -- anything that moves between two runs of one window would make the
// idempotence check edit on every beat. The count and the window move only when
// the measurement itself moved, which is exactly when an update is owed. What
// a disposer needs is in here by contract: the histogram line that fired, the
// window, and the command that re-derives it.
export function bodyFor(entry, since) {
  return [
    `Filed by the governance cron's friction-filing step (the \`record\` job,`,
    `governance.yml): the stats histogram printed a would-open verdict for this`,
    `key over its window and the lane files what its own classifier named`,
    `(#959, option B; owner approval #201 comment 5670207248, item 4). The bot`,
    `is scoped to the key it measured -- it files this issue and updates it in`,
    `place; it never disposes, never reassigns, never closes.`,
    ``,
    `## Measurement`,
    ``,
    `- histogram line: \`${entry.line}\``,
    `- window: \`${since}..origin/main\``,
    `- rule: ${entry.threshold} or more of one key in the window opens one issue per key per window (idempotent: search before create, update in place, never a duplicate)`,
    `- derivation command: \`node ${STATS_TOOL} --stats --since ${since}\``,
    `- what the count is a property of: the keying rule in \`${STATS_TOOL}\` and the merged bodies already in the window, both fixed when this ran. A change to what FUTURE pull request bodies may contain does not move it. A disposition names which of the two it changes, or refutes the count.`,
    ``,
    `Re-derivable at any time with the command above; the body is refreshed in`,
    `place when the count moves within the window.`,
    ``,
    `## Disposition`,
    ``,
    `A seat disposes this issue; a bot cannot act on it. It enters the`,
    `Delivery-status table and owes a disposition per`,
    `\`.claude/rules/delivery-status-tracking.md\`. The friction key names the`,
    `${entry.kind} the window measured -- that is the subject to dispose.`,
    ``,
  ].join('\n')
}

export function titleFor(key) {
  return FRICTION_PREFIX + key
}

// create / edit / no-op, decided before anything is written so --dry-run and
// the self-test drive the same decision the live run acts on. `refuse` is the
// only other answer: an existing issue whose body cannot be read is not an
// excuse to file a second one. A key whose issue a seat disposed by closing it
// must be able to reopen, so a recurrence files a fresh open issue rather than
// refreshing a dead one (#1468) -- but only a RECURRENCE. The window's count is
// fixed by bodies already merged, so no disposition can move it, and treating
// every closed issue as absent re-filed #1498 and #1494 as #1501 and #1502 on
// the next push, over the same three pull requests each. A closed issue whose
// body carries this window at a count no lower than this one's is the window's
// one issue, disposed: nothing is filed until the count grows or the week turns
// the window. A body naming neither proves nothing was disposed, and files.
const MEASURED_RE = /^- histogram line: `.* at (\d+) in this window, threshold \d+\.[\s\S]*^- window: `([^`]+)`$/m
function disposedHere(closedBody, body) {
  const was = MEASURED_RE.exec(String(closedBody ?? ''))
  const now = MEASURED_RE.exec(body)
  return Boolean(was && now && was[2] === now[2] && Number(now[1]) <= Number(was[1]))
}

export function decide({ existing, currentBody, body }) {
  if (!existing) return 'create'
  if (existing.state !== 'OPEN') return disposedHere(currentBody, body) ? 'no-op' : 'create'
  if (currentBody == null) return 'refuse'
  return currentBody === body ? 'no-op' : 'edit'
}

// --- the gh layer ------------------------------------------------------------
// Thin on purpose: every decision above it is driven offline by the self-test,
// and everything below it is demonstrated end to end on the pull request that
// lands this file, twice, in one window.

function gh(args, { input } = {}) {
  const res = spawnSync('gh', args, {
    encoding: 'utf8',
    input: input ?? undefined,
    maxBuffer: 32 * 1024 * 1024,
  })
  return { rc: res.status, stdout: String(res.stdout ?? ''), stderr: String(res.stderr ?? '') }
}

function searchIssue(title) {
  const res = gh([
    'issue', 'list',
    '--state', 'all',
    '--search', `"${title}" in:title`,
    '--json', 'number,title,state',
    '--limit', '30',
  ])
  return { res, rows: searchOutcome(res.rc, res.stdout) }
}

function listOpenFrictionIssues() {
  const res = gh([
    'issue', 'list',
    '--state', 'open',
    '--search', `"${FRICTION_PREFIX}" in:title`,
    '--json', 'number,title',
    '--limit', '100',
  ])
  return { res, rows: searchOutcome(res.rc, res.stdout) }
}

// Every `[policy] recurring friction:` issue regardless of state, for the
// normalized fallback lookup below -- `state: all`, the same scope
// `pickExact`'s per-entry search already used, so the fallback can never see
// an issue the exact guard could not also have matched had it carried the
// canonical spelling.
function listAllFrictionIssues() {
  const res = gh([
    'issue', 'list',
    '--state', 'all',
    '--search', `"${FRICTION_PREFIX}" in:title`,
    '--json', 'number,title,state',
    '--limit', '100',
  ])
  return { res, rows: searchOutcome(res.rc, res.stdout) }
}

// Loaded lazily, at most once per run, and only when `pickExact` found nothing
// -- most keys resolve on the exact guard alone and never touch this. Fetches
// every friction issue and the SAME normalization `policy_lint.mjs` keys the
// histogram with, so `pickNormalized` can compare like with like.
//
// FAIL CLOSED, exactly as `sweepBelowThreshold`'s identical call already does:
// a listing that did not answer, or a normalization that did not answer for
// every id sent, dies rather than returning an empty map. Falling through
// there would read "the mapping is unavailable" as "no existing issue exists
// under any other spelling" -- the double-file this fallback exists to
// prevent, reintroduced one level down.
function loadNormalizedLookup() {
  const { res, rows } = listAllFrictionIssues()
  if (rows === 'unknown') {
    die(`the ${JSON.stringify(FRICTION_PREFIX)} issue listing did not answer (gh exit ${res.rc}, <<${res.stdout.slice(0, 120)}>> <<${res.stderr.slice(0, 120)}>>): without it the normalized-key fallback cannot rule out an existing issue filed under an older spelling, and filing on an unanswered listing is exactly the double-file this exists to prevent`)
  }
  const rawKeys = [...new Set(issueKeys(rows))]
  let normalize = new Map()
  if (rawKeys.length) {
    const n = spawnSync('node', [STATS_RUN, '--normalize-friction-keys'], {
      encoding: 'utf8',
      input: `${rawKeys.join('\n')}\n`,
      maxBuffer: 8 * 1024 * 1024,
    })
    normalize = parseNormalization(n.status, String(n.stdout ?? ''), rawKeys)
    if (normalize === 'unknown') {
      die(`${STATS_TOOL} --normalize-friction-keys did not answer for all ${rawKeys.length} existing friction-issue key(s) (exit ${n.status}): without the complete mapping an issue filed under an older spelling is invisible to the normalized fallback, and creating beside it is the duplicate this exists to prevent`)
    }
  }
  return { rows, normalize }
}

function commentBodies(number) {
  const res = gh(['issue', 'view', String(number), '--json', 'comments'])
  const parsed = jsonCall(res.rc, res.stdout)
  if (parsed === 'unknown' || !Array.isArray(parsed?.comments)) return 'unknown'
  return parsed.comments.map((c) => String(c?.body ?? ''))
}

function die(why) {
  console.error(`FRICTION FILED: nothing -- refusing: ${why}`)
  process.exit(1)
}

// --- the run -----------------------------------------------------------------

function run(args) {
  const statsFile = valueOf(args, '--stats-file')
  const since = valueOf(args, '--since')
  const dryRun = args.includes('--dry-run')
  if (!statsFile || !since) {
    console.error('usage: friction_issues.mjs --stats-file <path> --since <ref> [--dry-run]')
    process.exit(2)
  }
  let text
  try {
    text = fs.readFileSync(statsFile, 'utf8')
  } catch (e) {
    die(`the stats output is unreadable (${String(e.message).slice(0, 120)}) -- a filing step with no histogram files nothing in silence`)
  }
  const parsed = parseHistogram(text)
  if (!parsed.ok) die(`${parsed.why} (stats output: ${statsFile})`)
  if (!parsed.entries.length) {
    console.log(`FRICTION: histogram names no key at or over threshold in ${since}..origin/main; filing nothing`)
  } else {
    fileEntries(parsed, since, dryRun)
  }
  sweepBelowThreshold(parsed, since, dryRun)
}

function fileEntries(parsed, since, dryRun) {
  console.log(`FRICTION: histogram names ${parsed.entries.length} key(s) at or over threshold in ${since}..origin/main`)
  // Lazy and at most once per run: most keys resolve on `pickExact` alone, and
  // the fallback's own listing and normalization call are fetched only when
  // an entry actually needs them.
  let normalizedLookup = null
  const getNormalizedLookup = () => (normalizedLookup ??= loadNormalizedLookup())
  for (const entry of parsed.entries) {
    // `planEntry` IS the composition -- search, resolve (exact then the
    // normalized fallback), read, decide -- wired here to the real gh calls.
    // No decision is made in this loop; it only executes what `planEntry`
    // returned, which is what makes the self-test's direct call to
    // `planEntry` a test of what this loop actually runs.
    const plan = planEntry(entry, since, {
      search: (title) => {
        const { res, rows } = searchIssue(title)
        return rows === 'unknown'
          ? { unknown: true, res }
          : { unknown: false, rows }
      },
      getNormalizedLookup,
      readBody: (number) => {
        const view = gh(['issue', 'view', String(number), '--json', 'body'])
        const parsedView = jsonCall(view.rc, view.stdout)
        return (parsedView === 'unknown' || typeof parsedView?.body !== 'string')
          ? { unknown: true }
          : { unknown: false, body: parsedView.body }
      },
    })
    if (plan.refuse) die(plan.why)
    const { action, existing, body, title } = plan
    if (dryRun) {
      console.log(`DRY-RUN ${action === 'create' ? `would file` : action === 'edit' ? `would update` : 'no-op, already current'}: ${JSON.stringify(title)}${existing ? ` (#${existing.number}, ${existing.state})` : ''} -- ${entry.kind} at ${entry.count}`)
      if (action !== 'no-op') console.log(body)
      continue
    }
    if (action === 'create') {
      const file = writeTemp(body)
      const res = gh(['issue', 'create', '--title', title, '--body-file', file])
      if (res.rc !== 0) die(`gh issue create refused ${JSON.stringify(title)} (gh exit ${res.rc}, <<${res.stderr.slice(0, 200)}>>) -- the lane reddens rather than retries, so no beat can double-file`)
      console.log(`FILED: ${JSON.stringify(title)} -- ${res.stdout.trim()}`)
    } else if (action === 'edit') {
      const file = writeTemp(body)
      const res = gh(['issue', 'edit', String(existing.number), '--body-file', file])
      if (res.rc !== 0) die(`gh issue edit refused #${existing.number} (gh exit ${res.rc}, <<${res.stderr.slice(0, 200)}>>)`)
      console.log(`UPDATED: #${existing.number} ${JSON.stringify(title)} -- ${entry.kind} at ${entry.count} in this window (one issue per key per window; the body, not a duplicate)`)
    } else if (existing.state !== 'OPEN') {
      console.log(`DISPOSED: #${existing.number} ${JSON.stringify(title)} was closed carrying this window at no lower a count (${entry.kind} at ${entry.count}); no write made`)
    } else {
      console.log(`CURRENT: #${existing.number} ${JSON.stringify(title)} already carries this measurement (${entry.kind} at ${entry.count}); no write made`)
    }
  }
}

function sweepBelowThreshold(parsed, since, dryRun) {
  const { res, rows } = listOpenFrictionIssues()
  if (rows === 'unknown') {
    die(`the open-issue listing for ${JSON.stringify(FRICTION_PREFIX)} did not answer (gh exit ${res.rc}, <<${res.stdout.slice(0, 120)}>> <<${res.stderr.slice(0, 120)}>>): a listing that did not answer is not an empty listing, and re-measuring nothing in silence is the failure this sweep exists to end`)
  }
  // A window holding fewer pull requests than the threshold cannot put ANY key
  // at the threshold, so "below threshold" measured there is a statement about
  // the window's size and not about the friction. It is the same opposite-claims
  // rule the fetch guard makes one step up: a zero over a window incapable of
  // reaching the threshold and a zero over a window that reached it and fell
  // back are different claims, and only the second is worth a comment.
  if (parsed.windowPrs < parsed.threshold) {
    console.log(`FRICTION SWEEP: not run -- ${since}..origin/main holds ${parsed.windowPrs} merged pull request(s), fewer than the threshold of ${parsed.threshold}, so no key in it could have reached the threshold and "below threshold" here would measure the window rather than the friction`)
    return
  }
  const wouldOpenKeys = new Set(parsed.entries.map((e) => e.key))
  const sent = issueKeys(rows)
  let normalize = new Map()
  if (sent.length) {
    const n = spawnSync('node', [STATS_RUN, '--normalize-friction-keys'], {
      encoding: 'utf8',
      input: `${sent.join('\n')}\n`,
      maxBuffer: 8 * 1024 * 1024,
    })
    normalize = parseNormalization(n.status, String(n.stdout ?? ''), sent)
    if (normalize === 'unknown') {
      die(`${STATS_TOOL} --normalize-friction-keys did not answer for all ${sent.length} open issue key(s) (exit ${n.status}): without the mapping an issue filed under an older spelling reads as a key the window never saw, which is exactly the false "below threshold" this sweep must not post`)
    }
  }
  const below = belowThreshold({ openIssues: rows, census: parsed.census, wouldOpenKeys, threshold: parsed.threshold, normalize })
  console.log(`FRICTION SWEEP: ${rows.length} open ${JSON.stringify(FRICTION_PREFIX)} issue(s); ${below.length} below threshold ${parsed.threshold} in ${since}..origin/main`)
  for (const entry of below) {
    const marker = markerFor(entry.key, since)
    // Read even under --dry-run: the read-only half runs against the live
    // repository there by design, and a dry run that skipped it would report
    // `would comment` for an issue the live run would leave alone.
    const bodies = commentBodies(entry.number)
    const action = decideComment(bodies, marker)
    if (action === 'refuse') {
      die(`the comment thread of #${entry.number} could not be read, so the one-comment-per-window control cannot be evaluated; commenting anyway is the repeat this control exists to prevent`)
    }
    if (action === 'no-op') {
      console.log(`SWEEP CURRENT: #${entry.number} (${entry.key}) already carries this window's below-threshold comment; no write made`)
      continue
    }
    const body = commentFor(entry, since, parsed.threshold)
    if (dryRun) {
      console.log(`DRY-RUN would comment on #${entry.number} (${entry.key}): ${entry.prs} distinct PR(s) in this window`)
      console.log(body)
      continue
    }
    const out = gh(['issue', 'comment', String(entry.number), '--body-file', writeTemp(body)])
    if (out.rc !== 0) die(`gh issue comment refused #${entry.number} (gh exit ${out.rc}, <<${out.stderr.slice(0, 200)}>>)`)
    console.log(`SWEPT: #${entry.number} (${entry.key}) -- ${entry.prs} distinct PR(s), below threshold ${parsed.threshold}; a seat closes it, not this lane. ${out.stdout.trim()}`)
  }
}

function valueOf(args, flag) {
  const i = args.indexOf(flag)
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null
}

function writeTemp(body) {
  const fsync = fs.openSync(`${process.env.RUNNER_TEMP ?? '/tmp'}/friction-issue-body.md`, 'w')
  fs.writeSync(fsync, body)
  fs.closeSync(fsync)
  return `${process.env.RUNNER_TEMP ?? '/tmp'}/friction-issue-body.md`
}

// --- the self-test -----------------------------------------------------------
// Offline, network-free, over the OBSERVED shapes: the finding line
// policy_lint prints, the search listings gh prints, and the refusals each
// malformed input owes. Every refusal sits beside the healthy input it must
// NOT refuse, because a classifier that answers `refuse` to everything
// satisfies the refusal assertions alone (push.sh's pairing rule).
export function selfTest() {
  let pass = 0
  let fail = 0
  const st = (got, want, what) => {
    if (got === want) { pass += 1; console.log(`  ok   ${what}`) }
    else { fail += 1; console.log(`  FAIL ${what} (got ${JSON.stringify(got)}, wanted ${JSON.stringify(want)})`) }
  }

  // Fixture trigger line (prefix matching printFindings' would-open format): two leading spaces,
  // severity padded to 7, the [stats] check tag, the (window) where.
  const LINE = (key, kind, n) =>
    `  INFO    [stats] (window): would open "[policy] recurring friction: ${key}" -- ${kind} at ${n} in this window, threshold 3. Not opened here: a seat measures and files, a report does not.`
  // Everything policy_lint prints that this lane reads: the would-open lines,
  // the per-key census, its summary, and the threshold line. A histogram
  // missing any of them is refused, and each refusal below sits beside the
  // healthy input it must not refuse.
  const CENSUS = (rows) =>
    `${rows.map(([kind, prs, ent, key]) => `CENSUS\t${kind}\t${prs}\t${ent}\t${key}`).join('\n')}\nCENSUS: ${rows.length} key(s)`
  const THRESHOLD_LINE = '\nthreshold: 3 or more of one key in the window opens "[policy] recurring friction: <key>". Nothing is opened here.'
  // Mirrors the prefix of cmdStats' own line (omitting trailing `; retries=N`), including the block-class half of the grammar
  // it prints (#1240): the lane reads only the PR count out of it, but a
  // fixture that drifted from what policy_lint prints would pin nothing about
  // the real output.
  const WINDOW_LINE = (w) => `STATS: ${w} merged pull request(s) in v9.9.9..origin/main; verdict grammar ["blocked","merge"] over block classes ["conflict","harness","head-moved","mutation-vacuous","null-control","other","preflight-mismatch","root-cause-unanswered","version"] read from .claude/workflows/web-fix-wave.js`
  const STATS_OK = (n, rows = [['verdict class', 3, 4, 'blocked']], w = 12) =>
    `\n${WINDOW_LINE(w)}\n${CENSUS(rows)}${THRESHOLD_LINE}\nWOULD OPEN: ${n} issue(s)`

  // The healthy histogram: entries parsed, key and kind and count intact.
  const good = parseHistogram(`${LINE('blocked', 'verdict class', 4)}\n${STATS_OK(1)}`)
  st(good.ok, true, 'a completed histogram with one would-open line parses')
  st(good.entries.length, 1, 'and yields exactly one entry')
  st(good.entries[0].key, 'blocked', 'the friction key is read out of the quoted title')
  st(good.entries[0].kind, 'verdict class', 'the kind (which histogram counted it) is kept for the disposer')
  st(good.entries[0].count, 4, 'the count is kept so the body can carry it')

  // The merge-is-not-rework exclusion, respected WITHOUT reimplementing it:
  // the passing verdict prints `not opened:`, and that line is not a trigger.
  // The line below is policy_lint's own, verbatim, so the fixture cannot drift
  // from the text this lane classifies against (#1405 moved its tail).
  const excluded = parseHistogram(
    `  INFO    [stats] (window): not opened: verdict class "merge" at 9 pull request(s) is the passing verdict .claude/workflows/web-fix-wave.js requires before a merge, so this row counts rework nowhere -- a merge verdict re-verifying a head that moved after a \`merge\` is counted on the "head-moved (rework)" row, and a repair after a block is on the STATS ROUNDS line. Friction is rework.\n${STATS_OK(0)}`)
  st(excluded.ok && excluded.entries.length, 0,
    'a passing-verdict line over threshold is NOT a trigger (the exclusion lives in policy_lint and this parser only reads `would open`)')

  // Under threshold lines never exist (the histogram only prints over-threshold
  // findings), but a would-open line is parsed only in its full shape: a
  // truncated line is not half-filed.
  const truncated = parseHistogram(`  INFO    [stats] (window): would open "[policy] recurring friction: blocked" -- verdict cla\n${STATS_OK(0)}`)
  st(truncated.ok && truncated.entries.length, 0, 'a truncated would-open line matches nothing rather than something')

  // The refusals, each beside the healthy input it must not refuse.
  const noSummary = parseHistogram(LINE('blocked', 'verdict class', 4))
  st(noSummary.ok, false, 'a stats output with no WOULD OPEN summary line is refused (not a completed histogram)')
  st(noSummary.ok || /not a completed stats histogram/.test(noSummary.why), true, 'and the refusal says why')
  const flaky = parseHistogram(`  INFO    [stats] (github api): could not fetch pull-request bodies and comments: HTTP 502. Printing no histogram rather than a histogram of zeroes.\n${STATS_OK(0)}`)
  st(flaky.ok, false, 'a histogram whose window could NOT be fetched is refused: no data is not no friction')
  st(parseHistogram(LINE('blocked', 'verdict class', 4) + STATS_OK(1)).ok, true,
    'null control: the same line WITH its summary parses (the refusals above fired on the missing evidence, not on the line)')

  // The search's three outcomes, from the listing TEXT.
  st(Array.isArray(searchOutcome(0, '[]')), true, "gh's empty listing is a POSITIVE statement that no issue carries the title")
  st(searchOutcome(0, '[]')?.length, 0, 'and it is empty: no row to pick')
  st(Array.isArray(searchOutcome(0, '[{"number":31,"title":"[policy] recurring friction: blocked","state":"OPEN"}]')), true,
    'a listing naming the issue parses into rows')
  st(searchOutcome(1, ''), 'unknown', 'a search that FAILED is unknown, never none -- fail-open here is the double-file')
  st(searchOutcome(0, 'GraphQL: Could not resolve to a Repository'), 'unknown',
    'prose on stdout is not a listing')
  st(searchOutcome(0, '{"number":31}'), 'unknown', 'a non-array JSON object is unknown for a listing')

  // The body read's outcome: `gh issue view --json body` prints one OBJECT.
  st(typeof jsonCall(0, '{"body":"x"}')?.body, 'string', "the body read parses gh issue view's single object")
  st(jsonCall(1, ''), 'unknown', 'a body read that failed is unknown (the run refuses on it, never files beside it)')
  st(typeof jsonCall(0, '[]')?.body, 'undefined', 'an array where the object was expected carries no body -- the run\'s typeof guard refuses it')

  // The exact-title filter: phrase search can return containers, the decision
  // keys on byte equality of the whole title.
  const rows = [
    { number: 40, title: '[policy] recurring friction: blocked-on-review', state: 'OPEN' },
    { number: 41, title: '[policy] recurring friction: blocked', state: 'OPEN' },
  ]
  st(pickExact(rows, '[policy] recurring friction: blocked')?.number, 41,
    'the exact title is picked out of a listing whose other row merely contains the phrase')
  st(pickExact(rows, '[policy] recurring friction: zz-absent'), null,
    'a title no row carries exactly answers null (null control on the pick)')
  st(pickExact(rows, '[policy] recurring friction: blocked-on-review')?.number, 40,
    'the longer key picks its own row -- one issue per KEY, keys not prefixes')
  // The closed-first sibling, the same OPEN-before-CLOSED preference
  // `pickNormalized` sorts by (#1468): a CLOSED issue listed BEFORE an OPEN one
  // with the same exact title must still pick the OPEN one, never by listing
  // order. The live trigger (#1128, CLOSED) makes this load-bearing -- after
  // the reopen files a fresh OPEN issue, the next beat's search returns both
  // with equal score, and a first-match pick would file a third byte-identical
  // issue every run.
  const CLOSEDFIRST = [
    { number: 1128, title: '[policy] recurring friction: tools/audit/briefs/fixer.md', state: 'CLOSED' },
    { number: 1190, title: '[policy] recurring friction: tools/audit/briefs/fixer.md', state: 'OPEN' },
  ]
  st(pickExact(CLOSEDFIRST, '[policy] recurring friction: tools/audit/briefs/fixer.md')?.number, 1190,
    'a CLOSED exact-title sibling listed first is passed over for the OPEN one: OPEN before CLOSED, never by listing order')

  // --- the normalized filing lookup (regression: #1070/#1127, #1087/#1128) ---
  // The exact-title guard alone is byte equality and cannot see an issue filed
  // under an OLDER key spelling -- that is the live defect, verified at
  // c9938ad: #1070 "ratchet-budgets.md" and #1127
  // ".claude/rules/ratchet-budgets.md" both normalize to the same canonical
  // key and both are open. This drives `resolveExisting` -- the exact function
  // `fileEntries` calls, not a second composition written here (#1132 round 1)
  // -- over the same shape a live filing run acts on: an open issue under an
  // older spelling, and the histogram emitting today's canonical spelling.
  const OLDSPELL = [{ number: 1070, title: '[policy] recurring friction: ratchet-budgets.md', state: 'OPEN' }]
  const RBNORM = new Map([['ratchet-budgets.md', '.claude/rules/ratchet-budgets.md']])
  const canonicalTitle = titleFor('.claude/rules/ratchet-budgets.md')
  st(pickExact(OLDSPELL, canonicalTitle), null,
    'the exact-title guard alone does not see an older-spelling issue -- this is the defect: a byte-exact search misses it')
  const resolved = resolveExisting(OLDSPELL, canonicalTitle, '.claude/rules/ratchet-budgets.md',
    () => ({ rows: OLDSPELL, normalize: RBNORM }))
  st(resolved?.number, 1070,
    'resolveExisting -- the composition fileEntries calls -- finds the older-spelling issue through the normalized fallback')
  st(decide({ existing: resolved, currentBody: 'stale', body: 'new' }), 'edit',
    'so the filing DECISION updates the existing issue in place rather than creating a duplicate')

  // Deterministic among more than one matching spelling -- the pre-existing
  // #1070/#1127 duplicate is exactly this shape. Picking the lowest issue
  // number first means a repair run converges on ONE issue, not a third.
  const BOTHSPELL = [
    { number: 1127, title: '[policy] recurring friction: .claude/rules/ratchet-budgets.md', state: 'OPEN' },
    { number: 1070, title: '[policy] recurring friction: ratchet-budgets.md', state: 'OPEN' },
  ]
  st(pickNormalized(BOTHSPELL, '.claude/rules/ratchet-budgets.md', RBNORM)?.number, 1070,
    'when more than one open issue already normalizes to the same key, the fallback picks the earliest-filed one deterministically, by number, never by listing order')

  // OPEN outranks CLOSED, ahead of the number tie-break -- measured live while
  // building this fix: "gate-scoping" (#1095, OPEN), "gate-scoping.md"
  // (#1093, CLOSED) both normalize to `.claude/rules/gate-scoping.md`, and
  // #1093 is the LOWER number. Without this, the fallback would pick the
  // closed issue by number alone and the bot would write into a dead issue
  // while a live one on the same key sat untouched.
  const GSNORM = new Map([['gate-scoping', '.claude/rules/gate-scoping.md'], ['gate-scoping.md', '.claude/rules/gate-scoping.md']])
  const OPENVCLOSED = [
    { number: 1093, title: '[policy] recurring friction: gate-scoping.md', state: 'CLOSED' },
    { number: 1095, title: '[policy] recurring friction: gate-scoping', state: 'OPEN' },
  ]
  st(pickNormalized(OPENVCLOSED, '.claude/rules/gate-scoping.md', GSNORM)?.number, 1095,
    'the open issue is picked over the closed one even though the closed one has the lower number')

  // An issue whose title is ALREADY the canonical spelling is found the same
  // way, through the identity fallback (`normalize.get(rawKey) ?? rawKey`),
  // with no normalize entry needed for it at all.
  st(pickNormalized(
    [{ number: 1127, title: '[policy] recurring friction: .claude/rules/ratchet-budgets.md', state: 'OPEN' }],
    '.claude/rules/ratchet-budgets.md', new Map())?.number, 1127,
    'an issue already titled with the canonical key is found by the fallback with an empty normalize map (identity)')

  // NULL CONTROL: a genuinely new key with no existing issue under any
  // spelling must still CREATE -- the fallback must not manufacture a match.
  const newTitle = titleFor('.claude/rules/totally-new-rule.md')
  st(pickExact(OLDSPELL, newTitle), null, 'null control: the exact guard finds nothing for an unrelated key')
  const resolvedNew = resolveExisting(OLDSPELL, newTitle, '.claude/rules/totally-new-rule.md',
    () => ({ rows: OLDSPELL, normalize: RBNORM }))
  st(resolvedNew, null,
    'null control: resolveExisting also finds nothing for a key no existing issue names under any spelling')
  st(decide({ existing: resolvedNew, currentBody: null, body: 'new' }),
    'create', 'so a genuinely new key still creates, exactly as before the fallback existed')

  // --- planEntry: the composition `fileEntries` actually calls, driven end
  // to end (round 2 review, comment 5725767161). `resolveExisting` above is
  // tested directly and its own body is pinned, but round 2's committed
  // suite never called `fileEntries` or anything that calls it, so mutating
  // the CALL SITE inside `fileEntries` (`resolveExisting(...)` ->
  // `pickExact(...)`) left the suite green while a live dry-run still filed
  // a duplicate. These tests call `planEntry` itself -- the function that
  // call site lives in -- with fake `search`/`readBody`/`getNormalizedLookup`
  // functions, never reconstructing resolve-then-decide in their own body.
  const RBENTRY = { key: '.claude/rules/ratchet-budgets.md', kind: 'friction rule id', count: 5, threshold: 3, line: 'x' }
  const fakeSearchMiss = (title) => ({ unknown: false, rows: [] })
  const fakeLookupOld = () => ({ rows: OLDSPELL, normalize: RBNORM })
  const planOld = planEntry(RBENTRY, 'v9.9.9', {
    search: fakeSearchMiss,
    getNormalizedLookup: fakeLookupOld,
    readBody: (number) => ({ unknown: false, body: 'stale' }),
  })
  st(planOld.refuse, false, 'planEntry does not refuse when the fallback resolves an existing issue')
  st(planOld.existing?.number, 1070,
    'planEntry -- the function fileEntries calls per entry -- resolves the older-spelling issue through the fallback, exactly as a live run would')
  st(planOld.action, 'edit',
    'so the actual per-entry pipeline updates the existing issue in place rather than creating a duplicate (this fails if the resolveExisting(...) call inside planEntry is replaced by pickExact(...) alone)')

  // NULL CONTROL on planEntry: a genuinely new key, same fake wiring, must
  // still create -- the fallback inside planEntry must not manufacture a hit.
  const NEWENTRY = { key: '.claude/rules/totally-new-rule.md', kind: 'friction rule id', count: 5, threshold: 3, line: 'x' }
  const planNew = planEntry(NEWENTRY, 'v9.9.9', {
    search: fakeSearchMiss,
    getNormalizedLookup: fakeLookupOld,
    readBody: (number) => ({ unknown: false, body: 'stale' }),
  })
  st(planNew.existing, null, 'null control: planEntry finds no existing issue for an unrelated key')
  st(planNew.action, 'create', 'null control: planEntry still creates for a genuinely new key')

  // planEntry refuses (never files) when the search itself did not answer,
  // and when an existing issue's body could not be read -- the same
  // fail-closed rule `resolveExisting`'s caller owes, now checked at the
  // function fileEntries actually runs.
  const planSearchDown = planEntry(RBENTRY, 'v9.9.9', {
    search: (title) => ({ unknown: true }),
    getNormalizedLookup: fakeLookupOld,
    readBody: (number) => ({ unknown: false, body: 'stale' }),
  })
  st(planSearchDown.refuse, true, 'planEntry refuses when the exact-title search did not answer, rather than treating it as "no existing issue"')
  const planBodyDown = planEntry(RBENTRY, 'v9.9.9', {
    search: fakeSearchMiss,
    getNormalizedLookup: fakeLookupOld,
    readBody: (number) => ({ unknown: true }),
  })
  st(planBodyDown.refuse, true, 'planEntry refuses when an existing issue was resolved but its body could not be read')

  // The decision matrix.
  const body = bodyFor({ key: 'blocked', kind: 'verdict class', count: 4, threshold: 3, line: LINE('blocked', 'verdict class', 4).trim() }, 'v9.9.9')
  st(decide({ existing: null, currentBody: null, body }), 'create', 'no existing issue: file')
  st(decide({ existing: { number: 41, state: 'OPEN' }, currentBody: body, body }), 'no-op', 'an existing issue already carrying this exact measurement: NO write')
  st(decide({ existing: { number: 41, state: 'OPEN' }, currentBody: body + 'x', body }), 'edit', 'a measurement that moved within the window: edit the one issue in place')
  st(decide({ existing: { number: 41, state: 'OPEN' }, currentBody: null, body }), 'refuse', 'an existing issue whose body cannot be read: refuse, never a second file')
  const CLOSED = { number: 41, state: 'CLOSED' }
  const at = (n, since = 'v9.9.9') => bodyFor({ key: 'blocked', kind: 'verdict class', count: n, threshold: 3, line: LINE('blocked', 'verdict class', n).trim() }, since)
  st(decide({ existing: CLOSED, currentBody: at(4, 'v9.9.8'), body }), 'create',
    'a CLOSED issue from an earlier window is not refreshed: the disposed key reopens as a new issue (#1468)')
  st(decide({ existing: CLOSED, currentBody: at(3), body }), 'create',
    'and a count that GREW past the closed issue within the window is a new occurrence: file it')
  st(decide({ existing: CLOSED, currentBody: body, body }), 'no-op',
    'a CLOSED issue carrying this window at this count is the one the seat disposed: no second file (#1501, #1502)')
  st(decide({ existing: CLOSED, currentBody: at(5), body }), 'no-op',
    'nor at a count that fell within the window: nothing recurred that the seat did not dispose')
  st(decide({ existing: CLOSED, currentBody: 'no measurement here', body }), 'create',
    'a CLOSED body naming no window or count proves nothing disposed: file')
  // Two CLOSED rows under one exact title -- the fixer.md shape, #1128 in an old
  // window and #1494 in this one. `pickExact` resolves the lowest number, so the
  // old row alone would answer create; EVERY closed row is read.
  const BLK = { key: 'blocked', kind: 'verdict class', count: 4, threshold: 3, line: LINE('blocked', 'verdict class', 4).trim() }
  const twoClosed = (bodies) => planEntry(BLK, 'v9.9.9', {
    search: () => ({ unknown: false, rows: Object.keys(bodies).map((n) => ({ number: Number(n), title: titleFor('blocked'), state: 'CLOSED' })) }),
    getNormalizedLookup: () => ({ rows: [], normalize: new Map() }),
    readBody: (n) => (bodies[n] == null ? { unknown: true } : { unknown: false, body: bodies[n] }),
  })
  const both = twoClosed({ 11: at(4, 'v9.9.8'), 41: at(4) })
  st(`${both.action} #${both.existing?.number}`, 'no-op #41',
    'two CLOSED rows, an old window and this one: the later row disposed this window, so nothing is filed')
  st(twoClosed({ 11: at(4, 'v9.9.8'), 41: at(3) }).action, 'create',
    'null control: the same two rows with this window disposed at a LOWER count still file')
  st(twoClosed({ 11: at(4, 'v9.9.8'), 41: null }).refuse, true,
    'and a closed row whose body cannot be read refuses rather than filing beside it')

  // The tool the lane spawns must exist where the checkout has it. The path
  // was written for `.claude/workflows/` and spawned there after the move to
  // `tools/policy/`: node exited 1, the lane refused, and `record` stayed red.
  st(fs.existsSync(STATS_RUN), true,
    `the spawned stats tool exists on disk (${STATS_RUN}), whichever of its two homes the checkout has`)
  st(fs.existsSync(STATS_TOOL), true,
    `and the stats tool quoted as an issue's derivation command is a file: ${STATS_TOOL}`)

  // The body is the idempotence contract: byte-identical for the same
  // measurement, different only when the measurement moved. The entries carry
  // the line TRIMMED, exactly as parseHistogram produces it.
  const ENTRY = (key, kind, n) => ({ key, kind, count: n, threshold: 3, line: LINE(key, kind, n).trim() })
  const body2 = bodyFor(ENTRY('blocked', 'verdict class', 4), 'v9.9.9')
  st(body === body2, true, 'the body is a pure function of the measurement (same inputs, byte-identical body)')
  const bodyMoved = bodyFor(ENTRY('blocked', 'verdict class', 6), 'v9.9.9')
  st(body !== bodyMoved, true, 'a moved count produces a different body (the in-place update has something to carry)')
  for (const needle of ['histogram line: `INFO    [stats] (window): would open "[policy] recurring friction: blocked" -- verdict class at 4 in this window, threshold 3.',
    '`v9.9.9..origin/main`',
    `derivation command: \`node ${STATS_TOOL} --stats --since v9.9.9\``,
    'A seat disposes this issue; a bot cannot act on it']) {
    st(body.includes(needle), true, `the body carries the data a disposer needs: ${needle.slice(0, 60)}...`)
  }
  st(body.includes(new Date().toISOString().slice(0, 10)), false,
    'and carries no timestamp: anything that moves between two runs of one window would edit on every beat')

  // The perturbation the finder's contract (COMMON.md, "a perturbation ...
  // under which the number must move") requires of a finding, stated for a
  // count no finder produced. #1060 was dispatched as a defect in what seats
  // WRITE; the count was a property of the keying rule and of bodies already
  // merged, so the prescribed contract refusal could not move it and the
  // failing test built from it could not go green. The line says so in the
  // issue, before a seat is dispatched.
  for (const needle of [`what the count is a property of: the keying rule in \`${STATS_TOOL}\``,
    'A change to what FUTURE pull request bodies may contain does not move it',
    'names which of the two it changes, or refutes the count']) {
    st(body.includes(needle), true, `the body states what would NOT move the count: ${needle.slice(0, 52)}...`)
  }
  const measurement = body.split('## Measurement')[1].split('\n\n')[1]
  st(measurement.split('\n').length, 5, 'and it is one bullet of the five under `## Measurement`, not prose a disposer can skim past')
  const otherKey = bodyFor(ENTRY('gate-scoping.md', 'friction rule id', 5), 'v9.9.9')
  st(otherKey.includes('A change to what FUTURE pull request bodies may contain does not move it'), true,
    'null control: the line is on every key the lane files, not only the one that prompted it')
  st(otherKey === body, false, 'and it did not flatten the body into a constant (a different measurement still differs)')

  // Two drives in one window, end to end over the pure decisions -- the
  // control the owner's card asked to see demonstrated, before the live
  // demonstration runs the same shape through real gh calls.
  const d1 = decide({ existing: null, currentBody: null, body })
  const d2 = decide({ existing: { number: 41, state: 'OPEN' }, currentBody: body, body })
  st(`${d1},${d2}`, 'create,no-op', 'two drives over one window and one measurement: ONE file, then NO write at all')

  // --- the close path ---------------------------------------------------
  // The census, and the two refusals that keep "below threshold" from being
  // said about a window that never measured the key.
  const CROWS = [
    ['friction rule id', 4, 6, '.claude/rules/gate-scoping.md'],
    ['friction rule id', 1, 3, '.claude/rules/claim-files.md'],
  ]
  const withCensus = parseHistogram(
    `${LINE('.claude/rules/gate-scoping.md', 'friction rule id', 4)}${STATS_OK(1, CROWS)}`)
  st(withCensus.ok, true, 'a histogram carrying a census parses')
  st(withCensus.threshold, 3, 'the threshold is READ from the histogram, never a second copy typed here')
  st(withCensus.windowPrs, 12, "and the window's own size, which is what says whether the threshold was reachable in it at all")
  st(parseHistogram(`${LINE('blocked', 'verdict class', 4)}\n${CENSUS(CROWS)}${THRESHOLD_LINE}\nWOULD OPEN: 1 issue(s)`).ok, false,
    'a histogram that does not say how large its window is is refused: a below-threshold claim over an unknown window measures nothing')
  st(withCensus.census.get('.claude/rules/claim-files.md')?.prs, 1,
    'the census carries the distinct-PR count of a key BELOW threshold, which no would-open line names')
  st(withCensus.census.get('.claude/rules/claim-files.md')?.entries, 3,
    'and its entry count beside it, so a comment can say 3 entries from 1 pull request')
  const noCensus = parseHistogram(`${LINE('blocked', 'verdict class', 4)}\n${WINDOW_LINE(12)}\n${THRESHOLD_LINE}\nWOULD OPEN: 1 issue(s)`)
  st(noCensus.ok, false, 'a histogram with NO census is refused: an absent census would read as every key at zero')
  const partial = parseHistogram(
    `${LINE('blocked', 'verdict class', 4)}\n${WINDOW_LINE(12)}\nCENSUS\tverdict class\t3\t4\tblocked\nCENSUS: 2 key(s)${THRESHOLD_LINE}\nWOULD OPEN: 1 issue(s)`)
  st(partial.ok, false, 'a census that declares more keys than it prints is refused (a partial census is not a measurement of what it omits)')
  // One key under two kinds is two rows and one Map cell (the live window had
  // `harness` as a verdict class and as a friction rule id): the census is
  // complete, not partial, and the cell keeps the larger count.
  const twoKinds = parseHistogram(
    `${LINE('blocked', 'verdict class', 4)}\n${WINDOW_LINE(12)}\nCENSUS\tverdict class\t2\t2\tharness\nCENSUS\tfriction rule id\t1\t1\tharness\nCENSUS: 2 key(s)${THRESHOLD_LINE}\nWOULD OPEN: 1 issue(s)`)
  st(twoKinds.ok, true, 'a key shared by two kinds is two census rows, which the summary counts: the census is whole, not partial')
  st(twoKinds.census.get('harness')?.prs, 2, 'and the shared key keeps the larger PR count, never the smaller')
  // The mirror: the larger row comes second (a friction rule id outranking its
  // verdict class), so first-write-wins and last-write-wins each fail one order.
  const twoKindsLater = parseHistogram(
    `${LINE('blocked', 'verdict class', 4)}\n${WINDOW_LINE(12)}\nCENSUS\tverdict class\t1\t1\tharness\nCENSUS\tfriction rule id\t3\t3\tharness\nCENSUS: 2 key(s)${THRESHOLD_LINE}\nWOULD OPEN: 1 issue(s)`)
  st(twoKindsLater.census.get('harness')?.prs, 3, 'and the larger count wins when it is the later row, not only the earlier one')
  const noThreshold = parseHistogram(`${LINE('blocked', 'verdict class', 4)}\n${WINDOW_LINE(12)}\n${CENSUS(CROWS)}\nWOULD OPEN: 1 issue(s)`)
  st(noThreshold.ok, false, 'a histogram that does not print its own threshold is refused rather than compared against a number typed here')

  // The sweep's selection: which open issues are below threshold, and the
  // three it must stay silent about.
  const OPEN = [
    { number: 1095, title: '[policy] recurring friction: .claude/rules/gate-scoping.md' },
    { number: 1087, title: '[policy] recurring friction: .claude/rules/claim-files.md' },
    { number: 1041, title: '[policy] recurring friction: blocked' },
    { number: 1060, title: '[policy] recurring friction: zz-never-measured' },
    { number: 201, title: 'Open-issues programme' },
  ]
  const census = new Map([
    ['.claude/rules/gate-scoping.md', { kind: 'friction rule id', prs: 4, entries: 6 }],
    ['.claude/rules/claim-files.md', { kind: 'friction rule id', prs: 1, entries: 3 }],
    ['blocked', { kind: 'verdict class', prs: 22, entries: 33 }],
  ])
  const swept = belowThreshold({
    openIssues: OPEN,
    census,
    wouldOpenKeys: new Set(['.claude/rules/gate-scoping.md']),
    threshold: 3,
  })
  st(swept.map((e) => e.number).join(','), '1087,1060',
    'the sweep speaks about the key that fell below threshold and the key the window never saw, and about nothing else')
  st(swept[0].prs, 1, 'and carries the current distinct-PR count, not the entry count that used to file it')
  st(swept[0].entries, 3, 'with the entry count beside it -- 3 entries from 1 pull request is the shape that used to fire')
  st(swept[1].measured, false, 'a key absent from the census is reported as measured-at-zero rather than silently dropped')
  st(swept.some((e) => e.number === 1095), false,
    'NULL CONTROL: an issue whose key the current window WOULD open is not called below threshold')
  st(swept.some((e) => e.number === 1041), false,
    'NULL CONTROL: an issue whose key is at 22 and merely WITHHELD by the classifier is not called below threshold either -- withheld is not below')
  st(swept.some((e) => e.number === 201), false, 'an issue that is not a friction issue is not touched')
  st(belowThreshold({ openIssues: OPEN, census, wouldOpenKeys: new Set(), threshold: 3 }).map((e) => e.number).join(','),
    '1087,1060', 'NULL CONTROL on the threshold: gate-scoping at 4 stays silent even with nothing filed this beat')

  // The pre-fix titles, which is what every issue open today carries. Without
  // the mapping the census has no row for `gate-scoping` and the sweep would
  // post "below threshold" on a rule sitting at 4.
  const OLD = [
    { number: 1095, title: '[policy] recurring friction: gate-scoping' },
    { number: 1087, title: '[policy] recurring friction: claim-files' },
  ]
  const NORM = new Map([
    ['gate-scoping', '.claude/rules/gate-scoping.md'],
    ['claim-files', '.claude/rules/claim-files.md'],
  ])
  st(belowThreshold({ openIssues: OLD, census, wouldOpenKeys: new Set(), threshold: 3, normalize: NORM }).map((e) => e.number).join(','),
    '1087', 'an issue filed under an older spelling is re-measured through the SAME normalization the histogram keys with')
  st(belowThreshold({ openIssues: OLD, census, wouldOpenKeys: new Set(), threshold: 3 }).map((e) => e.number).join(','),
    '1095,1087', 'NULL CONTROL: without that mapping the same sweep calls a rule at 4 distinct PRs below threshold -- the false comment the mapping exists to prevent')
  st(issueKeys(OPEN).join(','), '.claude/rules/gate-scoping.md,.claude/rules/claim-files.md,blocked,zz-never-measured',
    'the ids sent to the normalizer are the open FRICTION issues\' keys and nothing else')
  st(parseNormalization(0, 'a\t.claude/rules/a.md\nb\tb\n', ['a', 'b'])?.get('a'), '.claude/rules/a.md',
    'a complete mapping parses')
  st(parseNormalization(0, 'a\t.claude/rules/a.md\n', ['a', 'b']), 'unknown',
    'a mapping SHORT of what was sent is unknown: a missing row would read as "normalizes to itself"')
  st(parseNormalization(1, '', ['a']), 'unknown', 'a normalizer that failed is unknown, never an identity map')
  st(parseNormalization(0, 'no tab here\n', ['a']), 'unknown', 'a line outside the `<raw>\\t<key>` shape is unknown')
  const renamed = belowThreshold({ openIssues: OLD, census, wouldOpenKeys: new Set(), threshold: 3, normalize: NORM })[0]
  st(commentFor(renamed, 'v6.6.2', 3).includes('re-measured as: `.claude/rules/claim-files.md`'), true,
    'and the comment says which key the re-measurement used, so a reader is not comparing two different things')
  st(commentFor(swept[0], 'v6.6.2', 3).includes('re-measured as:'), false,
    'NULL CONTROL: an issue whose title is already the canonical key carries no such line')

  // One comment per issue per window, and a new window earns a new one.
  const mk = markerFor('.claude/rules/claim-files.md', 'v6.6.2')
  const cmt = commentFor(swept[0], 'v6.6.2', 3)
  st(cmt.includes(mk), true, 'the comment carries its own marker, which is what the next beat reads')
  st(decideComment([], mk), 'comment', 'an issue with no such comment gets one')
  st(decideComment(['unrelated', cmt], mk), 'no-op', 'an issue already carrying THIS window\'s comment gets none (one per issue per window)')
  st(decideComment([cmt], markerFor('.claude/rules/claim-files.md', 'v6.7.0')), 'comment',
    'a NEW window is a new measurement and earns one new comment')
  st(decideComment([commentFor({ ...swept[0], key: 'other' }, 'v6.6.2', 3)], mk), 'comment',
    'another key\'s comment on the same issue is not this key\'s marker')
  st(decideComment('unknown', mk), 'refuse', 'a comment thread that could not be read refuses, never comments')
  st(/close/i.test(cmt) && !/^\s*Closes #/m.test(cmt), true,
    'the comment talks about closing without carrying a closing keyword that would close something itself')
  st(cmt.includes('This is not a close'), true, 'and says in words that it is not one: a seat disposes, per CLAUDE.md')

  // A policy file that moved keeps its issue: the title an older run filed
  // resolves through the normaliser to the live path, so the entry updates that
  // issue and opens no second one. The map is given here, not read from the tool.
  const MOVED = [
    [4512, 'a role', 'tools/audit/briefs/fixer.md', 'dev/governance/roles/fixer.md'],
    [1095, 'a rule', '.claude/rules/gate-scoping.md', 'dev/governance/rules/gate-scoping.md'],
  ]
  const moved = new Map(MOVED.map(([, , was, now]) => [was, now]))
  const oldRows = MOVED.map(([number, , was]) => ({ number, state: 'OPEN', title: titleFor(was) }))
  for (const [number, what, was, now] of MOVED) {
    const plan = (normalize) => planEntry({ key: now, kind: 'friction rule id', count: 3, threshold: 3, line: 'x' }, 'v1', {
      search: () => ({ unknown: false, rows: [] }),
      getNormalizedLookup: () => ({ rows: oldRows, normalize }),
      readBody: () => ({ unknown: false, body: 'an older measurement' }),
    })
    st(pickNormalized(oldRows, now, moved)?.number, number, `the live path of ${what} finds its issue under the old title ${was}`)
    st(`${plan(moved).action} #${plan(moved).existing?.number}`, `edit #${number}`, `and the filer updates that issue for ${what}, opening no second one`)
    st(plan(new Map()).action, 'create', `NULL CONTROL: without the mapping ${what} would get a second issue`)
  }

  // THE WEEKLY WINDOW (#4605), over a real repository: three releases inside
  // one week, one merge each, all naming one friction id. `--window` is run as
  // the workflow runs it.
  const self = fileURLToPath(import.meta.url)
  const repo = fs.mkdtempSync(path.join(os.tmpdir(), 'friction-window-'))
  try {
    // tests/throwaway_git.py is the Python helper for making a throwaway
    // repository; it returns the environment every git call here runs under.
    const env = JSON.parse(execFileSync('python3', ['-c',
      'import json, sys; sys.path.insert(0, sys.argv[2]); from throwaway_git import throwaway_git_init; print(json.dumps(throwaway_git_init(sys.argv[1], "-q", "-b", "main")))',
      repo, path.resolve(path.dirname(self), '../../tests')], { encoding: 'utf8' }))
    const git = (when, ...args) => execFileSync('git', args, { cwd: repo, encoding: 'utf8', env: { ...env, GIT_AUTHOR_DATE: when, GIT_COMMITTER_DATE: when } }).trim()
    const commit = (when, subject) => { git(when, 'commit', '-q', '--allow-empty', '-m', subject); return git(when, 'rev-parse', 'HEAD') }
    const window = (args, extra = {}) => {
      const r = spawnSync(process.execPath, [self, '--window', ...args], { cwd: repo, encoding: 'utf8', env: { ...env, ...extra } })
      return `${r.status} ${r.stdout.trim()}`
    }
    const root = commit('2026-12-01T09:00:00Z', 'root')
    const early = commit('2026-12-02T09:00:00Z', 'early')
    const before = commit('2026-12-14T06:00:00Z', 'release')
    git('', 'tag', 'v1.0.0')
    const releases = [['2026-12-14T07:00:00Z', 1], ['2026-12-16T10:00:00Z', 2], ['2026-12-20T10:00:00Z', 3]]
    for (const [when, n] of releases) {
      git(when, 'checkout', '-q', '-b', `b${n}`)
      commit('2026-12-14T06:30:00Z', `work ${n}`)
      git(when, 'checkout', '-q', 'main')
      git(when, 'merge', '-q', '--no-ff', '-m', `Merge #${n} friction gate-scoping`, `b${n}`)
      git(when, 'tag', `v1.0.${n}`)
    }
    const ids = (since, to = 'HEAD') => git('', 'log', '--first-parent', '--reverse', '--format=%s', `${since}..${to}`).match(/#\d+/g)?.join(' ') ?? ''
    const onTime = window(['2026-12-21T07:00:00Z'])
    st(onTime, `0 ${before}`, 'the weekly window starts at the last first-parent commit before the Monday 07:00 UTC one week back: not the newer side-branch commit, not the merge made at 07:00:00 itself')
    st(window(['2026-12-21T12:00:00Z']), `0 ${before}`, 'a run 5 hours late gives the same start')
    st(window(['2026-12-27T23:59:59+00:00']), `0 ${before}`, 'and so does a dispatch later in the same week, written with an offset')
    st(window(['2026-12-21T06:59:59Z']), `0 ${early}`, 'one second before that Monday 07:00 the window is still the one a week earlier')
    st(ids(onTime.split(' ')[1] || 'HEAD'), '#1 #2 #3', 'the id recurring across the three releases of one week is in the weekly window once per release')
    st(releases.map(([, n]) => ids(`v1.0.${n - 1}`, `v1.0.${n}`)).join('|'), '#1|#2|#3', 'NULL CONTROL: no single release window holds more than one of the three, so none reaches the threshold')
    st(window(['2026-11-20T00:00:00Z']), `0 ${root}`, 'with no commit before the start the root commit is printed')
    for (const bad of [[], [''], ['yesterday'], ['2026-12-21'], ['2026-12-21T07:00:00'], ['2026-02-30T07:00:00Z'], ['2026-13-01T07:00:00Z']]) {
      st(window(bad), '2 ', `--window ${JSON.stringify(bad[0] ?? 'with no value')} exits 2 and prints no commit`)
    }
    st(window(['2026-12-21T07:00:00Z'], { GIT_DIR: path.join(repo, 'none') }), '1 ', 'a repository git cannot read exits 1 and prints no commit')
    git('', 'update-ref', 'refs/remotes/origin/main', early)
    st(window(['2026-12-21T07:00:00Z']), `0 ${early}`, 'origin/main is read before HEAD where it exists')
    st(weekStart('2026-12-21T12:00:00Z')?.toISOString(), '2026-12-14T07:00:00.000Z', 'weekStart is the pure half: an instant in, the start out')
  } finally {
    fs.rmSync(repo, { recursive: true, force: true })
  }

  console.log(`\n${pass} passed, ${fail} failed`)
  return fail ? 1 : 0
}

// --- entry -------------------------------------------------------------------

const argv = process.argv.slice(2)
if (argv.includes('--self-test')) process.exit(selfTest())
if (argv.includes('--window')) process.exit(printWindow(valueOf(argv, '--window')))
run(argv)
