// usage: node probe.mjs <tree>: how two reports of one seat become one, and what no-bundle writes into the ledger
import fs from 'node:fs'
const { drive, finding } = await import('./drive.mjs')
const S = 'D3-s1', B = 'B14'
const f = (n, t, x = {}) => ({ ...finding(S, n), title: t, ...x })
const short = (...fs_) => (r) => { r.coverage[0] = { ...r.coverage[0], examined: 1, not_reached: ['left'] }; r.findings = fs_ }
const whole = (...fs_) => (r) => { r.findings = fs_ }
const bad = (...fs_) => (r) => { r.coverage[0].examined = 1; r.findings = fs_ }
const L = { box: B, left: { [S]: ['left'] } }
const got = (o) => o[B].reports[S].findings.map((x) => `${x.id.slice(-2)}=${x.title}${x.renumbered_from ? `(from ${x.renumbered_from.slice(-2)})` : ''}`).join(' | ')
const intake = async (o) => { const r = await drive({ from: 'intake' }, { origin: o }); return (r.accepted ?? []).filter((i) => i.startsWith(S + '-')).join(',') + (r.error ? ' ERR ' + r.error : '') }
const seq = async (t, firstReport, ...runs) => {
  let o = (await drive({}, { seats: { [S]: [firstReport] } })).origin
  console.log(`\n${t}\n  first run : ${got(o)}`)
  for (const p of runs) { const r = await drive(L, { origin: o, seats: { [S]: p } }); console.log(`  relaunch  : ${got(o)}${r.error ? ' ERR ' + r.error : ''}`) }
  console.log('  at intake :', await intake(o))
}
await seq('N null: same finding returned unchanged, twice', short(f(1, 'A')), [short(f(1, 'A'))], [whole(f(1, 'A'))])
await seq('P two different findings numbered 01', short(f(1, 'A')), [whole(f(1, 'B'))])
await seq('W1 one finding, title reworded by the relaunch', short(f(1, 'A')), [whole(f(1, 'A, reworded'))])
await seq('W2 reworded on each of three relaunches', short(f(1, 'A')), [short(f(1, 'A2'))], [short(f(1, 'A3'))], [whole(f(1, 'A4'))])
await seq('R1 a renumbered finding, the seat repeats its own report', short(f(1, 'A')), [short(f(1, 'B'))], [short(f(1, 'B'))], [short(f(1, 'B'))], [whole(f(1, 'B'))])
await seq('R2 the relaunch keeps all: 01 A, 50 B', short(f(1, 'A')), [short(f(1, 'B'))], [whole(f(1, 'A'), f(50, 'B'))])
await seq('S1 same id, step, title; other content (claim)', short(f(1, 'A', { claim: 'old claim' })), [whole(f(1, 'A', { claim: 'a different claim' }))])
await seq('S2 same finding under a new id', short(f(1, 'A')), [whole(f(2, 'A'))])
await seq('D one report uses 01 twice, relaunch repeats one', short(f(1, 'A'), f(1, 'C')), [whole(f(1, 'A'))])
await seq('T retry inside a relaunch, both 01', short(f(1, 'A')), [bad(f(1, 'B')), whole(f(1, 'C'))])
// first launch: retry with a reworded title, and what the retry prompt carries
{ const r = await drive({}, { seats: { [S]: [bad(f(1, 'A')), whole(f(1, 'A, reworded'))] } }); console.log('\nretry, reworded:', r.accepted.filter((i) => i.startsWith(S + '-')).join(','))
  const p = r.calls.filter((c) => c.label === S)[1].prompt; console.log('  retry prompt names kept ids and titles:', /repeat one only under its own id and title/.test(p))
  const o = (await drive({}, { seats: { [S]: [short(f(1, 'A'))] } })).origin; const q = (await drive(L, { origin: o, seats: { [S]: [whole(f(1, 'A'))] } })).calls.find((c) => c.label === S).prompt
  console.log('  relaunch prompt names kept ids and titles:', /repeat one only under its own id and title/.test(q), '; gives the title A:', q.includes('"title":"A"')) }
// what an ungated/no-bundle round writes for D15
{ const extra = (r) => { r.unfinished = [{ step: 'D15.M1', what: 'the synthetic rehearsal crashed' }]; r.findings = [] ; r.coverage = r.coverage.map((c) => ({ ...c, universe: 1, examined: 0, not_reached: ['install-1'] })) }
  const r = await drive({}, { seats: { 'D15-s1': [extra] } }); const ip = r.calls.find((c) => c.label === 'intake')?.prompt ?? ''
  const at = ip.indexOf('"D15":{"coverage"'); console.log('\nintake prompt D15 excerpt:', ip.slice(at, at + 200), '...'); const u = [...ip.matchAll(/\{"step":"M1","what":"[^"]*"\}/g)].map((m) => m[0]); console.log('M1 unfinished rows written:', u.join('\n  ')) }
