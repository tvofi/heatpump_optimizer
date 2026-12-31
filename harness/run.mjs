const { drive, finding } = await import('./drive.mjs')
const show = (t, r) => console.log(`${t}\n   error=${r.error || '-'} missing=${JSON.stringify((r.out?.missing??[]).slice(0,4))}#${r.out?.missing?.length} open=${JSON.stringify(r.out?.open)} accepted=${JSON.stringify(r.accepted)} dispatched=${JSON.stringify(Object.fromEntries(Object.entries(r.n).filter(([k]) => /D3-s1|D15-s1$/.test(k))))}`)
const S = 'D3-s1', B = 'B14'
const short = (r) => { r.coverage[0] = { ...r.coverage[0], examined: 1, not_reached: ['left'] }; r.findings = [finding(S, 1)] }
const whole = (k) => (r) => { r.findings = k.map((n) => finding(S, n)) }
const bad = (r) => { r.coverage[0].examined = 1; r.findings = [finding(S, 2)] }          // counts do not close
const both = (r) => { r.unfinished = [{ step: r.coverage[0].step, what: 'gate not run' }]; r.findings = [finding(S, 1)] }
const zero = (r) => { r.coverage[0] = { ...r.coverage[0], universe: 0, examined: 0 }; r.findings = [finding(S, 1)] }
const G = async (origin, x = {}) => drive({ from: 'intake', ...x }, { origin })
show('0 whole round, one launch (null)', await drive({}))
show('1 short, one launch, later dispatch null', await drive({}, { seats: { [S]: [short, null] } }))
show('2 closed+unfinished, re-run null', await drive({}, { seats: { [S]: [both, null] } }))
show('3 closed+unfinished twice', await drive({}, { seats: { [S]: [both] } }))
show('4 universe 0, re-run null', await drive({}, { seats: { [S]: [zero, null] } }))
show('5 counts unclosed, re-run null', await drive({}, { seats: { [S]: [bad, null] } }))
show('6 closed+unfinished, seat deferred, re-run null', await drive({ defer: [S] }, { seats: { [S]: [both, null] } }))
const boxes = Object.keys(JSON.parse(JSON.stringify((await drive({}, { seats: { [S]: [short] } })).origin)))
console.log('one launch with a short seat wrote boxes', boxes.length)
for (const reading of ['reports', 'object']) {
  const first = async () => { const origin = (await drive({}, { seats: { [S]: [short] } })).origin; return origin }
  let o = await first(); const twinBefore = !!o[B].reports[S + '-twin']
  let r = await drive({ box: B, left: { [S]: ['left'] } }, { origin: o, reading, seats: { [S]: [null] } })
  show(`[${reading}] 7a relaunch returns null: box`, r); console.log('   branch holds', Object.keys(o[B].reports), 'missing', o[B].missing, 'twin before', twinBefore)
  show(`[${reading}] 7b then intake`, await G(o))
  o = await first(); r = await drive({ box: B, left: { [S]: ['left'] } }, { origin: o, reading, seats: { [S]: [bad] } })
  show(`[${reading}] 8a relaunch refused twice: box`, r); show(`[${reading}] 8b then intake`, await G(o))
  o = await first(); r = await drive({ box: B, left: { [S]: ['left'] } }, { origin: o, reading, seats: { [S]: [whole([3])] } })
  show(`[${reading}] 9a relaunch whole but drops finding 01: box`, r); show(`[${reading}] 9b then intake`, await G(o))
  o = await first(); await drive({ box: B, left: { [S]: ['left'] } }, { origin: o, reading, seats: { [S]: [(r) => { short(r); r.findings.push(finding(S, 3)) }] } })
  await drive({ box: B, left: { [S]: ['left'] } }, { origin: o, reading, seats: { [S]: [whole([1, 3, 4])] } })
  show(`[${reading}] 10 two relaunches, then intake`, await G(o))
}
// two boxes, relaunched one after the other with the round's whole \`open\`
{ const T = 'D1-s1'; const cut = (id) => (r) => { r.coverage[0] = { ...r.coverage[0], examined: 1, not_reached: ['l'] }; r.findings = [finding(id, 1)] }
  const a = await drive({}, { seats: { [S]: [cut(S)], [T]: [cut(T)] } }); const o = a.origin; const before = JSON.parse(JSON.stringify(o))
  console.log('open', JSON.stringify(a.out.open))
  const touched = []
  for (const b of Object.keys(o)) { const r = await drive({ box: b, left: a.out.open }, { origin: o, seats: { [S]: [whole([1, 2])], [T]: [(r) => { r.findings = [finding(T, 1), finding(T, 2)] }] } }); touched.push(`${b}:${r.error || Object.keys(r.n).join('+')}`) }
  console.log(touched.join(' | '))
  const diff = []; for (const b in o) for (const k of new Set([...Object.keys(o[b].reports), ...Object.keys(before[b].reports)])) if (JSON.stringify(o[b].reports[k]) !== JSON.stringify(before[b].reports[k])) diff.push(k)
  console.log('entries changed', diff); show('11 two boxes relaunched, intake', await G(o)) }
show('12 quiet window returns null after a short seat', await (async () => { const r = await drive({}, { seats: { [S]: [short] }, quiet: null }); console.log('   evidence boxes', Object.keys(r.origin).length); return r })())
show('13 twin survivor ungated', await drive({}, { quiet: { quiet_path: 'q', d3_confirmed: [], ungated: [{ mutant: 'm', finding_id: 'D3-s1-71' }] } }))
