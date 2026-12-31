// usage: node e2e.mjs <tree> <out.json>: the ledger the driver itself writes for D15, in three rounds, for close_e2e.py
import fs from 'node:fs'
const { drive, ledger0 } = await import('./drive.mjs')
const at = (r) => { const p = r.calls.find((c) => c.label === 'intake')?.prompt; if (!p) return { error: r.error }
  for (let i = p.indexOf('{'); i >= 0; i = p.indexOf('{', i + 1)) { if (!p.slice(i, i + 40).includes('"D0":')) continue
    let d = 0, q = false; for (let j = i; j < p.length; j++) { const c = p[j]; if (q) { if (c === '\\') j++; else if (c === '"') q = false } else if (c === '"') q = true; else if (c === '{') d++; else if (c === '}' && !--d) { const o = JSON.parse(p.slice(i, j + 1)); if (o.D15?.coverage) return o; break } } }
  return { error: 'no ledger in the intake prompt' } }
const none = (r) => { r.coverage = r.coverage.map((c) => ({ ...c, universe: 1, examined: 0, not_reached: ['install-1'] })) }
const all = (f) => Object.fromEntries(['D15-s1', 'D15-s2', 'D15-s3', 'D15-s1-twin', 'D15-s2-twin', 'D15-s3-twin'].map((k) => [k, [f]]))
const out = {}
out['no bundle, nothing else left'] = at(await drive({}, { seats: all(none) }))
out['no bundle, and D15-s1 left the synthetic rehearsal of M1'] = at(await drive({}, { seats: { ...all(none), 'D15-s1': [(r) => { none(r); r.unfinished = [{ step: 'D15.M1', what: 'the synthetic rehearsal crashed' }] }] } }))
{ const a = await drive({}, { seats: all(none) }); const o = a.origin; const src = JSON.stringify(o); let box = Object.keys(o).find((b) => o[b].reports['D15-s1'])
  const r = await drive({ box, left: { 'D15-s1': a.out.open['D15-s1'] }, debug_bundle: ['/b1', '/b2', '/b3'] }, { origin: o, seats: { 'D15-s1': [(x) => { x.coverage = x.coverage.map((c) => ({ ...c, universe: 3, examined: 1, not_reached: ['install-2', 'install-3'] })) }] } })
  console.log('relaunch with three bundles, D15-s1 only: error', r.error || '-', 'open', JSON.stringify(r.out?.open['D15-s1'])?.slice(0, 200))
  out['a relaunch handed D15-s1 three bundles, it examined 1 of 3; its twin was not relaunched'] = at(await drive({ from: 'intake', debug_bundle: ['/b1', '/b2', '/b3'] }, { origin: o })) }
fs.writeFileSync(process.argv[3], JSON.stringify(out))
for (const [k, v] of Object.entries(out)) console.log(k, '\n   M1 row', JSON.stringify(v.D15?.coverage.M1 ?? v), '\n   M1 unfinished', JSON.stringify(v.D15?.unfinished.filter((u) => u.step === 'M1')))
const e = ledger0.D15; console.log('ledger D15 rounds', JSON.stringify(Object.fromEntries(Object.entries(e.rounds).map(([n, r]) => [n, Object.fromEntries(Object.entries(r.coverage ?? {}).map(([m, v]) => [m, v?.not_reached?.length ?? v]))]))).slice(0, 600))
