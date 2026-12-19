// stamp_gate_probe.mjs SCRIPT -- drive a web-stamp.js body with stubbed agent(): the main-gate agent answers
// {green:false}; print how many agents ran after the gate (0 = the gate refused, >0 = it stamped past a red main).
import fs from 'node:fs'
const src = fs.readFileSync(process.argv[2], 'utf8')
const i = src.indexOf('export const meta'), j = src.indexOf('\n}\n', i)
const body = src.slice(0, i) + src.slice(j + 3)
const calls = []
const agent = async (prompt, o) => { calls.push(o?.label); return o?.label === 'main gate' ? { green: process.env.GREEN === '1' } : { landed: true, stamped: true, pr: 1 } }
const AsyncFunction = (async () => {}).constructor
const fn = new AsyncFunction('agent', 'log', 'phase', 'parallel', 'args', body)
await fn(agent, () => {}, () => {}, async (xs) => Promise.all(xs.map((f) => f())), { repo: 'o/r', title: 't', wave: 1, merged: [{ sha: 'abc' }] })
const after = calls.slice(calls.indexOf('main gate') + 1)
console.log(`RESULT agents_after_red_gate=${after.length} calls=${JSON.stringify(calls)}`)
