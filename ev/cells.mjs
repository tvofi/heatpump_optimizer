// Reviewer's probe: record state (recorded, declared, neither) x live read (carried same, carried changed, omitted).
import { pathToFileURL } from 'node:url'
const { requiredContextsDrift } = await import(pathToFileURL(process.argv[2] + '/tools/policy/counts.mjs').href)
const log = console.log
const B = [{ actor_type: 'DeployKey', bypass_mode: 'always' }]
const base = { id: 1, name: 'n', enforcement: 'active' }
const live = { carried: { ...base, bypass_actors: B }, changed: { ...base, bypass_actors: [] }, omitted: base }
const rec = { recorded: [{ ...base, bypass_actors: B }, undefined], declared: [base, { 1: ['bypass_actors'] }], neither: [base, undefined] }
for (const [r, [obj, un]] of Object.entries(rec)) for (const [l, o] of Object.entries(live)) {
  const said = []; console.log = (s) => said.push(s)
  const f = requiredContextsDrift('f', { contexts: ['gate'], rulesets: [1], ruleset_objects: { 1: obj }, ruleset_unrecorded: un },
    { contexts: ['gate'], rulesets: [1], objects: { 1: o } })
  console.log = log
  log(`${r}/${l}: errors=${f.filter((x) => x.severity === 'error').length} skips=${said.length}`)
}
