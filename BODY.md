Six reviewed changes of round 12 to tools, tests and records: two unused tools removed and the old rounds' state documents archived, the Antigravity rule text moved to one file, a root-cause record for the learned-setting faults, a faster and more exact architecture score, and tests that settle more of the ledger of surviving mutants. No file of the integration changes.

Refs #4700

## What a user sees change

Nothing. No file under `custom_components/` differs from batch F.

## What it holds

| item | reviewed sha | its body | verdict |
|---|---|---|---|
| stateless moves | `19889418b74263b871034e922b1dbd77d62ee308` | `handoff-body/r12-stateless-moves` at `c101477b4e62` | `probe/pre-stateless-moves-19889418-local` at `d8d9d0fae92b` |
| platform rules | `8d8c15c19f45e12b1ed79b27c66f688f36b7712f` | `handoff-body/r12-platform-rules` at `645cbada84ef` | `probe/pre-platform-rules-8d8c15c1-local` at `90dee53f62a0` |
| learned-setting root cause | `06b41ffbb37e9d6f70649ea49dd13dced30893ae` | none; the record is the diff | `probe/pre-rca-learned-setting-06b41ffb-local` at `b57287a25fb3` |
| the score's hub writes and literal copies | `7d02d97e931f057a7ad031c0afaaba842b19333f` | `handoff-body/r12-archscore-c15-speed` at `3f0f51ed8ff3` | `probe/pre-archscore-c15-speed-7d02d97e-local` at `e8e90992de10` |
| the score's time | `bf4db539b6a5db7b4ae60ccb850a41a5bce5fd7b` | `handoff-body/r12-archscore-c15-time` at `7e78fbf94b9a` | `probe/pre-archscore-c15-time-bf4db539-local` at `ac8249d4efb0` |
| ledgered survivors, part 2 | `8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8` | `handoff-body/r12-ledgered-survivors-p2` at `4d2192c58d09` (it names `24e881b9`; one test commit follows) | `probe/pre-ledgered-survivors-p2-8e5be100-local` at `f28c23b9cea4` |

Batch F (#4935) is on main; this head holds it through `abdbc16458d5`, so read the diff against main.

The survivor register `tests/mutation_survivors.json` holds 344 rows on main `959b258ff49d`, 339 on batch F and 215 here. Part 2's own body counts 217 left of this kind; `dhw_learning.py` anchors `d186cb3a` and `f91e5d03`, which it settles beside the register's rows, take the joined count to 215.

The stateless move leaves one reader behind: `plan_phases.discover` still looks only in `dev/programme/round<N>/phases.json`, so it returns nothing for round 11, whose file is now in the archive. R12-CLOSEOUT-CLEANUP carries it.

One commit on the join gives D6 the file that platform-rules adds, `tools/policy/platform_antigravity.md`, in seat s3 of `dev/audit/config/scopes.json`; `check_scopes.py` refused the head without it and passes now.

Once batch F is on main, pull requests are scored with F's score tool. This batch's two score changes are still wanted there: F's repair of the hub-write count takes minutes where main's tree did not need it, and `7d02d97e` with `bf4db539` cut that time.

## Head

caae0c237afcb494f33e333465153ef1a6e18062

## Mutation proof

Each member's proof stands in its own body and verdict, at the reviewed sha above. The joins add no line of their own to a script or a tool.

## Null control

As the mutation proof: each member's control stands in its own body and verdict. No file under `custom_components/` differs from batch F.

## Figures

The score's time change gives the same value in all 222 cases and on the pin (`ciproxy/archtime-7d02d97e-bf4db539`, old against new by `cmp`), and `tests/arch_score.py` passed 654 of 654 checks there.

## Red checks

`governance / wave-script`, step "Drive the wave script's branching", and `gate` with it, is red by construction. The job first restores `tools/policy/check-wave-script.mjs` from the base commit, and the base copy drives `.claude/workflows/web-decomp-stage.js`, which this head deletes (commit `e5f88abab74`; the owner ordered the removal of unused tools on 2026-12-25), so it stops with `ENOENT` on that file. The head's own copy of the check passes, 329 of 329. A box run of the job's steps on `25e21cba8e3` read the same failure (`ciproxy/batch-tools2-25e21cba-whole`). No cheaper detector is owed: the check can be run in a branch against the base copy. CI has not read this head. The CODEOWNERS step of `governance / policy-docs` passes at this head.


## Forward-carry

none beyond the members' own, which stand in their bodies; the stale `plan_phases.discover` reader above is on the round 12 roster for R12-CLOSEOUT-CLEANUP.

## Friction

none

## Approval

Pending the approving review of `@tvofi` for the code-owned files in the diff, among them `tools/audit/archscore/calibration/expected.json` and `tests/arch_score.py`. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
