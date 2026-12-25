# RCA: recurring friction `frugal-routing` (#4606)

Date: 2026-12-21. Key covered: `frugal-routing`.

## Cause

An external session-harness inline-read guard (outside this repository)
refused inline reads/searches past a per-prompt threshold (reported in
`dev/audit/rca/r11-friction-families/fixer-friction-A.txt` and
`fixer-friction-B.txt` on PRs #4237 and #4338, plus #4038, #4221, #4321).
Repository files and scripts cannot read or modify that caller-side setting.

## Process state: (d)

Process state: (d) preconditions changed outside the repository. The
repository's fixer workflow assumes direct reads of files and logs; the
external session guard capped inline reads per prompt and required delegating
reads to subagents.

## Class search

`dev/audit/rca/r11-friction-families/agg.txt` counts 5 distinct PRs for
`frugal-routing` (plus 1 for `frugal-routing-guard` in `stats-A.txt`: #3724).
D11 intake counted 3 PRs (#4237, #4321, #4338) in its window.
No tracked file under `tools/`, `.github/`, or `dev/governance/` enforces an
inline-read cap.

## Cost test

- Standing cost of an in-repo countermeasure: not applicable; the guard does
  not live in this repository, so no tracked check or edit can disable or alter
  it. Adding a new reminder or lint rule would add recurring tokens without
  removing the guard.
- Defect cost per occurrence: extra subagent dispatches during reads/polls in
  5 PRs (`agg.txt`: 3 in `stats-A.txt`, 2 in `stats-B.txt`).

## Countermeasure (recorded refusal)

No countermeasure built (refused): the guard is external to the repository.
Adjustment, if desired, belongs in the caller's session configuration rather
than in repository code or policy.
