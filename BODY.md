Record beat after the v10.2.5 stamp (53a7d0b2c4, stamped --no-flush --allow-rowless): the 12 rowless merges. No code, no pull request, no per-PR delivery row. Measured 2026-12-09 at origin/main 53a7d0b2c4377239a35341e4a17fb4f36a944d29; roster `handoff/audit-r11-roster` read at ef4b31033c (before) and c292edf1d2 (after, the tip this seat last pushed).

## Record

| pr | merge sha | group | resume before -> after | roster commit | #3394 line |
|---|---|---|---|---|---|
| #4190 | 584a1f9aabf59a3c1dfdf6ef713a68c46e4186c9 | R11-TOOLCHAIN-FRESHNESS | carries-open, commit 9cd3b1e48e (#4117), pr 4117, 6 carries unmarked -> done, commit 584a1f9aab, pr 4190, 0 unmarked | 51bcfb14f0, 5a0d7e4fe4, 6aa70156a7, 3724c1bad0, ec8f16ecc2, 8c86ec6f5b, bdd9fc138b, c292edf1d2 | `Merged #4190 584a1f9aabf59a3c1dfdf6ef713a68c46e4186c9 (R11-TOOLCHAIN-FRESHNESS). Closed issues: none. Leaves #3394 open.` |
| #4136 | 02e8a1e9aef087469804d2d2418d94381857afa9 | R11-D12-no-indoor-learners | in-progress, commit null, 1 unmarked -> done, commit 02e8a1e9ae, 0 unmarked | 8d7545a749, e76392cba2 | `Merged #4136 02e8a1e9aef087469804d2d2418d94381857afa9 (R11-D12-no-indoor-learners). Closed issues: none. Leaves #3394 open.` |
| #4191 | e9204b7a53b38aa4a697da3da65abbbe5bda1188 | R11-CI-RATE-BUDGET-P2 | in-progress, commit absent -> done, commit e9204b7a53 | 7779416f97 | `Merged #4191 e9204b7a53b38aa4a697da3da65abbbe5bda1188 (R11-CI-RATE-BUDGET-P2). Closed issues: none. Leaves #3394 open.` |
| #4174 | b1c63d0f56ec6beac2b60a2752ac5e29b76400b7 | R11-REINTAKE-dhw-seeds | in-progress, commit null, 4 unmarked -> carries-open, commit b1c63d0f56, 1 unmarked | d8d3094868, b5d101dae0, dc2d2f9795, b8aa896e94 | `Merged #4174 b1c63d0f56ec6beac2b60a2752ac5e29b76400b7 (R11-REINTAKE-dhw-seeds). Closed issues: none. Leaves #3394 open.` |
| #4162 | 1f49ccbd731888ea40cc4d30ca4cab536f501831 | R11-MUTPIN-manual-plan | in-progress, commit null -> done, commit 1f49ccbd73 | 9832930481 | posted |
| #4187 | da79d963bd995cd96da09a6e7fd453440a066291 | R11-PROMPT-CACHE | done, commit da79d963bd (matches) -> unchanged | none | posted |
| #4189 | d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4 | R11-MUTPIN-optimizer | done, commit d6da72aa8c (matches) -> unchanged | none | posted |
| #4170 | f2a3169d89d66f764ceba209680bf5c5fc6ef2ad | R11-SEAM-store-cells-loaders | carries-open, commit f2a3169d89 (matches) -> unchanged | none | posted |
| #4169 | 14c9247afee4d13e9444d694b70cf3480c39948b | R11-REINTAKE-card-slot-floor | done, commit 14c9247a (matches) -> unchanged | none | posted |
| #4161 | 8b023e8b73907efbade5cc9d05cd153bf9708d68 | R11-MUTPIN-narrative | done, commit 8b023e8b73 (matches) -> unchanged | none | posted |
| #4180 | 436c55a4913155fc251a3926521774a4dda3fc29 | R11-OUTSIDE-RUNS-RESIDUE | carries-open, commit 436c55a491 (matches) -> unchanged | none | posted |
| #4188 | 8ce7daeccd8a3be96775732c83effaf88c0676f4 | R11-HOTFIX-CI-RATCHET-D09 | done, commit 8ce7daeccd (matches) -> unchanged | none | posted |

Group rule: `record_beat.resolve_group` (branch, else `resume.pr`); #4190's branch `fix/r11-toolchain-freshness-p2-pr` matched no group and its `resume.pr` read 4117, so postmerge rendered `(no-group)` before the edit; its body names itself part B, carry da3c93c4 of R11-TOOLCHAIN-FRESHNESS, so `resume.pr` was set to 4190 and the dry-run re-rendered with the group (line above).

## Carry marks landed (from each body's carry lines)

- R11-TOOLCHAIN-FRESHNESS (#4190 body): carry 5 da3c93c4 `implemented 584a1f9aab` (body: "Carry 5 (item da3c93c4, part B) is this pull request"); carries 1 3a999745, 2 927492ae, 4 51f57968 and 3 ("The no-copies check at merge") `moved R11-TRAIN-THROUGHPUT` (body Carry lines; each item read present in R11-TRAIN-THROUGHPUT's carries at ef4b31033c, carry 3's as body item 0ed56677); carry 0 `implemented 9cd3b1e48e` (#4117's merge; body: "Carry 0 ... is on main by #4117").
- R11-D12-no-indoor-learners (#4136 body "Carry 0 ... built"): carry 978065f9 `implemented 02e8a1e9ae`.
- R11-REINTAKE-dhw-seeds (#4174 body Carry lines to R11-D0-SOLVER-BASINS): 1fe84a15, 0da25e32, ab537623 `moved R11-D0-SOLVER-BASINS` (present there as #4174 items 476fc3b1 and 3f1c87a8). Carry e4261f6b (the stress.py budget ruling, pending owner ruling) is named by no body line: left unmarked, stage carries-open.
- Left open, no edit: R11-SEAM-store-cells-loaders carry 8b287256 (#4170 body: "open, part 5 of the design"); R11-OUTSIDE-RUNS-RESIDUE carry 0af54cf3 (#4180 body: pending owner ruling on which install records the series).

## Figures

- Merge shas: `gh api repos/tvofi/heatpump_optimizer/pulls/<n> --jq .merge_commit_sha`, each `git merge-base --is-ancestor <sha> origin/main` true (12 of 12).
- Posted: #3394 read over REST, `per_page=100&page=1..9` until an empty page (890 comments); a merge counts as posted when a comment starts `Merged #<n> ` and holds its full sha (`record_beat.thread_holds`' rule): 8 posted, 0 for #4190, #4136, #4191, #4174.
- Roster after: `jq` over `dev/programme/rosters/wave-r11-groups.json` at c292edf1d2: the table's after column; every roster_edit run printed `lint gate: TOTAL: 0 error(s)`, rc 0, 14 of 14.

## Refusals

- `python3 tools/audit/seat/postmerge.py --dry-run <pr>`, all 12, rc 1: `OWED record: #4190 could not be read (ls/{n}/ccr/ready_for_review, POST /repos/{owner}/{repo}/pulls/{n}/ccr/convert_to_draft. (https://api.github.com/graphql))` (same text per PR): `record_beat.facts` reads `gh pr view --json`, GraphQL, which this cloud seat's gh refuses. The lines above are `postmerge.postmerge(pr, repo, state_dir, True, run=shim)` with the one `gh pr view` call answered from REST `pulls/<n>` (state, merge_commit_sha, head.ref, body) and `closingIssuesReferences` taken from the body's closing keywords; every other call unchanged. Carry: dismissed: a cloud-seat environment limit, the orchestrator's box runs postmerge with GraphQL
- roster_edit: none.

## Friction

- `postmerge.py` has no REST path for its PR read, so a cloud seat cannot produce the #3394 line with the instrument as shipped. Carry: dismissed: one occurrence, the brief's GitHub writes are the orchestrator's, whose box reads GraphQL
