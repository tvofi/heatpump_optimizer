Bumps dompurify from 3.4.18 to 3.5.1 in tools/site/package-lock.json (runtime, transitive through mermaid 12.3.0). Dependabot alert 149 (high), advisory GHSA-hrxw-jjj6-2g2j: affected dompurify < 3.5.0, first patched version 3.5.0. The change is the lockfile's `node_modules/dompurify` entry (version, resolved URL, integrity) and nothing else; package.json is unchanged. Supersedes #4072 (dependabot): the lockfile diff is byte-identical to `gh pr diff 4072`.

## Head

c66347fd0e5cc04b637296291b8894c39bc245f0

## Mutation proof

n/a: a lockfile version bump has no code path to break. The detector is the audit itself: with the lockfile at 3.4.18 `npm audit --omit=dev` in tools/site lists dompurify; at 3.5.1 it reports 0 vulnerabilities.

## Null control

The unmodified tree resolves dompurify 3.4.18 (below 3.5.0, the alert's affected range).

## Figures

`none`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
