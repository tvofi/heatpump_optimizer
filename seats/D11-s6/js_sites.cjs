// Helper of site_mutants.py: refusal sites of one .mjs file through node's bundled acorn.
// Run: node --expose-internals js_sites.cjs FILE SELFTEST_RANGES_JSON  -> JSON [{line,start,end,repl,kind,fn}]
const acorn = require('internal/deps/acorn/acorn/dist/acorn')
const fs = require('fs')
const [file, ranges] = [process.argv[2], JSON.parse(process.argv[3] || '[]')]
const src = fs.readFileSync(file, 'utf8')
const ast = acorn.parse(src, { ecmaVersion: 'latest', sourceType: 'module', locations: true, allowHashBang: true })
const SINK = /bad|err|prob|fail|refus|find|viol|miss|out$|issue|why|reason|dead|stale|orphan|drift|hits/i
const FN = /^(add|bad|die|fail|refuse|finding|report|problem|err)$/i
// `void 0`, never `(void 0)`: with no semicolon before it the parenthesis would call the previous line
const out = []
const nm = n => !n ? '' : n.type === 'Identifier' ? n.name : n.type === 'MemberExpression' ? nm(n.property) : ''
const nz = n => n && n.type === 'Literal' && typeof n.value === 'number' && n.value !== 0
const txt = n => src.slice(n.start, n.end)
function put (n, repl, kind, fn) {
  const line = n.loc.start.line
  if (!ranges.some(([a, b]) => line >= a && line <= b)) out.push({ line, start: n.start, end: n.end, repl, kind, fn })
}
function walk (n, fn, parent) {
  if (!n || typeof n.type !== 'string') return
  let f = fn
  if (/Function/.test(n.type)) f = (n.id && n.id.name) || (parent && parent.type === 'VariableDeclarator' ? nm(parent.id) : fn)
  if (n.type === 'CallExpression') {
    const c = n.callee
    if (c.type === 'MemberExpression' && nm(c.property) === 'push' && SINK.test(nm(c.object))) put(n, 'void 0', 'push', f)
    else if (c.type === 'Identifier' && FN.test(c.name)) put(n, 'void 0', 'call-' + c.name, f)
    else if (txt(c) === 'process.exit' && n.arguments[0] && !(n.arguments[0].type === 'Literal' && n.arguments[0].value === 0)) put(n, 'process.exit(0)', 'exit', f)
  } else if (n.type === 'ThrowStatement') put(n, '{}', 'throw', f)
  else if (n.type === 'ReturnStatement' && n.argument) {
    const a = n.argument
    if (nz(a)) put(n, 'return 0', 'return-nonzero', f)
    else if (a.type === 'ArrayExpression' && a.elements.length && a.elements[0] && ['ObjectExpression', 'TemplateLiteral'].includes(a.elements[0].type)) put(n, 'return []', 'return-list', f)
    else if (a.type === 'ObjectExpression') {
      const p = a.properties.find(q => q.key && nm(q.key) === 'ok' && q.value && q.value.value === false)
      if (p) put(p.value, 'true', 'ok-false', f)
    }
  }
  for (const k of Object.keys(n)) {
    const v = n[k]
    if (Array.isArray(v)) v.forEach(x => walk(x, f, n)); else if (v && typeof v === 'object' && k !== 'loc') walk(v, f, n)
  }
}
walk(ast, '<top>', null)
// acorn offsets are UTF-16 units; hand back code-point offsets for python
const cp = i => Array.from(src.slice(0, i)).length
console.log(JSON.stringify(out.map(s => ({ ...s, start: cp(s.start), end: cp(s.end) }))))
