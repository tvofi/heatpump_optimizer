// Metric: none of its own. Loads the PRODUCTION tools/policy/policy_lint.mjs with its private readers exported, and the snapshot.
// The module text is the tree's own; only the import paths are made absolute and an export line is added, in a temp copy.
// Commands: see block_classes.mjs and friction_keys.mjs. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { execFileSync } from 'node:child_process'
export const BASE = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
export const ROOT = process.cwd()
export const TMP = fs.mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), 'd13s2-'))
process.on('exit', () => fs.rmSync(TMP, { recursive: true, force: true }))
let n = 0
export async function loadLint(edit = (s) => s) {
  const real = path.join(ROOT, 'tools/policy/policy_lint.mjs')
  let src = edit(fs.readFileSync(real, 'utf8'))
  src = src.replaceAll('import.meta.url', JSON.stringify(pathToFileURL(real).href))
    .replace(/from '(\.\.?\/[^']+)'/g, (_, p) => `from ${JSON.stringify(pathToFileURL(path.resolve(path.dirname(real), p)).href)}`)
  const want = ['fetchPullsBySha', 'enumerateMerges', 'verdictWalk', 'frictionEntries', 'frictionKey', 'frictionResolves', 'sections', 'policyFiles', 'livePath', 'verdictClasses', 'passingVerdict', 'canon']
  const has = (w) => new RegExp(`^export (?:async )?(?:function|const|let) ${w}\\b`, 'm').test(src) || [...src.matchAll(/^export \{([^}]*)\}/gm)].some((m) => m[1].split(',').map((x) => x.trim()).includes(w))
  src += `\nexport { ${want.filter((w) => !has(w)).join(', ')} }\n`
  const f = path.join(TMP, `lint${n++}.mjs`)
  fs.writeFileSync(f, src)
  return import(pathToFileURL(f).href)
}
export function snapshot(file, since = 'v11.0.0') {
  const rec = new Map(fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).map((l) => { const r = JSON.parse(l); return [r.key, r] }))
  const commits = execFileSync('git', ['log', '--first-parent', '--format=%H%x09%s', `${since}..${BASE}`], { encoding: 'utf8' })
    .split('\n').filter(Boolean).map((l) => ({ sha: l.slice(0, 40), subject: l.slice(41) }))
  // The transport stand-in: answers the paths production asks for from the snapshot.
  const get = (p) => {
    const c = /\/commits\/([0-9a-f]{40})\/pulls$/.exec(p)
    if (c) return rec.has(`c:${c[1]}`) ? { ok: true, data: rec.get(`c:${c[1]}`).pulls } : { ok: false, why: 'not in snapshot' }
    const q = /\/pulls\/(\d+)$/.exec(p)
    return q && rec.has(`p:${q[1]}`) ? { ok: true, data: rec.get(`p:${q[1]}`) } : { ok: false, why: 'not in snapshot' }
  }
  return { rec, commits, get }
}
export function population(L, snap) {
  const f = L.fetchPullsBySha(snap.commits, snap.get, 'tvofi/heatpump_optimizer')
  if (!f.ok) throw new Error(f.why)
  const { prs } = L.enumerateMerges(snap.commits, f.map)
  const fetched = new Map(prs.map(({ pr }) => [pr, snap.rec.get(`p:${pr}`)]))
  return { prs, fetched, api_failures: [...fetched.values()].filter((v) => !v).length, gap: f.gapShas.length, other: f.otherMerges }
}
export const tail = () => {
  console.log('RESULT thread_factor=1.0 (counts only: no thread, no BLAS; not a timing)')
  console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`)
  console.log('RESULT swapins=0 (counts only)')
}
