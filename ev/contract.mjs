import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
const [mod, dir] = process.argv.slice(2)
const C = await import(mod)
const git = (...a) => execFileSync('git', a, { encoding: 'utf8' })
const manifests = C.dependabotManifests(git('show', 'origin/main:.github/dependabot.yml'))
const commits = C.parseCommits(fs.readFileSync(`${dir}/commits.tsv`, 'utf8'))
const paths = fs.readFileSync(`${dir}/paths.txt`, 'utf8').split('\n').filter(Boolean)
const p = (o) => { const r = C.dependencyBumpProblems({ red: [], manifests, ...o }); return r.length ? r.map((x) => `  REFUSED ${x.slice(0, 420)}`).join('\n') : '  passes' }
console.log('this head, as pushed'); console.log(p({ paths, commits }))
console.log("after #4831 and #4870 merge (lock files and this pull request's own row left)")
console.log(p({ paths: paths.filter((x) => /requirements-|4782/.test(x)), commits: commits.filter((c) => c.author === 'dependabot[bot]' || c.sha.startsWith('7ace3c5a')) }))
console.log('control: the Dependabot commit alone')
console.log(p({ paths: paths.filter((x) => /requirements-/.test(x)), commits: commits.filter((c) => c.author === 'dependabot[bot]') }))
