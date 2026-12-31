Lists done: keep 2307, tag 7755, delete 818

Snapshot: one `git ls-remote --heads origin` of 10880 lines. Nothing was deleted and no tag was created.

## Read before acting on the lists

1. **The four-branch rule is not met.** KEEP holds 2307 refs. The brief's keep rules require them; only 205 are kept for the r13 name alone. The largest groups are `inbox/*`, branches moved in the last 24 h (round 12 ran until today) and cited refs. Re-run after the 24 h window has passed to shrink it; `inbox/*` and cited refs stay until their rule or citation changes.
2. **Deleting `claim/q12/*` alone would re-issue finished jobs.** 1323 claim refs in TAG-THEN-DELETE or DELETE belong to jobs still listed on `dispatch/q12-haiku|opus|sonnet` (all kept). `claim.sh` treats a job as free when its claim ref is absent. Remove the queue files, or delete the queues first, before deleting these.
3. Open pull request at the snapshot: #5036.

## KEEP by rule

| rule | refs |
|---|---|
| inbox/* (named in the brief) | 1117 |
| moved-24h | 481 |
| r13-name | 205 |
| cited by name on main | 172 |
| named by the r13 roster or an open PR | 109 |
| cited by commit sha | 94 |
| job-claimed-since-12-31-or-open | 67 |
| prune_refs keep rule | 59 |
| open-job-queue | 2 |
| main | 1 |

## Controls

- C1: KEEP + TAG-THEN-DELETE + DELETE = 10880 = ls-remote lines; missing 0, extra 0 (compared line for line).
- C2: r13 names outside KEEP: 0. C3: names listed twice: 0.
- C4: 40 random TAG-THEN-DELETE tips: 40 of 40 not ancestors of main. 40 random DELETE tips: 40 of 40 ancestors of main. DELETE holds no `tag=` row: no branch left on origin has an archive tag at its own sha outside main's history.
- Proposed tag names: no directory/file clash with existing or other proposed tags; none refused by ref_privacy.
- 83 `probe/ci-*`, `ciproxy/*`, `verdict/*` refs of PRs 4975-5035 stand first in TAG-THEN-DELETE; 1 more is in KEEP.

## prune_refs.py --lossless --dry-run (same snapshot, r13 roster)

- Its 851 deletions: 818 are my DELETE. 32 are tips in main that I keep (moved-24h, job claimed today, r13 name, prune young tip). 1, `fix/r12-d2-combi-v1133`, has content on main but its tip is not reachable, so it is TAG-THEN-DELETE here.
- Its keeps that I list in TAG-THEN-DELETE: 7754, all `keep-unproven-unmerged`. The lossless arm never deletes an unmerged tip; this list archives it as a tag first, which is the owner's rule.

## Judgement calls

- "Moved in the last 24 h" and tip age use the committer date; push time is not on the ref.
- The rule "every other ref a tool reads or writes" was applied to fixed ref names only (toolchain/*, heartbeat/*, dispatch/agy-cloud-queue, the q12 queues and comms-r12, cloud-telemetry, which is not on origin). Per-job families a tool builds by name (verdict/*, handoff/*, ciproxy/*) follow the other rules.
- "A job still open" = claimed since 2026-12-31T00:00Z, or listed on a q12 queue with no claim ref.
- A commit cited by sha and reachable from several branches keeps one of them.

## CITED-TAGS.txt

54 cited archive tags do not exist: 51 have a branch tip on origin with that name; 3 are `not found` (they look like placeholders: `archive/fix/x`, `archive/handoff/audit-r9`, `archive/probe/rev`).

## Possibly unshipped product changes (UNSHIPPED.txt)

51 `handoff/*` tips carry a `custom_components/` patch whose patch-id is not on main and whose merge with main would still change the product or conflicts. This is a candidate list, not proof: a squash, rebase or superseding round changes the patch-id. 28 match no roster group by name; the rest:

- no roster group matched: 28 ref(s), e.g. `handoff/fix-r12-pr4953-r3`
- R12-OWNER-CIRCULATION-PLANNING (r12: done): 3 ref(s), e.g. `handoff/r12-owner-circulation-planning`
- R12-OWNER-DISINFECTION-CYCLE (r13: not-started): 3 ref(s), e.g. `handoff/fix-r12-owner-disinfection-cycle-r8`
- R12-SEAM-kernel-time (r12: done): 3 ref(s), e.g. `handoff/r12-seam-kernel-time-r3`
- R12-OWNER-EMITTER-P3 (r12: done): 2 ref(s), e.g. `handoff/r12-owner-emitter-p3`
- R12-MOVE-M6-SOLVE-FRAME (r12: done): 1 ref(s), e.g. `handoff/r12-move-m6-solve-frame`
- R12-NZONE-CARD-DOCS (r13: not-started): 1 ref(s), e.g. `handoff/r12-nzone-card-docs`
- R12-NZONE-SCHEMA (r12: done): 1 ref(s), e.g. `handoff/r12-fix-nzone-schema-r2`
- R12-OWNER-ASSISTANT-GUIDE (r13: not-started): 1 ref(s), e.g. `handoff/r12-owner-assistant-guide-p0`
- R12-OWNER-CARD-MODULES (r12: done): 1 ref(s), e.g. `handoff/r12-owner-card-modules`
- R12-OWNER-NIGHT-MINIMUM (r12: done): 1 ref(s), e.g. `handoff/r12-owner-night-minimum`
- R12-OWNER-POWER-SWITCH-ON-STOP (r12: done): 1 ref(s), e.g. `handoff/r12-owner-power-switch-on-stop`
- R12-OWNER-SLOW-DEVICE-FALLBACK (r12: done): 1 ref(s), e.g. `handoff/r12-owner-slow-device-fallback`
- R12-SEAM-actuation-release (r12: done): 1 ref(s), e.g. `handoff/r12-seam-actuation-release`
- R12-SIMPLIFY-P09 (r13: not-started): 1 ref(s), e.g. `handoff/r12-simplify-p09`
- R12-SIMPLIFY-P09-SHORTFALL (r12: done): 1 ref(s), e.g. `handoff/r12-simplify-p09-shortfall`
- R12-SIMPLIFY-P14 (r12: done): 1 ref(s), e.g. `handoff/r12-simplify-p14`

## Commands

`commands/prs.py`, `commands/cls.py`, `commands/ver.py`, run from the repository root with `$HOME` holding `heads.txt` (`git ls-remote --heads origin`), `tags.txt` (`git ls-remote --tags origin`), `prs.json` (prs.py) and `r13.json` (the r13 roster from `origin/handoff/audit-r13-roster`), and `$HOME/out/` for the lists.
