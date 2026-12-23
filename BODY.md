Add D14's GitHub and Actions reading arm (`dev/audit/harnesses/r12_d14_gh_inputs.py`) and name it in `dev/governance/dimensions/D14.md`, so the D14 finder seat reads the input rows that round 11's `D14.M3` and `D14.M4` lacked from an out-of-tree JSON file (`--out`) and never calls GitHub itself. `tests/closures.json` carries the harness's two `inert_reads` entries.

This revision answers the review of `8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7` (verdict at `refs/heads/probe/pre-harn-d14-gh-8930832a`). F1 and F2 are one class: **a row publishes a verdict from a reading that is incomplete**, because part of the class's recorded predicate was never read or because a missing reading was counted as a pass. The class was enumerated over every key the rows publish, and each member is closed below.

- **F1, `N-orphaned-handoff`.** A tip is now judged by `ledger.py`'s `landed`, the classifier `bus.sh orphans` already asks, over origin's own main and every open pull-request head. The rest of `R9-ORPHAN-HANDOFF.md` 5.1 is read too: the age window (a tip newer than `--until` is unknown, never young), and a pull request that lacks the tip owes a `repair` word. A missing head is fetched by object, writing no ref; one origin does not serve goes to `not_reached` and leaves undischarged tips unknown. Each item names its deciding `reason`.
- **F2, `N-postreview-merge-red`.** A failure is the merge's only against a pass read at the parent. No run, a cancelled run and an unfinished run at the parent go to `unproven_at_parent1` with their own count, and a merge or parent with no run at all is no longer `examined`.
- **The class's other members.** `N-approval-rebuy`: an unresolved patch-id made its comparison "no re-buy" and was skipped over; it is now unknown and counted, and a second verdict at one head is no head move. `N-dispatch-overreach`: an unfinished run's ledger minutes read as lost. `N-livehead-operator-cancel`: an unread canceller counted as examined, an unattributed live cancel as out of class. `N-gate-yield`: an undated verdict was dropped. A cut pull-request listing now reaches `not_reached` of both rows it feeds.
- **F3.** All four surviving mutants are killed.
- **F4.** The exit code now does what the docstring says: 1 when `errors` or any row's `not_reached` is non-empty. A one-parent commit carrying the recarry subject is outside the population (`git log --merges`).

One reading of 5.1 is narrower than its text. It discharges a handoff on a pull request at `fix/<t>` in "any state"; here an open one must carry the tip and an ended one must have ended at or after the tip's commit, because 5.1's own report paragraph calls for `update` on a pull request left behind its ref, and `bus.sh orphans` acts the same way for open and merged ones.

Alternative not taken: one `rev-list` per open head inside the harness, as the verdict suggests. It closes F1 but leaves a second classifier beside `landed`, and it misses the merges-only and content cases.

The policy text in `D14.md` is unchanged from the reviewed commit. It is policy, so the owner's review is owed at merge.

## Head

`fb81648875f10a7467bd0224c4ae4bb8230d06a7`, measured against main at `ed93672c04138000de371b57df5c5c09f228bab3` (2026-12-23T17:10:27Z). "Before" is `6af6a86f5ed09186d52fa1d949eabdca273768b5`, the previous head of this pull request.

## Mutation proof

Failing test first: the new arms over the old collectors printed `54 checks, 20 failed`. One of the 20 was a wrong expectation in the test itself (a verdict on the merged diff does match it) and was corrected; three more arms were added after the first mutant run left five survivors.

`mutant_run.py --spec`, 50 single-edit mutants, each killed by the self-test, with `SURVIVED NULL` in each of the four parallel batches. They include every mutant the review ran that survived (`R_slice_trunc`, `R_matches_merged`, `R_timeout_last`, `R_live_heads`). The diff mode draws no mutant under `dev/`, so the spec is by hand. `mutant_run.py --probe` on the fixes' own reverts:

- `PROOF F1_heads_unread_by_landed` (`landed` asked with no open head)
- `PROOF F2_no_run_is_green`
- `PROOF F2_unfinished_is_green`
- `PROOF F4_exit` (`not_reached` dropped from the exit rule)

## Null control

The reviewer's own instruments, over the same windows, at both ends. Each reads the defect before and none after; the counts that should survive do.

- Orphans, 2026-12-23T00:00Z to 12:00Z, `orphan_check.py` (sha1 `4efff9ea98d773b3cd0deb75500a7bf7e7f8a5ea`): before, 91 orphaned, of which 20 inside an open head; after, 60 and 0. No topic became an orphan that was not one before.
- Agreement with the live instrument, `bus.sh orphans --min-age-h 2`: 61 stranded there, 60 here, 59 shared, with every repair word equal. The three differences are `r12-record-rulings` (committed after `--until`), `r12-seam-card-visual` (merged as #4806, and the bus could not read merged pull requests on this host) and `r12-objective-thresholds` (its #4894 opened after this reading).
- Post-review reds, same window, `parent_check.py` (sha1 `20c15c8a86f8df9b40bbf956ba9e6f9cb6b401c7`): before, 3 reddened, 3 with an empty parent; after, 0 reddened and 3 unproven. Every merge in that window lacks a reading at one end, so it is 0 of 0 measured, not a clean result, and the row now says so.
- Post-review reds, 2026-10-08, the positive control: before, 31 reddened, 27 with an empty parent; after, 4 reddened and 0 with an empty parent. The 4 are `0e12b4f8a`, `03f7be4d3`, `059278921` and `3362e0f05`; 14 of 59 merges are measured at both ends.

Limit: the live runs of the other five rows covered 2026-12-22T12:00Z to 18:00Z and met no unresolved, unfinished or unattributed item, so those branches are exercised by the self-test only.

## Figures

- `python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test` -> `57 checks, 0 failed`
- `grep -cE '^ +row\["[a-z0-9_]+"\] = ' dev/audit/harnesses/r12_d14_gh_inputs.py` -> 45 published keys, the class's enumerator. Disposition: 7 `universe` (listing size, a cut listing is in `not_reached`); 7 `examined` (the post-review and live-head ones closed here, five already guarded); 14 raw readings, null controls or breakdowns that state no verdict (`verdicts`, `out_of_grammar_verdicts`, `blocked_counts`, `prs`, `items` twice, `live_open_heads`, `attempts`, `cancellers`, `measurement_counts`, `reason_counts`, `total_runner_min`, and the two `null_control` keys); 9 class counts (`reddened_merge_count`, `reddened_non_main_count`, `unchanged_rebuy_total`, `blocked_total`, `lost_ledger_min`, `orphaned_count`, `class_count`, `class_minutes_lost` closed here, `name_mismatch_count` already guarded, as a run with no name does mismatch); 8 counts of what was not measured or is no member (`unmeasured_count`, `unproven_non_main_count`, `same_head_repeat_total`, `unresolved_comparison_total`, `undated_verdict_count`, `unfinished_run_count`, `unknown_count`, `unattributed_live_count`).
- `node tools/policy/policy_lint.mjs dev/governance/dimensions/D14.md` -> `TOTAL: 0 error(s) across 1 policy file(s)`
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` -> `0 refused`
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` -> `MODE: SCOPED -- 2 script(s) run`; `ALL 3259 ENTITY CHECKS PASSED`, `ALL 478 checks PASSED` (`tests/doc_claims.py`), and one red, exit 1: `tests/harness_headers.py`, 1 of 112 checks, `sysid_estimator_frontier.py costs at most 50% of its CPU bound [cpu=289.3s against 240s]`. That harness and production are byte-identical to main here; run alone in a worktree of unmodified main on the same idle host it takes 267 s of user CPU, over the same line, so the red is this host's speed and not this diff's.

## Red checks

`gate`: at the previous head it failed because the head's CI run was still being judged ("their gate decides"), not on a finding. No cheaper detector exists for a run in progress.

## Forward-carry

none

## Friction

none

## Approval

Touches `dev/governance/**` (`dev/governance/dimensions/D14.md`): policy, code-owned. Pending the owner's approving review at merge; the row set answers the owner's ruling of 2026-12-20 on round 11's coverage gaps, as this pull request's earlier body records. No `*_budgets.json` is changed.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
