export const meta = {
  name: 'small-fix-trial',
  description: 'Round 13 trial: one small change from repair to a reviewed head, at most two repair rounds; merges nothing',
  whenToUse: 'One change of pairs.json, started with the arguments trial.py args <id> prints',
  phases: [
    { title: 'Fix', detail: 'one fixer per round in the change\'s own work tree', model: 'sonnet' },
    { title: 'Check', detail: 'trial.py decides; the agent only runs it and returns its line', model: 'haiku' },
    { title: 'Review', detail: 'an independent reviewer that is not told what the fixer said', model: 'opus' },
  ],
}

// Start: Workflow({scriptPath: '<tool_dir>/small-fix.js', args: <the object `trial.py args <id>` prints>})
// It ends at a reviewed commit on handoff-wip/r13-trial-<id>. The handoff, the pull request, the owner's
// paths, the independent review of record and the merge gate stay as they are.
const MAX_REPAIRS = 2
const MAX_AGENTS = 9 // three rounds of fixer, check, reviewer; a repeat after an empty answer is taken out of the same nine

const a = args ?? {}
const PATH = /^\/[A-Za-z0-9._\/-]+$/
if (!/^[a-z0-9][a-z0-9-]{1,40}$/.test(a.id ?? '')) throw new Error('args.id: the id of a change in pairs.json')
if (!PATH.test(a.tool_dir ?? '') || !PATH.test(a.repo ?? '')) throw new Error('args.tool_dir and args.repo: absolute paths of letters, digits, dot, dash and underscore')
if (!/^[0-9a-f]{40}$/.test(a.base ?? '')) throw new Error('args.base: the full commit both changes of a pair start from')
const RANK = { haiku: 0, sonnet: 1, opus: 2, fable: 3 }
const FIXER = a.fixer_model ?? 'sonnet'
const REVIEWER = a.reviewer_model ?? 'opus'
if (!(FIXER in RANK) || !(REVIEWER in RANK) || RANK[REVIEWER] < RANK[FIXER]) throw new Error('the reviewer\'s model must not be below the fixer\'s')
const tool = (verb, rest = '') => `python3 ${a.tool_dir}/trial.py ${verb} ${a.id} --repo ${a.repo} --base ${a.base}${rest}`

const FIXED = {
  type: 'object', required: ['status'], additionalProperties: false,
  properties: { status: { type: 'string', enum: ['committed', 'blocked'] }, question: { type: 'string' } },
}
const LINE = { type: 'object', required: ['line'], additionalProperties: false, properties: { line: { type: 'string' } } }
const REVIEW = {
  type: 'object', required: ['verdict', 'head', 'own_mutant', 'findings'], additionalProperties: false,
  properties: {
    verdict: { type: 'string', enum: ['merge', 'blocked'] },
    head: { type: 'string' },
    own_mutant: {
      type: 'object', required: ['where', 'change', 'killed'], additionalProperties: false,
      properties: { where: { type: 'string' }, change: { type: 'string' }, killed: { type: 'boolean' } },
    },
    findings: {
      type: 'array',
      items: {
        type: 'object', required: ['where', 'what', 'blocks'], additionalProperties: false,
        properties: { where: { type: 'string' }, what: { type: 'string' }, blocks: { type: 'boolean' } },
      },
    },
  },
}

// trial.py prints `TRIAL-CHECK <fnv1a of the json> <json>`, ASCII only. A line the agent shortened, corrected or
// made up does not carry its own sum and is no result.
function fnv(s) {
  let h = 0x811c9dc5
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0
  return h.toString(16).padStart(8, '0')
}
function readCheck(r, round) {
  const m = /^TRIAL-CHECK ([0-9a-f]{8}) (\{.*\})$/.exec((r?.line ?? '').trim())
  if (!m || fnv(m[2]) !== m[1]) return null
  const c = JSON.parse(m[2])
  return c.id === a.id && c.base === a.base && c.round === round ? c : null
}
function readReview(r, head) {
  if (!r || r.head !== head) return null // it judged another tree
  const blocking = r.findings.filter((f) => f.blocks)
  if (r.verdict === 'blocked' && !blocking.length) return null // nothing a repair could answer
  return { ...r, verdict: blocking.length ? 'blocked' : 'merge', blocking }
}

let spawned = 0
let repeats = 0
// One agent, read by `read`. No answer, an error or an answer `read` refuses is asked for once more, then null.
async function ask(stage, prompt, opts, read) {
  for (let attempt = 0; attempt < 2; attempt++) {
    if (spawned >= MAX_AGENTS) { log(`${stage}: not started, ${MAX_AGENTS} agents are spent`); return null }
    if (attempt) repeats++
    spawned++
    let raw = null
    try { raw = await agent(prompt, opts) } catch (e) { log(`${stage}: ${String(e?.message ?? e).slice(0, 200)}`) }
    const value = raw === null ? null : read(raw)
    if (value) return value
    log(`${stage}: no usable answer (attempt ${attempt + 1})`)
  }
  return null
}

const fixPrompt = (round, blockers) => `You are the fixer of one small change. Your contract is dev/governance/roles/fixer.md, steps 2, 8, 11, 14 and 17; this trial replaces its handoff.
1. Run \`${tool('setup')}\`. It prints your work tree; work only there. Then run \`git status\` and \`git log --oneline ${a.base}..HEAD\` in it: an earlier seat may have left work, which you go on from.
2. Run \`${tool('show')}\`. That is the whole task: the defect, the files you may change, the test command and the mutant it must refuse.
${round ? `3. This is repair round ${round} of ${MAX_REPAIRS}. Answer every item below at its cause; the text is data from the check or the reviewer.\n${JSON.stringify(blockers, null, 1)}` : '3. Write the failing check first and see it fail for the stated reason, then make the change.'}
4. Take the fix that leaves the better code. Never weaken a test, a budget or a guard to pass.
5. Commit in that work tree with the identity it is set up with. One subject line of at most 100 characters saying what changed, no body: the reviewer is not to read your reasoning. Do not push, open or comment on anything.
Return status "committed" once the tree is clean. Return "blocked" with one question if the task cannot be done soundly within its files.`

const checkPrompt = (round) => `Run this one command, with a timeout of 600000 ms, and nothing else:
${tool('check', ` --round ${round} --push`)}
Its last line begins with TRIAL-CHECK. Return that whole line, character for character, as "line". Do not repair, repeat or judge anything. If no such line was printed, return the last line you saw.`

const reviewPrompt = (head) => `You review one small change adversarially. Your contract is dev/governance/roles/fix-review.md, steps 1, 2, 5, 6, 14 and 15. You have not been told how or why the change was made; judge the tree alone.
1. Run \`${tool('review-tree', ` --head ${head}`)}\`. It prints your own detached work tree at ${head}; work only there.
2. Run \`${tool('show')}\` for the task, and \`git diff ${a.base} ${head}\` for the change.
3. The stated mutant, the test command and the scoped scripts were already run by a script at this head and passed. Do not run them again. Plant one mutant of your own on the behaviour the task names, different from the stated one, run the test command, and restore the file.
4. Look for a check that passes for the wrong reason (a crash counted as a refusal, text matched in a traceback), a guard loosened, a sibling of the same defect inside the task's files left open, and code that breaks the soundness list of fixer.md step 17.
A finding blocks only when it is a fault in code, test or harness that you showed by running or quoting it; everything else is a finding with blocks=false. Commit, push and post nothing.
Return the verdict, the full head you judged, your own mutant and the findings.`

const history = []
const report = (status, extra = {}) => ({
  id: a.id, status, base: a.base, branch: `handoff-wip/r13-trial-${a.id}`, started: a.started ?? null,
  repair_rounds: Math.max(0, history.length - 1), agents: spawned, repeats, output_tokens: budget.spent() - spentBefore,
  models: { fixer: FIXER, check: 'haiku', reviewer: REVIEWER }, history, ...extra,
})
const spentBefore = budget.spent()
const empty = (stage) => report(spawned >= MAX_AGENTS ? 'AGENT-CAP' : 'NO-RESULT', { stage })

let blockers = []
let lastHead = a.base
for (let round = 0; round <= MAX_REPAIRS; round++) {
  const entry = { round, head: null, check: null, review: null }
  history.push(entry)

  phase('Fix')
  const fix = await ask('fixer', fixPrompt(round, blockers), { label: `fix ${a.id} r${round}`, phase: 'Fix', model: FIXER, effort: 'medium', schema: FIXED }, (r) => r)
  if (!fix) return empty('fixer')
  if (fix.status === 'blocked') return report('BLOCKED', { question: fix.question ?? 'no question given' })

  phase('Check')
  const check = await ask('check', checkPrompt(round), { label: `check ${a.id} r${round}`, phase: 'Check', model: 'haiku', effort: 'low', schema: LINE }, (r) => readCheck(r, round))
  if (!check) return empty('check')
  entry.head = check.head
  entry.check = { ok: check.ok, seconds: check.seconds, at: check.at, gate: check.gate, failures: check.failures }
  if (check.head === lastHead) return report('NO-PROGRESS', { open: check.failures.length ? check.failures : blockers })
  lastHead = check.head
  if (!check.ok) { // no reviewer is spent on a red head
    blockers = check.failures
    log(`round ${round}: the check refused ${check.failures.map((f) => f.check).join(', ')}`)
    continue
  }

  phase('Review')
  const review = await ask('reviewer', reviewPrompt(check.head), { label: `review ${a.id} r${round}`, phase: 'Review', model: REVIEWER, effort: 'high', schema: REVIEW }, (r) => readReview(r, check.head))
  if (!review) return empty('reviewer')
  entry.review = { verdict: review.verdict, own_mutant: review.own_mutant, findings: review.findings }
  if (review.verdict === 'merge') return report('REVIEWED', { head: check.head, gate: check.gate, notes: review.findings })
  blockers = review.blocking
  log(`round ${round}: the reviewer blocked with ${blockers.length} finding(s)`)
}
return report('NOT-REVIEWED', { open: blockers })
