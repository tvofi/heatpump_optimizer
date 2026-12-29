// Generate `.claude/rules/*.md`, `.cursor/rules/*.mdc`, and Antigravity
// `.agents/skills/*/SKILL.md` + `.agents/hooks.json` from canonical sources
// under `dev/governance/rules/`, `.claude/skills/`, and `.claude/settings.json`.
//
// The canonical rule text lives under dev/governance/rules/. Claude Code loads
// `.claude/rules/*.md` and Cursor loads `.cursor/rules/*.mdc`, while
// Antigravity loads `.agents/skills/*/SKILL.md` lazily on demand (no always-on
// `.agents/rules/*.md`, keeping the always-loaded prompt prefix lean and
// cache-stable). `--check` byte-compares every generated copy and rejects
// orphans under `.claude/rules/`, `.cursor/rules/`, `.agents/skills/`, and
// `.agents/rules/`.
//
//   node tools/policy/rules_sync.mjs              # regenerate
//   node tools/policy/rules_sync.mjs --check      # refuse if out of date
//   node tools/policy/rules_sync.mjs --self-test  # verify sync, drift & orphans

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseRuleFrontmatter } from './policy_lint.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')

function parse(text, rel) {
  return parseRuleFrontmatter(text, rel)
}

function render({ description, paths, body }) {
  const head = ['---', `description: ${description}`]
  if (paths.length) head.push(`globs: ${paths.join(',')}`)
  head.push('alwaysApply: true', '---', '')
  return head.join('\n') + body
}

function readdirNames(dirAbs, opts) {
  try {
    return fs.readdirSync(dirAbs, opts)
  } catch (e) {
    if (e.code === 'ENOENT') return []
    throw e
  }
}

function sources(root = ROOT) {
  const srcDir = path.join(root, 'dev', 'governance', 'rules')
  return readdirNames(srcDir)
    .filter((f) => f.endsWith('.md'))
    .sort()
    .map((f) => ({ stem: f.replace(/\.md$/, ''), rel: `dev/governance/rules/${f}` }))
}

function escCell(text) {
  return String(text ?? '').replace(/\\/g, '\\\\').replace(/\|/g, '\\|').replace(/\r?\n/g, ' ').trim()
}

const PLATFORM_REL = 'tools/policy/platform_antigravity.md'

function platformSection(root, name) {
  const text = fs.readFileSync(path.join(root, PLATFORM_REL), 'utf8')
  const m = text.match(new RegExp(`^<!-- section: ${name} -->\\n([\\s\\S]*?)^<!-- end -->$`, 'm'))
  if (!m) throw new Error(`${PLATFORM_REL} has no section ${name}`)
  return m[1]
}

function renderPolicyRulesSkill(parsedRules, intro) {
  const lines = [
    '---',
    'name: policy-rules',
    'description: Canonical governance rule index from dev/governance/rules/; read the matching rule before acting on covered paths.',
    '---',
    '',
    '# Canonical Policy Rules (`dev/governance/rules/`)',
    '',
    intro,
    '| Rule | Description | Paths |',
    '|---|---|---|',
  ]
  for (const { stem, description, paths } of parsedRules) {
    const globs = paths.length ? paths.map((p) => `\`${escCell(p)}\``).join(', ') : 'always'
    lines.push(`| [\`${stem}.md\`](../../../dev/governance/rules/${stem}.md) | ${escCell(description)} | ${globs} |`)
  }
  lines.push('')
  return lines.join('\n')
}

function mapClaudeHookCommand(cmd) {
  if (/session-start\.sh\b/.test(cmd)) return 'python3 -I ../tools/policy/agy_hook_bridge.py session-start'
  if (/pre-edit\.sh\b/.test(cmd)) return 'python3 -I ../tools/policy/agy_hook_bridge.py pre-edit'
  if (/pre-bash\.sh\b/.test(cmd)) return 'python3 -I ../tools/policy/agy_hook_bridge.py pre-bash'
  if (/stop-selfcheck\.sh\b/.test(cmd)) return 'python3 -I ../tools/policy/agy_hook_bridge.py stop'
  throw new Error(`Unmapped Claude hook command in .claude/settings.json: ${cmd}`)
}

function mapPreToolUseMatcher(matcher) {
  if (/Edit|Write|MultiEdit|NotebookEdit/.test(matcher)) {
    return 'edit_file|write_file|write_to_file|replace_file_content|multi_replace_file_content'
  }
  if (/^Bash$/.test(matcher)) return 'run_command'
  throw new Error(`Unmapped PreToolUse matcher in .claude/settings.json: ${matcher}`)
}

function renderAgentsHooks(settingsRaw) {
  const settings = JSON.parse(settingsRaw)
  const srcHooks = settings && typeof settings === 'object' ? settings.hooks : null
  if (!srcHooks || typeof srcHooks !== 'object') {
    throw new Error('.claude/settings.json is missing a hooks object')
  }
  const outHooks = {}
  const mapEntryCmds = (entry) => {
    const cmds = Array.isArray(entry?.hooks) ? entry.hooks : []
    return cmds.map((h) => ({
      type: 'command',
      command: mapClaudeHookCommand(String(h?.command ?? '')),
    }))
  }
  for (const [eventName, entries] of Object.entries(srcHooks)) {
    if (!['SessionStart', 'PreToolUse', 'Stop'].includes(eventName)) {
      throw new Error(`Unmapped Claude hook event in .claude/settings.json: ${eventName}`)
    }
    if (!Array.isArray(entries)) {
      throw new Error(`.claude/settings.json hooks.${eventName} must be an array`)
    }
    if (eventName === 'PreToolUse' || eventName === 'PostToolUse') {
      outHooks[eventName] = entries.map((entry) => ({
        matcher: mapPreToolUseMatcher(String(entry?.matcher ?? '')),
        hooks: mapEntryCmds(entry),
      }))
    } else {
      outHooks[eventName] = entries.flatMap(mapEntryCmds)
    }
  }
  return JSON.stringify({ hooks: outHooks }, null, 2) + '\n'
}

function walkRelFiles(dirAbs, prefix = '') {
  const out = []
  for (const ent of readdirNames(dirAbs, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const rel = prefix ? `${prefix}/${ent.name}` : ent.name
    const abs = path.join(dirAbs, ent.name)
    if (ent.isDirectory()) out.push(...walkRelFiles(abs, rel))
    else if (ent.isFile()) out.push(rel)
  }
  return out
}

function syncFile(root, outRel, sourceRel, want, { check, log }) {
  const outAbs = path.join(root, outRel)
  // Read, do not existsSync-then-read. CodeQL js/file-system-race
  // (check run 112518264694) flags the later writeFileSync because the
  // existsSync result can be stale by the time the write runs.
  let have = null
  try {
    have = fs.readFileSync(outAbs, 'utf8')
  } catch (e) {
    if (e.code !== 'ENOENT') throw e
  }
  if (have === want) return { drifted: 0, wrote: 0 }
  if (check) {
    log(`DRIFT ${outRel}: ${have === null ? 'missing' : 'differs from'} the generated form of ${sourceRel}`)
    return { drifted: 1, wrote: 0 }
  }
  fs.mkdirSync(path.dirname(outAbs), { recursive: true })
  fs.writeFileSync(outAbs, want)
  log(`wrote ${outRel}`)
  return { drifted: 0, wrote: 1 }
}

function syncRoot(root, { check = false, log = console.log } = {}) {
  let drift = 0
  let wrote = 0
  const expectedMd = new Set()
  const expectedMdc = new Set()
  const expectedAgySkills = new Set()
  const parsedRules = []
  const srcList = sources(root)

  const record = (res) => {
    drift += res.drifted
    wrote += res.wrote
  }

  for (const { stem, rel } of srcList) {
    const raw = fs.readFileSync(path.join(root, rel), 'utf8')
    const parsed = parse(raw, rel)
    parsedRules.push({ stem, ...parsed })
    expectedMd.add(`${stem}.md`)
    expectedMdc.add(`${stem}.mdc`)
    record(syncFile(root, `.claude/rules/${stem}.md`, rel, raw, { check, log }))
    record(syncFile(root, `.cursor/rules/${stem}.mdc`, rel, render(parsed), { check, log }))
  }

  // Antigravity skills: verbatim copies of `.claude/skills/*/SKILL.md` plus
  // generated on-demand `.agents/skills/policy-rules/SKILL.md`.
  const claudeSkillsDir = path.join(root, '.claude', 'skills')
  let skillEntries = []
  try {
    skillEntries = fs.readdirSync(claudeSkillsDir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))
  } catch (e) {
    if (e.code !== 'ENOENT') throw e
  }
  for (const ent of skillEntries) {
    if (!ent.isDirectory()) continue
    if (ent.name === 'policy-rules') {
      throw new Error('.claude/skills/policy-rules collides with generated .agents/skills/policy-rules')
    }
    const skillRel = `.claude/skills/${ent.name}/SKILL.md`
    let skillText = null
    try {
      skillText = fs.readFileSync(path.join(root, skillRel), 'utf8')
    } catch (e) {
      if (e.code !== 'ENOENT') throw e
    }
    if (skillText === null) continue
    const outSub = `${ent.name}/SKILL.md`
    expectedAgySkills.add(outSub)
    record(syncFile(root, `.agents/skills/${outSub}`, skillRel, skillText, { check, log }))
  }
  expectedAgySkills.add('policy-rules/SKILL.md')
  record(
    syncFile(
      root,
      '.agents/skills/policy-rules/SKILL.md',
      'dev/governance/rules/*.md',
      renderPolicyRulesSkill(parsedRules, platformSection(root, 'index')),
      { check, log },
    ),
  )

  let settingsText = null
  try {
    settingsText = fs.readFileSync(path.join(root, '.claude', 'settings.json'), 'utf8')
  } catch (e) {
    if (e.code !== 'ENOENT') throw e
  }
  if (settingsText !== null) {
    record(
      syncFile(
        root,
        '.agents/hooks.json',
        '.claude/settings.json',
        renderAgentsHooks(settingsText),
        { check, log },
      ),
    )
  }

  // A generated file with no source is a hand-written rule/skill that survived,
  // or a source deleted without its output.
  const claudeOut = path.join(root, '.claude', 'rules')
  const cursorOut = path.join(root, '.cursor', 'rules')
  for (const f of readdirNames(claudeOut).filter((x) => x.endsWith('.md')).sort()) {
    if (expectedMd.has(f)) continue
    log(`ORPHAN .claude/rules/${f}: no dev/governance/rules/ source generates it`)
    drift++
  }
  for (const f of readdirNames(cursorOut).filter((x) => x.endsWith('.mdc')).sort()) {
    if (expectedMdc.has(f)) continue
    log(`ORPHAN .cursor/rules/${f}: no dev/governance/rules/ source generates it`)
    drift++
  }
  for (const rel of walkRelFiles(path.join(root, '.agents', 'skills'))) {
    if (expectedAgySkills.has(rel)) continue
    log(`ORPHAN .agents/skills/${rel}: no .claude/skills/ or policy-rules generator owns it`)
    drift++
  }
  for (const rel of walkRelFiles(path.join(root, '.agents', 'rules'))) {
    log(`ORPHAN .agents/rules/${rel}: Antigravity uses lazy .agents/skills/policy-rules/SKILL.md, not always-on .agents/rules/`)
    drift++
  }

  return { drift, wrote, sourcesCount: srcList.length }
}

function selfTest() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'rules-sync-st-'))
  let passed = 0
  let failed = 0
  const ok = (cond, msg) => {
    if (cond) {
      passed++
      console.log(`  ok   ${msg}`)
    } else {
      failed++
      console.log(`  FAIL ${msg}`)
    }
  }
  try {
    fs.mkdirSync(path.join(tmp, 'dev/governance/rules'), { recursive: true })
    fs.mkdirSync(path.join(tmp, '.claude/skills/steward'), { recursive: true })
    fs.writeFileSync(
      path.join(tmp, 'dev/governance/rules/sample-rule.md'),
      '---\ndescription: Sample governance rule\npaths:\n  - "tests/**"\n---\n\n# Sample\n\nUNIQUE_PROSE_BODY_NEVER_COPIED\n',
    )
    fs.writeFileSync(
      path.join(tmp, '.claude/skills/steward/SKILL.md'),
      '---\nname: steward\ndescription: Steward test\n---\n\nSteward body.\n',
    )
    fs.writeFileSync(
      path.join(tmp, '.claude/settings.json'),
      JSON.stringify({
        hooks: {
          SessionStart: [{ hooks: [{ type: 'command', command: 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/session-start.sh"' }] }],
          PreToolUse: [
            { matcher: 'Edit|Write|MultiEdit|NotebookEdit', hooks: [{ type: 'command', command: 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/pre-edit.sh"' }] },
            { matcher: 'Bash', hooks: [{ type: 'command', command: 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/pre-bash.sh"' }] },
          ],
          Stop: [{ hooks: [{ type: 'command', command: 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/stop-selfcheck.sh"' }] }],
        },
      }),
    )

    fs.mkdirSync(path.join(tmp, 'tools/policy'), { recursive: true })
    fs.writeFileSync(path.join(tmp, PLATFORM_REL), '<!-- section: index -->\nPLATFORM_LINE\n<!-- end -->\n')

    const logs = []
    const r1 = syncRoot(tmp, { check: false, log: (m) => logs.push(m) })
    ok(r1.wrote > 0 && r1.drift === 0, 'initial sync generates artifacts without drift')
    const r2 = syncRoot(tmp, { check: false, log: () => {} })
    ok(r2.wrote === 0, 'second sync is deterministic no-op (wrote === 0)')
    const chk0 = syncRoot(tmp, { check: true, log: () => {} })
    ok(chk0.drift === 0, 'null control: --check immediately after sync reports 0 drift')

    const readIfPresent = (p) => {
      try {
        return fs.readFileSync(p, 'utf8')
      } catch (e) {
        if (e.code === 'ENOENT') return null
        throw e
      }
    }
    const stewardPath = path.join(tmp, '.agents/skills/steward/SKILL.md')
    const policyRulesPath = path.join(tmp, '.agents/skills/policy-rules/SKILL.md')
    const hooksPath = path.join(tmp, '.agents/hooks.json')
    const stewardText = readIfPresent(stewardPath)
    const pr = readIfPresent(policyRulesPath)
    const hooksText = readIfPresent(hooksPath)
    ok(stewardText !== null, 'generates .agents/skills/steward/SKILL.md')
    ok(pr !== null, 'generates .agents/skills/policy-rules/SKILL.md')
    ok(hooksText !== null, 'generates .agents/hooks.json')
    if (pr !== null) {
      ok(
        pr.includes('name: policy-rules') &&
          pr.includes('../../../dev/governance/rules/sample-rule.md') &&
          pr.includes('tests/**') &&
          !pr.includes('UNIQUE_PROSE_BODY_NEVER_COPIED'),
        'policy-rules index links canonical source without duplicating prose',
      )
    }
    if (hooksText !== null) {
      const hj = JSON.parse(hooksText)
      const hk = hj.hooks || {}
      ok(
        Array.isArray(hk.SessionStart) &&
          hk.SessionStart.length === 1 &&
          hk.SessionStart[0].type === 'command' &&
          typeof hk.SessionStart[0].command === 'string' &&
          !('hooks' in hk.SessionStart[0]) &&
          Array.isArray(hk.PreToolUse) &&
          hk.PreToolUse.some(
            (e) =>
              e.matcher === 'edit_file|write_file|write_to_file|replace_file_content|multi_replace_file_content' &&
              Array.isArray(e.hooks),
          ) &&
          hk.PreToolUse.some((e) => e.matcher === 'run_command' && Array.isArray(e.hooks)) &&
          Array.isArray(hk.Stop) &&
          hk.Stop.length === 1 &&
          hk.Stop[0].type === 'command' &&
          typeof hk.Stop[0].command === 'string' &&
          !('hooks' in hk.Stop[0]) &&
          !('PreInvocation' in hk),
        'hooks.json uses flat SessionStart/Stop handlers, Antigravity matchers, and omits PreInvocation',
      )
    }
    ok(
      escCell('a\\b|c\nd') === 'a\\\\b\\|c d' && escCell('x\\|y') === 'x\\\\\\|y',
      'escCell escapes backslashes before pipes and folds newlines',
    )
    ok(pr !== null && pr.includes('\nPLATFORM_LINE\n'), 'policy-rules index carries the platform file section')
    fs.writeFileSync(path.join(tmp, PLATFORM_REL), '<!-- section: index -->\nPLATFORM_LINE_2\n<!-- end -->\n')
    ok(syncRoot(tmp, { check: true, log: () => {} }).drift === 1, 'a changed platform file makes the generated copy stale')
    fs.writeFileSync(path.join(tmp, PLATFORM_REL), '<!-- section: index -->\nPLATFORM_LINE\n<!-- end -->\n')
    for (const rel of ['.claude/rules/sample-rule.md', '.cursor/rules/sample-rule.mdc']) {
      fs.rmSync(path.join(tmp, rel))
      ok(syncRoot(tmp, { check: true, log: () => {} }).drift === 1, `general rule missing detected: ${rel}`)
      syncRoot(tmp, { log: () => {} })
    }
    const escSkill = renderPolicyRulesSkill(
      [{ stem: 'esc', description: 'desc \\| pipe', paths: ['a\\b|c/**'] }],
      '',
    )
    ok(
      escSkill.includes('| desc \\\\\\| pipe | `a\\\\b\\|c/**` |'),
      'policy-rules skill escapes backslash+pipe in table cells',
    )
    // Mutate and restore via a single open file descriptor (never existsSync + writeFileSync)
    // to avoid TOCTOU race (CodeQL js/file-system-race).
    for (const [label, target] of [
      ['steward skill', stewardPath],
      ['policy-rules skill', policyRulesPath],
      ['hooks.json', hooksPath],
    ]) {
      let fd
      try {
        fd = fs.openSync(target, 'r+')
      } catch (e) {
        if (e.code === 'ENOENT') {
          ok(false, `drift detected when ${label} is modified`)
          continue
        }
        throw e
      }
      try {
        const orig = fs.readFileSync(fd, 'utf8')
        fs.ftruncateSync(fd, 0)
        fs.writeSync(fd, orig + '\n# drifted\n', 0, 'utf8')
        const d = syncRoot(tmp, { check: true, log: () => {} })
        ok(d.drift === 1, `drift detected when ${label} is modified`)
        fs.ftruncateSync(fd, 0)
        fs.writeSync(fd, orig, 0, 'utf8')
      } finally {
        fs.closeSync(fd)
      }
    }
    fs.mkdirSync(path.join(tmp, '.agents/skills/rogue'), { recursive: true })
    fs.writeFileSync(path.join(tmp, '.agents/skills/rogue/SKILL.md'), 'orphan')
    ok(syncRoot(tmp, { check: true, log: () => {} }).drift === 1, 'orphan under .agents/skills/ detected')
    fs.rmSync(path.join(tmp, '.agents/skills/rogue'), { recursive: true, force: true })

    fs.mkdirSync(path.join(tmp, '.agents/rules'), { recursive: true })
    fs.writeFileSync(path.join(tmp, '.agents/rules/always.md'), 'forbidden always-on rule')
    ok(syncRoot(tmp, { check: true, log: () => {} }).drift === 1, 'always-on file under .agents/rules/ detected')
    fs.rmSync(path.join(tmp, '.agents/rules'), { recursive: true, force: true })

    ok(syncRoot(tmp, { check: true, log: () => {} }).drift === 0, 'null control: clean again after orphan removal')

    let threwUnknownEvent = false
    try {
      renderAgentsHooks(JSON.stringify({ hooks: { PreInvocation: [] } }))
    } catch {
      threwUnknownEvent = true
    }
    ok(threwUnknownEvent, 'renderAgentsHooks refuses unmapped hook event cleanly')
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
  console.log(`\n${passed} passed, ${failed} failed`)
  return failed ? 1 : 0
}

function main() {
  if (process.argv.includes('--self-test')) {
    process.exit(selfTest())
  }
  const check = process.argv.includes('--check')
  const { drift, wrote, sourcesCount } = syncRoot(ROOT, { check })
  if (check) {
    console.log(drift ? `\nRULES-SYNC: ${drift} file(s) out of date. Run without --check.` : '\nRULES-SYNC ok: every generated rule is the generated form of its source')
    process.exit(drift ? 1 : 0)
  }
  console.log(`\nRULES-SYNC: ${wrote} file(s) written, ${sourcesCount} source(s)`)
}

export { parse, render, sources }

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  main()
}
