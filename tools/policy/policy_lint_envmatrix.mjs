
// Declared-environment matrix for the governance lanes.
//
// The class it detects: an assertion whose reachability depends on an
// environment fact, where the run does not disclose that it did not run.
// Each row DECLARES what the shape must produce; a row whose run does not
// produce it fails. A shape that could not be built fails too -- a matrix that
// silently ran three of four rows is the defect it was written for.
import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { unexpectedSkips } from './counts.mjs'

const SRC = process.argv[2]
const WORK = process.argv[3]
const SHA = process.argv[4] || 'HEAD'

const sh = (cmd, args, opts = {}) => {
  try {
    return { rc: 0, out: execFileSync(cmd, args, { encoding: 'utf8', stdio: ['ignore','pipe','pipe'], ...opts }) }
  } catch (e) { return { rc: e.status ?? 1, out: (e.stdout || '') + (e.stderr || '') } }
}
const git = (dir, args) => sh('git', ['-C', dir, ...args])

// What this run actually built, recorded HERE rather than read off the disk
// afterwards. `fs.existsSync(WORK/<name>/.git)` was the earlier test, and it
// answers a question about the filesystem, not about this run: delete a shape's
// `build(...)` call and its directory from the PREVIOUS run still satisfies it,
// so the matrix reports five shapes while running four.
const BUILT = new Set()

// A name that cannot resolve anywhere and is not a path in the tree either, so
// `^{commit}` is the only thing being asked of it. Asserted non-resolving in the
// clone before the shape runs: a bad ref that turned out to be good would make
// every row below pass for the wrong reason.
const BAD_REF = 'no-such-ref-6f2a1c9e-policy-lint-envmatrix'

function build(name, mutate) {
  const dir = path.join(WORK, name)
  // And a work directory that already holds this shape is refused rather than
  // reused, because reuse is what makes the stale directory available at all.
  if (fs.existsSync(dir)) {
    return { dir, error: `work directory already holds ${name}: pass a fresh --work dir. Reusing one lets a deleted shape pass on the previous run's clone.` }
  }
  BUILT.add(name)
  // maintenance off in the clone's own config: no detached repack outlives the work dir (R9-RCA-stamp-race)
  const c = sh('git', ['clone', '-c', 'maintenance.auto=false', '-c', 'gc.auto=0', '-q', '--no-checkout', SRC, dir])
  if (c.rc) return { dir, error: `clone failed: ${c.out.slice(0,200)}` }
  const co = git(dir, ['checkout', '-q', '--detach', SHA])
  if (co.rc) return { dir, error: `checkout ${SHA} failed: ${co.out.slice(0,200)}` }
  const m = mutate(dir)
  if (m) return { dir, error: m }
  return { dir }
}

// WHICH main. `refs/heads/main` is the wrong first choice and the prototype
// used it: this repository's clones carry a LOCAL main that goes stale the
// moment a merge lands upstream -- measured at d7dc142 while origin/main was
// already 6b71e85, one merge ahead -- and a CI checkout is detached with no
// local branch at all, where it does not exist. Both failures are silent in
// opposite directions: a stale ref measures the wrong tree, a missing one
// makes `build` fail and the matrix refuse. Prefer the remote, fall back to
// the local, and say which was used -- a matrix whose baseline is unstated is
// the class this file exists to catch.
const MAIN_REFS = ['refs/remotes/origin/main', 'refs/heads/main']
let mainTip = '', mainRef = ''
for (const ref of MAIN_REFS) {
  const r = git(SRC, ['rev-parse', '--verify', '--quiet', ref])
  if (r.rc === 0 && r.out.trim()) { mainTip = r.out.trim(); mainRef = ref; break }
}

const pinsOf = (out) => {
  const m = out.match(/FIXTURE ok: \d+ error\(s\) hold (\d+) pins/)
  return m ? Number(m[1]) : null
}

// The program the shape's checkout actually has. R9-RO-6 moved these out of
// `.claude/workflows/`. An arm names that file. A checkout with neither copy
// still names the old path, so node fails the arm instead of the arm being skipped.
function program(dir, name) {
  for (const rel of [`.claude/workflows/${name}`, `tools/policy/${name}`]) {
    if (fs.existsSync(path.join(dir, rel))) return rel
  }
  return `.claude/workflows/${name}`
}

// A FAIL that says nothing about why is the instrument's own defect: CI's first
// run of this matrix failed `shallow / policy_lint rc=0` with `rc=1 ` and a blank
// detail, because this slot quoted only a FIXTURE VACUOUS line and the run had
// produced none. So, in order: the program's own verdict line (a FIXTURE
// refusal, or a MUTANTS line other than the NOT-measured one a no-remote clone
// prints by design); then its ERROR findings, counted, first one quoted; then
// fatal, skip and exception lines; then the last three lines it printed. The
// verdict comes before `fatal:` because a clone with no origin/main prints
// benign `fatal: ambiguous argument` lines around the real refusal.
const why = (out) => {
  const verdict = out.match(/^(?:FIXTURE (?:VACUOUS|OVER-FIRES)|MUTANTS: (?!`[^`]*` was NOT measured)).*$/m)
  if (verdict) return verdict[0].slice(0, 240)
  const lines = out.split('\n')
  const errors = lines.filter((l) => /^\s*ERROR\s/.test(l))
  if (errors.length) return `${errors.length} ERROR line(s), first: ${errors[0].trim()}`.slice(0, 240)
  const bad = lines.filter((l) => /fatal:|^\s*skip\s|Error:|TypeError|ReferenceError/.test(l))
  if (bad.length) return bad.slice(-3).join(' | ').slice(0, 240)
  return out.trim().split('\n').slice(-3).join(' | ').slice(0, 240)
}
const rows = []
const add = (name, ok, detail) => rows.push({ name, ok, detail })
// A row keyed on a program's exit code carries what that program said, so its
// FAIL names a cause. env-matrix job 119862131576 failed both no-remote rows
// with a bare `rc=1`, which read as a shape that flakes. The cause was the live
// ruleset: policy-docs job 119863295377, run in the same minutes, failed on
// `required-contexts` ERROR lines.
const rcRow = (name, ok, r, extra = '') => add(name, ok, `rc=${r.rc}${extra ? ` ${extra}` : ''}; ${why(r.out)}`)

// The two outputs that bare `rc=1` hid, cut down from the no-remote arm at
// 97ac438d6 rebuilt in CI's shape. Each holds a benign line that `fatal:` or
// `skip` also matches. The detail must name the program's own verdict. If it
// does not, the matrix refuses before it builds anything.
const WHY_CASES = [
  { out: '  ERROR   [required-contexts] fixtures/required-contexts.json: `gate` is recorded as a required context but the live set no longer returns it.\n' +
         "fatal: ambiguous argument 'origin/main': unknown revision or path not in the working tree.\n" +
         '  skip     checkProvenance-pin    origin/main is not in this clone, so neither direction can be driven\n' +
         '\nFIXTURE ok: 92 error(s) hold 242 pins across 12 check classes\n',
    want: /ERROR\s+\[required-contexts\]/ },
  { out: "fatal: ambiguous argument 'origin/main': unknown revision or path not in the working tree.\n" +
         'MUTANTS: the entry point exited 1 on the corpus as it stands. First refusal: (refused with no FIXTURE line)\n' +
         "fatal: ambiguous argument 'origin/main': unknown revision or path not in the working tree.\n",
    want: /MUTANTS: the entry point exited 1/ },
]
{
  for (const c of WHY_CASES) rcRow('why-probe', false, { rc: 1, out: c.out })
  const probe = rows.splice(0)
  const mute = probe.filter((p, i) => !WHY_CASES[i].want.test(p.detail.slice(p.detail.indexOf('; ') + 2)))
  if (probe.length !== WHY_CASES.length || mute.length) {
    console.log(`MATRIX MUTE: ${mute.length} of ${WHY_CASES.length} recorded failure output(s) give a row detail that does not name the program's verdict: ${JSON.stringify(mute.map((p) => p.detail))}`)
    process.exit(1)
  }
}

// ---- shape 1: a pull request (HEAD is not origin/main) --------------------
const pr = build('pr', (d) => {
  if (!mainTip) return 'no refs/heads/main in the source repo'
  const r = git(d, ['update-ref', 'refs/remotes/origin/main', mainTip])
  return r.rc ? 'update-ref failed' : null
})
let basePins = null
if (pr.error) add('pr / built', false, pr.error)
else {
  const r = sh('node', [program(pr.dir, 'policy_lint.mjs')], { cwd: pr.dir })
  basePins = pinsOf(r.out)
  rcRow('pr / policy_lint rc=0 and every pin earned', r.rc === 0 && basePins !== null, r, `pins=${basePins}`)
  // Except the one skip a job token cannot avoid: GitHub hides the ruleset's
  // bypass_actors from a non-admin token, and that line says so exactly.
  const skips = unexpectedSkips(r.out)
  add('pr / nothing skipped in a full clone', !skips.length, (skips[0] || 'none').trim())
  const m = sh('node', [program(pr.dir, 'policy_lint_mutants.mjs')], { cwd: pr.dir })
  rcRow('pr / every corpus and record-mode check measured and pinned',
      m.rc === 0 && !/^\s*(SKIP|ACCEPTED|CRASH)\s/m.test(m.out), m)
}

// ---- shape 2: the push to main (HEAD IS origin/main) ----------------------
// governance.yml runs on `workflow_call` (called by `ci.yml` on `push: main`) and `schedule`. Instances 1 and 2.
const pm = build('push-main', (d) => {
  const h = git(d, ['rev-parse', 'HEAD']).out.trim()
  const r = git(d, ['update-ref', 'refs/remotes/origin/main', h])
  return r.rc ? 'update-ref failed' : null
})
if (pm.error) add('push-main / built', false, pm.error)
else {
  const r = sh('node', [program(pm.dir, 'policy_lint.mjs')], { cwd: pm.dir })
  const p = pinsOf(r.out)
  rcRow('push-main / policy_lint rc=0', r.rc === 0, r)
  add('push-main / the same pins are earned as on a pull request',
      p !== null && p === basePins, `pins=${p} vs pr=${basePins}`)
  const m = sh('node', [program(pm.dir, 'policy_lint_mutants.mjs')], { cwd: pm.dir })
  rcRow('push-main / every corpus and record-mode check still measured and pinned',
      m.rc === 0 && !/^\s*(SKIP|ACCEPTED|CRASH)\s/m.test(m.out), m,
      (m.out.match(/^\s*(SKIP|ACCEPTED|CRASH).*$/m) || [''])[0].trim())
}

// ---- shape 3: a clone with no origin/main --------------------------------
const nr = build('no-remote', (d) => {
  git(d, ['remote', 'remove', 'origin'])
  git(d, ['update-ref', '-d', 'refs/remotes/origin/main'])
  return git(d, ['rev-parse', '--verify', '--quiet', 'origin/main']).out.trim() ? 'origin/main still resolves' : null
})
if (nr.error) add('no-remote / built', false, nr.error)
else {
  const r = sh('node', [program(nr.dir, 'policy_lint.mjs')], { cwd: nr.dir })
  const p = pinsOf(r.out)
  rcRow('no-remote / policy_lint rc=0', r.rc === 0, r)
  add('no-remote / the skipped drive is said out loud',
      /skip\s+checkProvenance-pin/.test(r.out), 'no `skip checkProvenance-pin` line')
  add('no-remote / a skipped drive does not claim its pins',
      p !== null && basePins !== null && p < basePins, `pins=${p} vs pr=${basePins}`)
  const m = sh('node', [program(nr.dir, 'policy_lint_mutants.mjs')], { cwd: nr.dir })
  rcRow('no-remote / the lane reports NOT MEASURED rather than failing',
      m.rc === 0 && /^\s*SKIP\s/m.test(m.out), m)
}

// ---- shape 4: a shallow clone that HAS origin/main -----------------------
// The arm added at 99dd454 exists for this shape; the assertion beside it
// cannot run in it. Instance 5.
const shl = build('shallow', (d) => {
  if (!mainTip) return 'no refs/heads/main in the source repo'
  git(d, ['update-ref', 'refs/remotes/origin/main', mainTip])
  const par = git(d, ['rev-parse', 'HEAD~1']).out.trim()
  if (!par) return 'no parent commit to graft at'
  fs.writeFileSync(path.join(d, '.git', 'shallow'), par + '\n')
  return git(d, ['rev-parse', '--is-shallow-repository']).out.trim() === 'true' ? null : 'clone did not become shallow'
})
if (shl.error) add('shallow / built', false, shl.error)
else {
  const r = sh('node', [program(shl.dir, 'policy_lint.mjs')], { cwd: shl.dir })
  const p = pinsOf(r.out)
  rcRow('shallow / policy_lint rc=0', r.rc === 0, r)
  // The property, not one spelling of it: an arm this shape cannot drive is
  // said out loud AND is not counted. Declaring the skip line's exact text
  // would test the fix rather than the property.
  add('shallow / an undrivable arm is said out loud and not claimed',
      p !== null && basePins !== null && p < basePins && /^\s*skip\s/m.test(r.out),
      `pins=${p} vs pr=${basePins}; skip line ${/^\s*skip\s/m.test(r.out) ? 'present' : 'absent'}`)
}

// ---- shape 5: the population a check measures can go to zero -------------
// check-wave-script.mjs scans a DIRECTORY for rosters. Instance 4.
const noRost = build('no-rosters', (d) => {
  const wf = path.join(d, '.claude', 'workflows')
  const gone = fs.readdirSync(wf).filter((f) => /^wave-.*-groups\.json$/.test(f))
  if (!gone.length) return 'no rosters to remove'
  for (const f of gone) fs.rmSync(path.join(wf, f))
  return null
})
if (noRost.error) add('no-rosters / built', false, noRost.error)
else {
  const r = sh('node', [program(noRost.dir, 'check-wave-script.mjs')], { cwd: noRost.dir })
  add('no-rosters / a roster scan over zero rosters does not report ok',
      r.rc !== 0, `rc=${r.rc}; ${(r.out.match(/^\d+ passed.*$/m)||[''])[0]}`)
}

// ---- shape 6: a window ref that does not resolve -------------------------
// The environment fact here is the ARGUMENT, and it is the one shape where the
// run used to disclose nothing at all. `git log <bad>..origin/main` is fatal,
// `firstParentCommits` returns [], the commit-to-PR fetch over zero commits
// succeeds trivially, and every loop mode printed a measured-looking zero at
// rc=0 -- the same output an empty window that WAS derived prints.
//
// This lives in the matrix rather than in the in-process acceptance because
// what it pins is the WIRING. The acceptance pins the marker's shape and the
// predicate's two directions; all three stay green if the guard is simply
// unplugged from `requireSince`. Only a subprocess with a real ref and a real
// exit code can see that, which is what this file is for.
const badref = build('since-ref', (d) => {
  if (!mainTip) return 'no refs/heads/main in the source repo'
  const r = git(d, ['update-ref', 'refs/remotes/origin/main', mainTip])
  if (r.rc) return 'update-ref failed'
  return git(d, ['rev-parse', '--verify', '--quiet', `${BAD_REF}^{commit}`]).out.trim()
    ? `${BAD_REF} resolves in the clone, so this shape would test nothing`
    : null
})
if (badref.error) add('since-ref / built', false, badref.error)
else {
  const marked = (o) => /^\s*refuse\s+since-ref\b/m.test(o)
  // A TOKEN IN THE CHILD'S ENV, so these rows measure the same thing whether or
  // not the seat running the matrix has one. `--record` exits 2 with
  // GITHUB_TOKEN unset (the unenumerated-window guard), which is a different
  // refusal from the bad-ref one these rows are about: requireSince runs first
  // for the bad-ref row, and this lets its null control -- a
  // resolving ref over an empty window, rc=0, unmarked -- would be
  // unsatisfiable offline. The value is a fixture, not a credential; the
  // windows below reach no network, the bad one because it does not resolve and
  // the null control because origin/main..origin/main is empty by construction.
  const recEnv = { ...process.env, GITHUB_TOKEN: 'envmatrix-fixture-not-a-credential' }
  const rec = sh('node', [program(badref.dir, 'policy_lint.mjs'), '--record', '--since', BAD_REF], { cwd: badref.dir, env: recEnv })
  add('since-ref / --record refuses an underivable window instead of counting zero errors over it',
      rec.rc === 2 && marked(rec.out),
      `rc=${rec.rc} (want 2) marker=${marked(rec.out)}; ${why(rec.out)}`)
  const st = sh('node', [program(badref.dir, 'policy_lint.mjs'), '--stats', '--since', BAD_REF], { cwd: badref.dir })
  // No `WOULD OPEN` line is the half friction_issues.mjs acts on: it refuses a
  // stats file without one, so the filer cannot conclude "no friction" from a
  // window nothing enumerated.
  add('since-ref / --stats refuses it too and prints no histogram for the filer to believe',
      st.rc === 2 && marked(st.out) && !/WOULD OPEN/.test(st.out),
      `rc=${st.rc} (want 2) marker=${marked(st.out)} wouldOpen=${/WOULD OPEN/.test(st.out)}; ${why(st.out)}`)
  // THE NULL CONTROL, and the row that separates this guard from an over-fire.
  // `origin/main` resolves and names an empty window by construction
  // (`origin/main..origin/main`), even when `HEAD` lags `origin/main` across
  // unrecorded merges (matching `policy_lint.mjs`'s `emptyWindow = mainRef()`).
  // A guard that refused here would have converted a silent zero into a noisy
  // lie; passing `HEAD` instead falsely failed whenever `origin/main` held
  // merges without `dev/programme/delivery/<N>.md` rows ahead of `HEAD`.
  const okRef = sh('node', [program(badref.dir, 'policy_lint.mjs'), '--record', '--since', 'origin/main'], { cwd: badref.dir, env: recEnv })
  add('since-ref / a ref that DOES resolve over an empty window still measures, unmarked',
      okRef.rc === 0 && !marked(okRef.out) && /RECORD: 0 merged pull request/.test(okRef.out),
      `rc=${okRef.rc} (want 0) marker=${marked(okRef.out)}; ${why(okRef.out)}`)
}

// ---- report --------------------------------------------------------------
//
// THE ROW ROSTER, named one by one. A count is satisfied by a duplicate and by
// a swap -- #614's round 3 measured exactly that on another check -- so the
// outcomes this matrix declares are listed, and a run whose row set is
// not this set fails whichever way it differs. Deleting an `add(...)` call
// leaves its name here with nothing to satisfy it, which is the point: the
// roster cannot be maintained by the same edit that removes the row.
const DECLARED_ROWS = [
  'pr / policy_lint rc=0 and every pin earned',
  'pr / nothing skipped in a full clone',
  'pr / every corpus and record-mode check measured and pinned',
  'push-main / policy_lint rc=0',
  'push-main / the same pins are earned as on a pull request',
  'push-main / every corpus and record-mode check still measured and pinned',
  'no-remote / policy_lint rc=0',
  'no-remote / the skipped drive is said out loud',
  'no-remote / a skipped drive does not claim its pins',
  'no-remote / the lane reports NOT MEASURED rather than failing',
  'shallow / policy_lint rc=0',
  'shallow / an undrivable arm is said out loud and not claimed',
  'no-rosters / a roster scan over zero rosters does not report ok',
  'since-ref / --record refuses an underivable window instead of counting zero errors over it',
  'since-ref / --stats refuses it too and prints no histogram for the filer to believe',
  'since-ref / a ref that DOES resolve over an empty window still measures, unmarked',
]
const EXPECTED_SHAPES = 6
const built = ['pr','push-main','no-remote','shallow','no-rosters','since-ref'].filter((n) => BUILT.has(n))
console.log(`  baseline ${mainRef || '(no main ref found)'} = ${mainTip.slice(0, 7) || '-'}`)
for (const r of rows) console.log(`  ${(r.ok ? 'ok' : 'FAIL').padEnd(5)} ${r.name}${r.ok ? '' : `  --  ${r.detail}`}`)
const bad = rows.filter((r) => !r.ok)
const seen = new Set(rows.map((r) => r.name))
const missing = DECLARED_ROWS.filter((n) => !seen.has(n))
// A SET loses duplicates, so a row added twice satisfies both lists below while
// the run reports more outcomes than the roster names -- the one
// case a plain count would have caught, missed by the check whose comment says a
// count is satisfied by a duplicate. #659's round 1 drove it. The length check
// is what makes the pair complete: names for a swap, count for a duplicate.
const dupes = rows.length !== new Set(rows.map((r) => r.name)).size
// A `<shape> / built` row is only added when a shape failed to build, so it is
// a permitted extra: it already fails on its own and saying it twice hides the
// cause behind a roster complaint.
const unexpected = [...seen].filter((n) => !DECLARED_ROWS.includes(n) && !n.endsWith('/ built'))
if (missing.length || unexpected.length || dupes) {
  console.log(`\nMATRIX ROSTER: ${missing.length} declared row(s) never ran ${JSON.stringify(missing)}; ${unexpected.length} row(s) ran that are not declared ${JSON.stringify(unexpected)}; ${rows.length} row(s) ran against ${DECLARED_ROWS.length} declared${dupes ? ' -- a NAME APPEARS TWICE, which a set-difference cannot see' : ''}. Names catch a swap and the count catches a duplicate; neither alone is the roster.`)
  process.exit(1)
}
if (built.length !== EXPECTED_SHAPES) {
  console.log(`\nMATRIX VACUOUS: built ${built.length} of ${EXPECTED_SHAPES} shapes [${built.join(', ')}]; a matrix that ran a subset certifies nothing`)
  process.exit(1)
}
console.log(`\n${rows.length - bad.length} declared outcome(s) held, ${bad.length} did not, across ${built.length} environment shape(s)`)
process.exit(bad.length ? 1 : 0)
