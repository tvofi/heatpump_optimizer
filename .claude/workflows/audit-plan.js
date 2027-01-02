// P3 of every audit round (decision 0015), between `audit-verify` and the fix
// wave: the architect/planner, its read-only survey seats, its attackers, then
// one architecture-plan reviewer.
//
//   Read     the fork's own measurements, last round's settlement, the open
//            cards, the live roster (read, never written) and one pack of
//            findings per seam, all as files: no prompt carries the register.
//   Survey   one read-only seat per pack or question; each answers with a file
//            and its counts, and a pack that lost a finding refuses.
//   Plan     `architect-planner.md` steps 1-9. The judgement, the ADRs and the
//            plan are one architect's: with args.architect "session" that is
//            the calling session, which writes the plan between two runs.
//   Attack   adversarial seats against the architect's own draft.
//   Publish  plan_check.py, brief_lint, objective-check, ref privacy, then the
//            constant ref `plan/r<N>` with dev/audit/rounds/round<N>/PLAN/.
//   Review   `plan-review.md` at the published SHA, two revisions at most.
//
//   /audit-plan with args {round, repo, fork, work, previous_sha, stage}
//
// `stage` is one of read, survey, attack, publish, review, or all. `work` is an
// absolute folder that holds packs/, tasks/<seat>.md (one question each, the
// seats named in args.seats and args.attacks), items.json (the owner's planned items, the facts with two
// owners, the late lanes) and the seats' answers. `delta: true` with `late`
// (ids) updates a published plan when late lanes are judged. The workflow
// pushes the plan ref and never a pull request (decision 0011).
export const meta = {
  name: 'audit-plan',
  description: 'P3: survey seats per seam, the architect/planner, attackers and the plan reviewer; the roster draft, ADRs and move plan on plan/r<N>',
  phases: [{ title: 'Read' }, { title: 'Survey' }, { title: 'Plan' }, { title: 'Attack' }, { title: 'Publish' }, { title: 'Review' }],
}

const need = (k, re, what) => {
  const v = args?.[k]
  if (v === undefined || v === null || (re && !re.test(String(v)))) throw new Error(`args.${k} is required: ${what}`)
  return v
}
const round = Number(need('round', /^\d+$/, 'the round; there is no default, a stale one planned the wrong round'))
const repo = need('repo', /^\//, 'the absolute path of a worktree at the plan\'s base')
const fork = String(need('fork', /^[0-9a-f]{7,40}$/, 'the round\'s fork SHA, the finders\' baseline'))
const work = need('work', /^\//, 'the absolute working folder outside the repository')
const previousSha = String(need('previous_sha', /^[0-9a-f]{40}$/, `the 40-hex commit of plan/r${round - 1}; a missing earlier plan refuses, it is never read as a first plan`))
const stage = String(args?.stage ?? 'all')
const stages = ['read', 'survey', 'attack', 'publish', 'review']
if (stage !== 'all' && !stages.includes(stage)) throw new Error(`args.stage ${stage}: one of ${stages.join(', ')}, all`)
const runs = (s) => stage === 'all' || stage === s
const session = args?.architect === 'session'
const delta = args?.delta === true
const late = (args?.late ?? []).join(',')
if (delta && !late) throw new Error('args.late is required with delta: the late findings\' ids')
const tools = args?.tools ?? 'tools/audit/seat/p3'
const cap = Math.max(1, Math.min(4, Number(args?.seats_at_once ?? 4)))
const planDir = `dev/audit/rounds/round${round}/PLAN`
const planRef = `plan/r${round}`
// Beside the plan: replan.py and roster_lib read the round off the basename.
// The live roster is dev/programme/rosters/ on handoff/audit-r<N>-roster and
// is the orchestrator's to write, never this workflow's.
const draft = `${planDir}/roster/wave-r${round}-groups.json`
const register = `${planDir}/REGISTER.json`
const contract = 'dev/governance/roles/architect-planner.md'

// A reply's collection is parsed when it came back as JSON text and refused
// when it is not the collection named: never read as empty (R10-TICK (e,h)).
const replyField = (v, kind, what) => {
  let x = v
  if (typeof x === 'string') {
    try { x = JSON.parse(x) } catch { throw new Error(`${what}: the reply is text that does not parse as JSON (cut off?)`) }
  }
  const got = x === null ? 'null' : Array.isArray(x) ? 'array' : typeof x
  if (got !== kind) throw new Error(`${what}: the reply is ${got === 'undefined' ? 'missing' : `a ${got}`}, not an ${kind}`)
  return x
}
const sha40 = (v, what) => {
  if (!/^[0-9a-f]{40}$/.test(String(v))) throw new Error(`${what} returned ${JSON.stringify(v)}, not a 40-hex commit`)
  return String(v)
}
const SEAT = { type: 'object', required: ['file', 'asked', 'answered'], properties: { file: { type: 'string' }, asked: { type: 'integer' }, answered: { type: 'integer' }, note: { type: 'string' } } }
const judged = args?.judged ?? `dev/audit/rounds/round${round}/JUDGE.json`
const ground = `Read-only on the repository at ${repo}; write only your own answer file. Open a finding's record by id, never the whole register: python3 ${tools}/make_packs.py find --register ${judged} <id> [<id> ...]. Run no test, no solver, no whole-tree scan. Names of other seats' files are not yours to read. Your final reply is only the small JSON object; everything else goes in the file.`

// Seats run `cap` at a time: the machine is shared.
const fleet = async (title, seats) => {
  const out = new Array(seats.length).fill(null)
  let next = 0
  const lane = async () => {
    while (next < seats.length) {
      const i = next
      next += 1
      const s = seats[i]
      out[i] = await agent(`Your task is the file ${work}/tasks/${s.id}.md: read it whole and do it.\n${ground}\nWrite your answer to ${work}/${s.out} and return JSON {file, asked: <how many rows your input holds, counted by a command>, answered: <how many your file answers, counted the same way>, note: <at most 60 words>}.`,
        { label: `${title.toLowerCase()}/${s.id}`, phase: title, schema: SEAT, model: s.model ?? 'opus', effort: s.effort ?? 'medium' })
    }
  }
  await parallel(Array.from({ length: cap }, () => lane))
  const dead = seats.filter((_, i) => !out[i]).map((s) => s.id)
  if (dead.length) throw new Error(`${title}: ${dead.length} seat(s) returned nothing (${dead.join(', ')}); resume this run, a silent seat is not an empty answer`)
  const lost = seats.filter((s, i) => out[i].asked !== out[i].answered || (s.rows !== undefined && out[i].asked !== s.rows))
    .map((s) => s.id)
  if (lost.length) throw new Error(`${title}: ${lost.join(', ')} did not answer every row of its pack; each finding is answered once`)
  return out.map((o, i) => ({ id: seats[i].id, file: o.file, note: o.note ?? '' }))
}
// A seat is {id, out, rows?, model?, effort?}; its task is the file
// work/tasks/<id>.md, so no prompt text passes through another agent.
const seatList = (name) => {
  const seats = replyField(args?.[name], 'array', `args.${name}`)
  if (!seats.length) throw new Error(`args.${name} names no seat`)
  for (const s of seats) if (!s?.id || !s?.out) throw new Error(`args.${name}: a seat without its id or its answer's file`)
  return seats
}

const result = { round, fork, plan_dir: planDir, draft }

if (runs('read')) {
  phase('Read')
  const read = await agent(
    `In ${repo}, prepare P3 of audit round ${round}. Every step is a command; judge nothing.
1. Snapshot the fork: python3 tools/audit/seat/plan_audit.py snapshot --ref ${fork} --instrument ${fork} --out ${work}/fork.json (minutes: detached, on the machine args name for computing if any: ${args?.compute ?? 'this one'}).
2. Last round's plan is on plan/r${round - 1}, not on main: list its folder with git ls-tree -r --name-only ${previousSha} -- dev/audit/rounds/round${round - 1}/ | grep -i /plan/ (round 12's is plan/, lower case), and git show its PLAN.json and PROJECTION.json into ${work}/prev/. If either is absent, return settled false with the reason: never call it a first plan.
3. python3 ${tools}/merged_bodies.py --roster dev/programme/rosters/wave-r${round - 1}-groups.json --out ${work}/prev/bodies; then python3 tools/audit/seat/plan_audit.py settle --plan ${work}/prev/PLAN.json --record dev/audit/yardstick/round${round - 1}/OBJECTIVE.json --bodies ${work}/prev/bodies --json ${work}/PREVIOUS-SETTLEMENT.json.
4. python3 tools/audit/check_scopes.py --repo . --round ${round} --open-cards, its last line to ${work}/cards.json.
5. The live roster, read only: git show origin/handoff/audit-r${round}-roster:dev/programme/rosters/wave-r${round}-groups.json > ${work}/live-roster.json.
6. python3 ${tools}/make_packs.py --register ${judged} --out ${work}/packs.
Return JSON {settled, cards: <count>, open_groups: <count>, findings: <count>, settlement: <its last line>, reason}.`,
    { label: 'read/inputs', phase: 'Read', model: 'sonnet', effort: 'low', schema: { type: 'object', required: ['settled', 'cards', 'open_groups', 'findings'], properties: { settled: { type: 'boolean' }, cards: { type: 'integer' }, open_groups: { type: 'integer' }, findings: { type: 'integer' }, settlement: { type: 'string' }, reason: { type: 'string' } } } })
  if (!read) throw new Error('the read failed (agent returned null); relaunch')
  if (!read.settled) throw new Error(`last round's plan is not settled: ${read.reason ?? '(no reason)'}; P3 does not start on predictions nobody read`)
  if (!read.findings || !read.open_groups) throw new Error(`the read found ${read.findings} finding(s) and ${read.open_groups} open group(s); an empty input is a wrong path, not an empty round`)
  log(`read: ${read.findings} findings, ${read.cards} cards, ${read.open_groups} open groups; ${read.settlement ?? ''}`)
  result.read = read
}

if (runs('survey')) {
  phase('Survey')
  result.survey = await fleet('Survey', seatList('seats'))
}

if (stage === 'all' && !session) {
  phase('Plan')
  const plan = await agent(
    `You are the architect/planner of audit round ${round}, in ${repo}. Read ${contract} and follow it whole, then decisions 0015 and 0018 and plan_audit.py's page. Your inputs are files: ${work}/survey/ (your seats' answers; weigh them, the judgement is yours), ${work}/packs/, ${work}/cards.json, ${work}/live-roster.json, dev/audit/rounds/round${round}/roster/wave-r${round}-groups.json (audit-verify draft seed, if present), ${work}/items.json, ${work}/fork.json, ${work}/PREVIOUS-SETTLEMENT.json.
The target is the number the contract states for round ${round}, read there and nowhere else, and it is a floor: past it every cheap sound move is planned. Refactoring and deduplication need no finding. Each fact, rule, default, ranking or text has one owner that the rest read, or a named check that compares them. Every surviving finding, open card, open group and owner item is placed exactly once. Late lanes are named with the files they may touch, the groups that may start and those that wait.${delta ? ` This is an update as a delta: place each of ${late} once, say what moved and why in PLAN.json's delta block, recompute score, order and closing date, and never reshape a started group without naming it there.` : ''}
Write ${planDir}/ (PLAN.md, PLAN.json, ADR-*.md, COMPONENTS.md, SCENARIOS.md, REGISTER.json with ids, verdicts and classes only) and the draft roster ${draft}. Loop on python3 ${tools}/plan_check.py until it prints PLAN CHECK PASS. Return JSON {done: <bool>, projected_dS, open: [string]}.`,
    { label: 'plan/architect', phase: 'Plan', effort: 'high', schema: { type: 'object', required: ['done', 'projected_dS'], properties: { done: { type: 'boolean' }, projected_dS: { type: 'number' }, open: { type: 'array', items: { type: 'string' } } } } })
  if (!plan?.done) throw new Error('the architect did not finish the plan; relaunch from the survey\'s files')
  result.plan = plan
}

if (runs('attack')) {
  phase('Attack')
  result.attack = await fleet('Attack', seatList('attacks'))
  if (stage === 'all' && !session) {
    const fixed = await agent(
      `You are the architect of round ${round} in ${repo}. Your attackers' points are in ${result.attack.map((a) => a.file).join(', ')}. Answer each one in ${planDir}/ATTACK.md with what changed or the measurement that refutes it, change the plan, and run plan_check.py to PASS. Return JSON {points, answered}.`,
      { label: 'plan/answer', phase: 'Attack', effort: 'high', schema: { type: 'object', required: ['points', 'answered'], properties: { points: { type: 'integer' }, answered: { type: 'integer' } } } })
    if (!fixed || fixed.points !== fixed.answered) throw new Error('the architect left attack points unanswered')
  }
}

const checks = (ref) => `python3 ${tools}/plan_check.py --plan ${planDir}/PLAN.json --register ${register} --cards ${work}/cards.json --live-roster ${work}/live-roster.json --roster ${draft} --items ${work}/items.json --contract ${contract} --fork-json ${work}/fork.json --tree ${planDir}${delta ? ` --previous ${work}/before/PLAN.json --late ${late}` : ''} ; node tools/policy/brief_lint.mjs ${draft} ; python3 tools/audit/seat/plan_audit.py objective-check --ref ${ref} --plan ${planDir}/PLAN.json --register ${register} --previous ${work}/PREVIOUS-SETTLEMENT.json`
if (runs('publish')) {
  phase('Publish')
  const pub = await agent(
    `In ${repo}, ${delta ? `first git fetch origin ${planRef}, mkdir -p ${work}/before and git show FETCH_HEAD:${planDir}/PLAN.json > ${work}/before/PLAN.json; then ` : ''}commit ${planDir}/ only, subject "audit round ${round}: P3 plan${delta ? ' update' : ''}" (no footer, no session link, nothing under dev/programme/rosters/ or .claude/). Run at that commit, each on its own: ${checks('<the commit>')} --write. Commit the PROJECTION.json it writes and run all three again at the new commit without --write. Any non-zero exit: return its FAIL lines and push nothing. Then python3 tools/audit/seat/ref_privacy.py guard --ref ${planRef}, git push origin HEAD:refs/heads/${planRef} (never forced), and read back origin's tip. No pull request, no comment.
Return JSON {sha, plan_rc, lint_rc, objective_rc, fails: [string], pushed, readback, command}.`,
    { label: 'plan/publish', phase: 'Publish', model: 'sonnet', effort: 'low', schema: { type: 'object', required: ['sha', 'plan_rc', 'lint_rc', 'objective_rc', 'pushed', 'readback'], properties: { sha: { type: 'string' }, plan_rc: { type: 'integer' }, lint_rc: { type: 'integer' }, objective_rc: { type: 'integer' }, fails: { type: 'array', items: { type: 'string' } }, pushed: { type: 'boolean' }, readback: { type: 'string' }, command: { type: 'string' } } } })
  if (!pub) throw new Error('the publish failed (agent returned null); relaunch')
  for (const k of ['plan_rc', 'lint_rc', 'objective_rc']) if (pub[k] !== 0) throw new Error(`${k} is ${pub[k]}: ${JSON.stringify(pub.fails ?? [])}; the plan is not published`)
  result.sha = sha40(pub.sha, 'the publish')
  if (pub.pushed && String(pub.readback).trim().slice(0, 40) !== result.sha) throw new Error(`origin reads ${pub.readback}, the plan is ${result.sha}`)
  log(`${planRef} at ${result.sha}${pub.pushed ? '' : ` NOT PUSHED; the orchestrator runs: ${pub.command ?? '(no command returned)'}`}`)
}

// The reviewer answers for a SHA; a verdict on a tree the ref no longer holds
// is not this plan's verdict (`plan-review.md`).
if (runs('review')) {
  phase('Review')
  let at = sha40(result.sha ?? args?.sha, 'args.sha (the published plan)')
  const review = async (n) => {
    const v = await agent(
      `You are the architecture-plan reviewer of audit round ${round}, never the architect. git fetch origin ${planRef} in ${repo} and read the plan from a detached worktree at ${at}. Follow dev/governance/roles/plan-review.md, one line per point; beside its six: an open card, open roster group or owner item placed not once; a fact left with two owners and no check; a cheap sound move left over past the floor; a late lane whose groups start too early. Re-run ${checks(at)}. Return JSON {verdict: "approve"|"revise", sha: "${at}", points: [string]}.`,
      { label: `review/${n}`, phase: 'Review', schema: { type: 'object', required: ['verdict', 'sha', 'points'], properties: { verdict: { type: 'string', enum: ['approve', 'revise'] }, sha: { type: 'string' }, points: { type: 'array', items: { type: 'string' } } } } })
    if (!v) throw new Error('the reviewer returned nothing; an absent verdict approves nothing')
    if (String(v.sha) !== at) throw new Error(`review ${n} answered for ${JSON.stringify(v.sha)}, the plan is at ${at}`)
    return v
  }
  let verdict = await review(1)
  // With the session as architect each revision is a run of its own; it says how many came before.
  let revisions = session ? Number(args?.revisions ?? 0) : 0
  while (verdict.verdict === 'revise' && revisions < 2 && !session) {
    revisions += 1
    const r = await agent(
      `You are the architect of round ${round} in ${repo}. The reviewer returned revise at ${at}: ${JSON.stringify(verdict.points)}. Answer each in ${planDir}/ with a change or a measurement, never an argument; then publish as before: ${checks('<the commit>')}, all three zero, ref_privacy guard, push to ${planRef} unforced, read back. Return JSON {sha, addressed: [string]}.`,
      { label: `review/revise-${revisions}`, phase: 'Review', effort: 'high', schema: { type: 'object', required: ['sha', 'addressed'], properties: { sha: { type: 'string' }, addressed: { type: 'array', items: { type: 'string' } } } } })
    at = sha40(r?.sha, `revision ${revisions}`)
    verdict = await review(revisions + 1)
  }
  result.review = verdict
  result.revisions = revisions
  // plan-review.md: the owner decides after two revise rounds, never before.
  result.owner_decision = verdict.verdict !== 'approve' && revisions >= 2
  const rec = await agent(
    `In ${repo}, write ${planDir}/REVIEW.md, first line exactly "Plan review: ${verdict.verdict} ${at}", then each point of ${JSON.stringify(verdict.points)}${result.owner_decision ? ' and that the owner decides with these open points' : ''}. Commit "audit round ${round}: P3 plan verdict", ref_privacy guard, push to ${planRef} unforced, read back. Return JSON {sha}.`,
    { label: 'review/record', phase: 'Review', model: 'sonnet', effort: 'low', schema: { type: 'object', required: ['sha'], properties: { sha: { type: 'string' } } } })
  result.verdict_sha = sha40(rec?.sha, 'the verdict record')
}

return result
