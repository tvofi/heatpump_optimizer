# R11-CARRY-UNTAUGHT-KEYING: #3369's keying question decided -- a recorded refusal

The question `R10-RCA-FRICTION-OTHER-FAMILY-P2.md` section 1 left open: should
`statsFamilies` (`tools/policy/policy_lint.mjs`) subtract declared-family
members from the derived `other (untaught)` family? Routed as R11-CARRY-LOOP-POLICY
carry 6 (R11-INTAKE-R10-RESIDUE carry 71).

**Merge base** `5b5d86ff383a44e8cb40b7a95c56aad619d40c66` (`origin/main`, 2026-12-02T17:30Z).

## 1. The carry reproduces

`node tools/policy/policy_lint.mjs --stats --since <tag>` at the base, the
`other (untaught) (family)` row (PRs / entries):

| window | row | over threshold 3 |
|---|---|---|
| `v10.1.10..origin/main` | 4 / 11 (of 15; ci-red, tests-red, test-red file their own) | yes |
| `v10.1.12..origin/main` | 4 / 11 (of 10; ci-red, tests-red file their own) | yes |
| `v10.1.14..origin/main` | 3 / 13 | yes |

## 2. The keying change moves nothing: refused

Rule: the untaught members are the `CENSUS\tverdict class` keys of a `--stats`
output not in `.claude/workflows/web-fix-wave.js`'s `VERDICT_CLASSES` literal
nor `merge`; a declared member is one in any `FRICTION_FAMILIES` `members` array.
Enumerator, run from the checkout root with the saved `--stats` outputs:

```js
// node probe.mjs stats-<tag>.txt ...
import fs from 'fs'
const src = fs.readFileSync('tools/policy/policy_lint.mjs', 'utf8')
const at = src.indexOf('const FRICTION_FAMILIES = [')
const fam = [...src.slice(at, src.indexOf(']\n', at) + 2).matchAll(/members: \[([^\]]*)\]/g)]
  .flatMap((m) => [...m[1].matchAll(/'([^']+)'/g)].map((x) => x[1]))
const lit = fs.readFileSync('.claude/workflows/web-fix-wave.js', 'utf8').match(/const VERDICT_CLASSES = \[([^\]]*)\]/)[1]
const taught = new Set([...lit.matchAll(/'([^']+)'/g)].map((x) => x[1]).concat(['merge']))
for (const f of process.argv.slice(2)) {
  const keys = [...fs.readFileSync(f, 'utf8').matchAll(/^CENSUS\tverdict class\t\d+\t\d+\t(.+)$/gm)].map((m) => m[1])
  const untaught = keys.filter((k) => !taught.has(k))
  const inDeclared = untaught.filter((k) => fam.includes(k))
  console.log(f, 'untaught members', untaught.length, 'in a declared family', inDeclared.length, JSON.stringify(inDeclared))
}
```

| window | untaught members | of them in a declared family |
|---|---|---|
| `v10.1.10` | 19 | 1 (`mutation-survivor`) |
| `v10.1.12` | 17 | 0 |
| `v10.1.14` | 13 | 0 |

Null control: the `v10.1.10` window holds a declared member, and the probe
prints it, so a zero is not the probe's blindness. Subtracting declared members
removes at most that one key's pull requests from one window and none from the
other two; the family stays over threshold where the change acts on nothing.
The change is refused.

## 3. The vocabulary ruling: refused

An untaught word that recurs already files its own line, and the family leaves
its pull requests out (#2410; `ci-red`, `tests-red`, `test-red` above). What
remains is the spelling dispersion `R10-RCA-OTHER-UNTAUGHT.md` section 6 item 1
refused to teach as noise; no window here adds a word over threshold that
does not already file. Teaching words adds grammar the wave and
`fix-review.md` must carry, against no recurrence the lane does not already
count.

## 4. Disposition

#3369 stays open as the family's standing drift signal: `tools/policy/friction_issues.mjs`
edits an open issue of the exact title in place and files a new one when the
match is closed (`decide`, unless that window is already disposed), so closing
it is what re-files it each tag. Cost zero; nothing is built. Under loop card L8 the family
is read once at round end, with the rest of machinery friction.
