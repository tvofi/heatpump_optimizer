Fix review: merge 9bfc028271c739cdf97a50d877bfb152881ce754
pending-ci: gate

Second review, scoped to the delta since 8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7. Merge base 219b6b722fb102fef8cb9cf3859c470060f95c4a. The head merges main into fb81648875f10a7467bd0224c4ae4bb8230d06a7; the harness and D14.md are byte-identical across that merge, and D14.md is unchanged since the first review.

## Prior items

- **F1, resolved.** The collector asks `ledger.py`'s `landed` over origin's main and every open head, and applies the age window. Same window (2026-12-23T00:00Z to 12:00Z), both harnesses run side by side: the reviewed head reports 102 orphaned, 28 of them inside an open head; this head reports 56 and 0. No topic is an orphan now that was not one before. 14 tips committed after `--until` read as unknown. Mutants on the head list, the unread-head arm, the age window, the closing-time test, the body test and the repair words are all killed. Evidence: `ev/orphan_check.out`, `ev/orphan_check_old.out`, `ev/rows_delta.out`. Carry: dismissed: resolved at this head
- **F2, resolved.** 2026-10-08: the reviewed head reports 31 reddened, 27 with a parent holding no check-run; this head reports 4 and 0, and each non-main reddened check in those 4 reads `success` at its parent. The same four merges are named in the body. Live window: 0 reddened, 3 unproven, 0 of 59 merges measured, and the row says so. Evidence: `ev/parent_check.out`, `ev/rows_delta.out`. Carry: dismissed: resolved at this head
- **F3, resolved.** All four mutants that survived the first review are killed. Evidence: `ev/mut.out`. Carry: dismissed: resolved at this head
- **F4, resolved.** The exit code reads every row's `not_reached`; the mutant that drops it is killed. Carry: dismissed: resolved at this head

## Notes

- Note: definition: a `skipped` or `neutral` run at the parent counts as green, as at the reviewed head. On 2026-10-08 one reddened check has such a parent, and it is not in `reddened_non_main`: every check counted there reads `success`. Carry: dismissed: no effect on the class count in the measured window
- Note: narrower-reading: an open pull request at `fix/<t>` that lacks the tip does not discharge the handoff, where R9-ORPHAN-HANDOFF.md 5.1 juncture 2 says "any state". The body discloses it, and 5.1's own report paragraph asks for the `update` word on exactly that case. Carry: dismissed: disclosed and sound

## Checks

- Self-test: 57 checks, 0 failed. My 34 mutants: 34 killed; the null edit survives.
- The other five rows, live over 2026-12-22T12:00Z to 18:00Z: exit 0, no errors, nothing in `not_reached`. None met an unresolved, unfinished or unattributed item, so those branches are exercised by the self-test only, as the body says.
- Class enumerator re-run: 45 published keys, as the body states. I did not re-judge its disposition key by key.
- `policy_lint` on D14.md 0 errors, `tmp_paths` and `ref_privacy` 0 refused, structure ratchet passed.
- The diff is the harness, D14.md, one delivery row and two `inert_reads` entries for the new file. `VERSION`, notes, production, golden and claim files are untouched, so `env_drift.py` was not re-run. The merge with origin/main is clean; `tests/closures.json` is resolved by its driver, and GitHub reports it mergeable.
- Red `gate` at this head: its log says run 51417451937 is "still being judged"; it names no failed check. Nine test lanes were still queued when I read them, so this verdict says nothing about them.
- Not re-run: the body's 50-mutant spec, its scoped gate run, the architecture score and the comparison with `bus.sh orphans`.
- D14.md is policy: tvofi's review is owed at merge.

RESULT orphaned before=102 inside_open_head=28; after=56 inside_open_head=0
RESULT reddened_non_main 2026-10-08 before=31 empty_parent=27; after=4 empty_parent=0
RESULT reviewer_mutants=34 killed=34
