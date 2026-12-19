const m = await import(process.cwd() + '/tools/policy/policy_lint.mjs')
const b = m.blockClasses()
console.log(b.length, JSON.stringify(b))
