// Reviewer-built. usage (from the tree's root): node depblock.mjs <policy_lint source to test> <policy_lint source holding the block>
// Runs only the Dependabot block of assertAcceptance over checkPrBody of the first file; prints its verdict.
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const [src, blockSrc] = process.argv.slice(2).map((p) => fs.readFileSync(p, 'utf8'))
const ls = blockSrc.split('\n'); const i = ls.findIndex((l) => l.includes("'dependabot-body.txt'")) - 1
let j = i; while (ls[j] !== '  }') j++
const block = ls.slice(i, j + 1).join('\n')
const tmp = path.resolve('tools/policy/_probe_' + process.pid + '.mjs')
fs.writeFileSync(tmp, src + `\nexport function __run(){ const ZERO='0'.repeat(40); const prepr=path.join(ROOT,process.env.PREPR_FIX); ${block}\nreturn 0 }\n`)
try { const m = await import(pathToFileURL(tmp)); console.log('RESULT block rc', m.__run()) } finally { fs.unlinkSync(tmp) }
