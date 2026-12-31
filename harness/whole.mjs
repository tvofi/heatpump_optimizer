// usage: node whole.mjs <tree> <out.json>: the whole ledger the driver hands intake when every D15 bundle was handed and examined
import fs from 'node:fs'
const { drive } = await import('./drive.mjs')
const at = (r) => { const p = r.calls.filter((c) => c.label === 'intake').pop()?.prompt; if (!p) return { error: r.error || 'no intake' }
  for (let i = p.indexOf('{'); i >= 0; i = p.indexOf('{', i + 1)) { if (!p.slice(i, i + 40).includes('"D0":')) continue
    let d = 0, q = false; for (let j = i; j < p.length; j++) { const c = p[j]; if (q) { if (c === '\\') j++; else if (c === '"') q = false } else if (c === '"') q = true; else if (c === '{') d++; else if (c === '}' && !--d) { const o = JSON.parse(p.slice(i, j + 1)); if (o.D15?.coverage) return o; break } } }
  return { error: 'no ledger' } }
const ids = ['D15-s1', 'D15-s2', 'D15-s3', 'D15-s1-twin', 'D15-s2-twin', 'D15-s3-twin']
const all = (f) => Object.fromEntries(ids.map((k) => [k, [f]]))
const none = (r) => { r.coverage = r.coverage.map((c) => ({ ...c, universe: 1, examined: 0, not_reached: ['install-1'] })) }
const three = (r) => { r.coverage = r.coverage.map((c) => ({ ...c, universe: 3, examined: 3, not_reached: [] })) }
const B = ['/b1', '/b2', '/b3'], out = {}
const w = await drive({ debug_bundle: B }, { seats: all(three) }); out['one run, bundles handed, every step examined'] = at(w)
console.log('one run: error', w.error || '-', 'open', JSON.stringify(w.out?.open)?.slice(0, 600))
const a = await drive({}, { seats: all(none) }); console.log('no bundle: open seats', Object.keys(a.out?.open ?? {}).join(' '))
let o = a.origin
for (const box of Object.keys(o)) { const left = Object.fromEntries(Object.entries(a.out.open).filter(([k]) => o[box].reports[k])); if (!Object.keys(left).length) continue
  const r = await drive({ box, left, debug_bundle: B }, { origin: o, seats: all(three) }); console.log('relaunch', box, r.error || '-', JSON.stringify(r.out?.open)?.slice(0, 300)) }
const z = await drive({ from: 'intake', debug_bundle: B }, { origin: o }); out['no bundle first, then every D15 seat relaunched with the bundles'] = at(z)
console.log('after: error', z.error || '-', 'open', JSON.stringify(z.out?.open)?.slice(0, 600))
fs.writeFileSync(process.argv[3], JSON.stringify(out))
