Fix review: merge 44167c084089eb77bc636c51e8358615a3cbd453

Round 2 of the records, a delta on 8c27a7144c. The branch's own diff is three records under `dev/programme/`: `HANDOVER.md`, `RULINGS.md` and `triage/r12-roundend.md`. No code, test or harness is touched, so under C5 every finding is a note.
Of the four ACCEPTs, two are right (P884, P885) and two are not what the contract gives on the entries' own figures: P883 should be DEFER and P886 LOG. Until that is changed, neither should be put on a group as an accepted carry.
The brief gives no bus nonce, so there is no `bus-nonce:` line.

## Notes

1. Note: triage: P883 should be DEFER, not ACCEPT. Its gain is large and measured (2,222 of 2,612 s of a pass), but it is relay pass time. `proposal-triage.md` accepts what blocks no production merge only by the exemption, and that needs over 20 % on CI time, programme completion time, right-first-time or token use (`ratchet-budgets.md`). The entry says itself that the gain is on none of these, and it names no production merge that was blocked. Its own stop rule (over 20 % of the pass) is therefore on the wrong measure. DEFER fits better than LOG: four of the last eight passes were cut at their limit, so an effect on completion time is plausible and can be measured. What would change it: that effect over 20 %, a production pull request shown blocked by a cut pass, or an owner directive.
   Carry: R13-LOOPS-end
2. Note: triage: P886 should be LOG, not ACCEPT. The entry says so itself: "under the strict reading of the contract this entry is LOG". The contract has no looser reading for memory use, and the entry records no blocked production merge. It also leaves out that `content_guard.py` has had 3 changes on main since v11.0.0 (#4899, #4916, #4963), a count the other entries state; at that count the contract asks for retire, simplify, redesign or leave, never a patch. The code claim is true: `read_new` still captures the whole `git cat-file --batch` output, with no time or memory limit. The entry can be ruled again if a push is refused or lost to it.
   Carry: R12-CLASS-CLOSE-GOV
3. Note: triage: P884 is rightly ACCEPT, but the reason is not written. The owner's directive for `R13-OWNER-CI-TIME` puts GitHub, cloud and stand-in CI in scope, and an owner directive skips the bar. The entry should name that, since it gives no figure on a listed measure. Two facts are missing. `prepr.sh` already keeps finished answers per commit under `prepr-ancestry` (read back for an hour); `policy_lint.mjs` does not share them, so the work is to share a store and not to build one. `p2_fact_twice.py` has had 5 changes since v11.0.0, which the cost line omits. On the third part I measured without a profiler, two runs each way: 37.3 and 45.3 s as it is, 23.0 and 25.6 s with the split lines kept, output identical. That is about 40 %, over the entry's own 20 % line, and far from "104 s against 10 to 11 s".
   Carry: R13-OWNER-CI-TIME
4. Note: triage: P885 is rightly ACCEPT, and its control holds: `fold_ledger.py check` is red at #4870's head d9d013efae and at its merge, and green at the parent. I also found the cause, which the entry does not state. The restore step puts the base's `tests/entities.py` in place, and that is where the check looks for the class name; with the base's copy the merged tree reads green. One half of the binding is wrong: "with the base's script". The job's own comment says the checker is the pull request's copy on purpose, because a pinned one cannot pass the pull request that adds it (#1847). Running the check before the restore step cures it with no second run. `governance.yml` has had 9 changes and `fold_ledger.py` 4 since v11.0.0; the entry states neither.
   Carry: R12-CLASS-CLOSE-GOV
5. Note: record: the new ruling on the second finder of each pair does not say that dimension D15 is outside it. The entry of 2026-12-30 in the same file reads "Both D15 finders run as Claude seats [...]; nothing goes to Google". A dispatcher who reads only the newer entry could send D15, which works with diagnostics of real installations, to antigravity. The quote must stay as it is; the text in parentheses should name the exception, or the owner be asked if it was meant to end.
   Carry: R13-ARCHITECT-PLAN
6. Note: record: P883 cites `git show origin/main:tests/mutation_block_share.py`. That path does not exist at 9fdad610b6; the file is `dev/audit/harnesses/mutation_block_share.py`. What the entry says of its line 3 is true there.
   Carry: R13-LOOPS-end
7. Note: record: the addendum refers twice to a table with one row per file ("The row for every file is in the table that goes with this addendum", and in P893 "Each row of the table names the file and line or the commit"). The table is not in the tree. So the state counts, and which file is "on main" in P893, cannot be checked by a reader. Put the table in the tree, or say where it is held.
   Carry: dismissed: the entries carry the rulings, and the next records pull request can correct the reference
8. Note: record: HANDOVER has aged since the head was made. #5037, the finder coverage policy, merged at 15:15Z, and #5041 at 14:51Z. The third change has its verdict: `probe/pre-t-review-r13-ha-deps-pr3` reads `Fix review: blocked ad52e4eac4` (metric-gamed, one deleted blank line, 14:38Z).
   Carry: R13-HA-DEPS
9. Note: record: among the leads without a proposal, "the dead-member census in `tests/structure.py`, which keys classes by name" does not hold as written. The key at line 4089 is `(mod, cname, item.name)`; only the printed row drops the module.
   Carry: dismissed: a lead that is not ruled on, and nothing is built from it

## The five questions

1. The first review's eight notes are answered. Notes 1 to 4: HANDOVER now names all three Home Assistant changes and their state, says where the card design lies, and gives the approved help page design. Note 5: the case for starting the finders is marked as the orchestrator's wording. Note 6: answer 2 is given whole, with the owner's later remark. Note 7: the section has a provenance line. Note 8: both spent entries moved to the closing list, their quotes unchanged. Apart from the join with main and the new commit, I found no change to approved text without such a reason.
2. The three rulings are in the round 13 section, by date, in the file's form: what an entry binds in parentheses, the owner's words in quotation marks with their spelling kept. No reading is presented as the owner's words. "Round 13 only" rests on "For this round". I could not compare the quotes with an original; the section says there is no second copy.
3. P883 to P902: see notes 1 to 4 for the ACCEPTs. The 20 entries' source lists match the Files column (109 files), and with the two names the verdicts add up as stated: ACCEPT 11, DEFER 63, LOG 19, REJECT 18, 111 rows. No file is ruled twice, and none was ruled in P849 to P882. All eight destination groups are in the roster at 49df82287f. The carry numbers 13 and 27 are right when counted from 0.
   The other verdicts follow the contract. DEFER and LOG entries say what would change them, and the REJECTs follow P877 and P878, out of tree.
4. No host path, no name of a person and no opinion about a person or an agent in the added lines.
5. Checks are below.

## What I checked

- Change counts since v11.0.0 on main's first parent, re-derived and equal: `cloud_relay.sh` 4, `policy_lint.mjs` 7, `prepr.sh` 6, `roster_lib.py` 3, `orchestrator_tick.py` 3, `replan.py` 4, `mutation_table.py` 4, `review_packet.py` 6.
- Claims about main that hold: `carry_fold_arm` fetches ref by ref without asking the object store; `agy_cloud_dispatch.py:470` fetches with `--depth=1`; one `git grep` per symbol in both lints; `round_ref` reads main only, and `handoff-wip/r13-derived-done` leaves it as it was; `replan.py:645` counts 0.7; the lines P895 names; the folder at `beat_jobs_selftest.py:1223` is never removed; `report` in `selftest_scope_mutants.sh` takes any non-zero exit as refused; both files in P894 have a merge driver; #4849 and #4899 are the commits named.
- GitHub: jobs 159102117107 (success, at d9d013efae) and 159106735591 (failure, at d46b45d398) are as P885 says; `merge-main.yml` is `disabled_manually` since 2026-12-23.
- `design/r13-gate-three-v3` builds step 4 only under 90 minutes, as P889 says.
- `policy_lint.mjs`: 0 errors, and `--budgets` exit 0; `brief_lint.mjs`: exit 0. Each at the head and at both merges with main.
- `tests/entities.py`: 3498 checks passed, exit 0, at the head, at the merge with main at f0bc7a277d, and at the merge with main at 112bd310b5 (its tip when I ended).
- The head merges with main at 112bd310b5 without a conflict.

Not verified: the figures the entries take from the local register (pass times, wait times, the counts of its files), since the files are not on origin. The red history was not read here (boxlint).
No mutation proof, null control or finder's harness applies: the diff changes no behaviour.
