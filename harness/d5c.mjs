const { drive, finding } = await import('./drive_c.mjs')
const ids = [3,4,5,6,7,8,9,10].map((n) => `D5-s${n}`)
const z = (id) => [(r) => { r.coverage = r.coverage.map((c) => c.step === 'D5.M4' ? c : { ...c, universe: 0, examined: 0 }); r.findings = [{ ...finding(id, 1), step: 'D5.M4' }] }]
const seats = Object.fromEntries(ids.map((i) => [i, z(i)]))
const p = (t, r) => console.log(t, '| missing', JSON.stringify(r.out?.missing), '| open', JSON.stringify(Object.keys(r.out?.open ?? {})), '| intake ran', r.accepted !== null, '| D5 findings accepted', r.accepted?.filter((x) => x.startsWith('D5')).length ?? 0, '| D5-s3 dispatched', r.n['D5-s3'], r.error)
p('one launch', await drive({}, { seats })); p('deferred', await drive({ defer: ids }, { seats }))
