// Preload for policy_lint_envmatrix.mjs (site_mutants.py, ENVMATRIX_REPLAY=<dir>): records each `node policy_lint...` child's
// status and output once and replays it, because a mutant changes only the driver and every such child is then identical.
// git runs for real. Keyed on arguments and directory with the work path removed, and the call's ordinal under that key.
const cp = require('node:child_process'), fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto')
const dir = process.env.ENVMATRIX_REPLAY
if (dir && /policy_lint_envmatrix\.mjs$/.test(process.argv[1] || '')) {
  const real = cp.execFileSync, seen = {}
  const strip = (x) => String(x).split(process.argv[3]).join('<WORK>').split(process.argv[2]).join('<SRC>')
  cp.execFileSync = (cmd, args = [], opts = {}) => {
    if (cmd !== 'node') return real(cmd, args, opts)
    const env = opts.env || process.env
    const k0 = JSON.stringify([args.map(strip), strip(opts.cwd || ''), ['GITHUB_TOKEN', 'GH_TOKEN', 'GITHUB_BASE_REF', 'GITHUB_EVENT_NAME'].map((v) => !!env[v])])
    seen[k0] = (seen[k0] || 0) + 1
    const f = path.join(dir, crypto.createHash('sha256').update(k0 + seen[k0]).digest('hex').slice(0, 24) + '.json')
    if (!fs.existsSync(f)) {
      let r
      try { r = { status: 0, stdout: real(cmd, args, opts) } } catch (e) { r = { status: e.status, stdout: String(e.stdout || ''), stderr: String(e.stderr || ''), message: e.message } }
      fs.writeFileSync(f + '.' + process.pid, JSON.stringify(r)); fs.renameSync(f + '.' + process.pid, f)
      fs.appendFileSync(path.join(dir, 'log'), 'record ' + k0 + '\n')
    }
    const r = JSON.parse(fs.readFileSync(f, 'utf8'))
    if (r.status === 0) return r.stdout
    throw Object.assign(new Error(r.message), { status: r.status, stdout: r.stdout, stderr: r.stderr })
  }
  require('node:module').syncBuiltinESMExports()
}
