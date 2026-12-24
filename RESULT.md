head=34c7dc7bb5f9291bd224e744c585fd4763686c79
main=40527efbe67f6f8e2782235e4a4db37632ca9e17
tree=689656006756ed1ad9dfa7dca1795428f0b8710f
brief-main-expected=4230235afbe0edc4e69dd97d00a50e8d09b10683 (ancestor of main: yes)

Planned commands:
  closure-no-copies: rc=0
  closure-selftest: rc=0
  entities: rc=124
  guard_pins: rc=0
  policy_lint: rc=0
  class_ratchet: rc=0
  fold_ledger: rc=0
  mutation_table: rc=1
  selftest-beat_jobs: rc=1
  selftest-body_push: rc=0
  selftest-bus: rc=1
  selftest-ci_probe: rc=0
  selftest-cloud_dispatch: rc=0
  selftest-content_guard: rc=0
  selftest-handoff_push: rc=0
  selftest-origin_scan: rc=0
  selftest-pr_args: rc=0
  selftest-ref_privacy: rc=0
  selftest-roster_edit: rc=0
  selftest-roster_sync: rc=0
  selftest-state_docs: rc=0
  selftest-token_ledger: rc=0
  selftest-app_push: rc=0
  selftest-stamp: rc=0
  selftest-enumerate: rc=0
  wave-01: rc=0
  wave-02: rc=0
  wave-03: rc=1
  wave-04: rc=0
  wave-05: rc=0

Failures:
entities rc=124
    |   ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
    |   ok   the record job's three modes are all found, so the wiring check below reads something
    |   ok   every record-job invocation of --record, --stats and --sunset passes the same --window-cache file
    |   ok   Nightly's enumerate step is bracketed by its own M0 pair, the after reading under always()
    |   ok   the record job's push arm reads --record alone: --stats, --sunset and the filer wait on the window step's report
    |   ok   the window step reports on the schedule, a dispatch and the stamp, never an ordinary push
    |   ok   record_burst_replay counts demand as record + enumerate + rest, never the record job alone
    |   ok   every InputReader key is an options-flow entity field, so the Health card has its label
    |   ok   the machinery ratchet reads every key of the tracked machinery_budgets.json, and refuses a key it does not read
    |   ok   R10-CLONE-2238 P6: the accuracy, contract-comparison and frequency-advisor sensors all publish _evidence_attributes
    |   ok   the standing seats' shared terms are written once in standing.md, cited by each standing contract, and fixer.md carries the BOOTSTRAP remedy and decision 0013
    |   ok   `policy_lint.mjs --budgets` prints a moved policy file at its live path, naming the old-path key its caps sit under; an unmoved file names no key
    | 
    | -- The case runner and recorder (R11-CI-CASE-SELECT)
    |   ok   the case runner's self-test passes: spans match the R.section count, a span-wise run equals the script's own output, the recorder sees reads no code runs and moves no store shows, and the table merges per span
    |   ok   run.sh runs features.py and entities.py through the sampled span runner only on a pull request under a scoped gate; a push, a full scope, the nightly, a dispatch, the merge queue and a local run run each script whole (#3885)
    |   ok   run.sh's sampled route keys the lease and the shard on the script, never tests/case_select.py, and a run line with a third argument runs the script whole (#3885)
    |   ok   a light fork point resolves through its light ancestors to the heavy commit, nearest first (#3885)
    |   ok   a heavy fork point resolves to itself alone, and the walk stops at its limit (#3885 null control)
    |   ok   a checkout whose closure for env_drift differs from the fork point's never walks (#3885)
    |   ok   the lookup takes the entry the heavy push warmed, under the key that push wrote; the fork point alone misses and keeps its own key (#3885)
    |   ok   the default rule is tests/closure.py's selection: a file outside the capture's closure does not reach it, one inside does (#3885)
    |   ok   the walk stops at the first ancestor that reaches and never steps past it to one whose diff reverts the change (#3885 M6)
    |   ok   --cache-keys prints the light fork point's key, then its light ancestor's and the heavy push's, nearest first; --cache-key and a heavy ref print one (#3885 M8)
    |   ok   the run's lookup (main()) hits the heavy push's entry from a light fork point and reports the inputs it was written under; an empty cache keeps the fork point's (#3885 M7, M9)
    |   ok   a change to tests/closures.json is measured against the older commit's closures: equal ones do not reach the capture, a moved env_drift entry does (#3885 M10)
    |   ok   under tests/closure.py's rule a tree-identical ancestor continues the walk, it does not end it (#3885 M15)
    |   ok   main()'s run from a light fork point hits the heavy push's entry, ref -> heavy commit; an empty cache misses under the fork point's key (#3885 M11)
    | 
    | -- The per-span table is INERT (R11-CI-CASE-SELECT-P3)
    |   ok   a diff touching only tests/case_closures.json scopes to no script (the table is INERT, no gate file), while the same diff with tests/case_select.py runs every script
    | 
    | -- The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)
    |   ok   tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home
    |   ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
    |   ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
    |   ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
    |   ok   null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused
    |   ok   null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds
    |   ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs

mutation_table rc=1
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL: return matrix
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: if len({group.group_id for group in groups}) != len(groups):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF: if len(set(rooms)) != len(rooms):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND: if len(rooms) > ZONE_GROUPS_MAX:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF: if len(rooms) > ZONE_GROUPS_MAX:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2: if not 0.0 < total < math.inf:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: if not 0.0 < total < math.inf:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2: if not isinstance(payload, (list, tuple)) or not 1 <= len(payload) <= ZO
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF: if not isinstance(payload, (list, tuple)) or not 1 <= len(payload) <= ZO
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF: if not isinstance(item, Mapping):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: if lost := _lost_keys(item, back):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL: return tuple(groups)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP: if wood_tank and any(group.bypasses_valve for group in groups):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: if wood_tank and any(group.bypasses_valve for group in groups):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF: if room_entities is not None:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF: if unknown:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL: return groups
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF: if not p.two_zone_enabled:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL: return upper, lower
    | MUTATION TABLE REFUSED -- 708 unpinned site(s) against 536 at the ratchet base e418c45ad1fb3ca828f1c48f082181d10790b838, 184 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base origin/main` records every one a driver kills.
    |     custom_components/heatpump_optimizer/__init__.py:157 GUARD_OFF: if payload is None or stamped_at is None:
    |     custom_components/heatpump_optimizer/__init__.py:166 CMP_BOUND: if age_min > interval_minutes:
    |     custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    |     custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    |     custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    |     custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    |     custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    |     custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    |     custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    |     custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: if not math.isfinite(steps):
    |     custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: if isinstance(val, (dict, list)) or (type(val) is int and val.bit_length
    |     custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: if isinstance(val, (dict, list)) or (type(val) is int and val.bit_length

selftest-beat_jobs rc=1
    |   ok   mutant darwin_red_each_pass killed by: darwin-selftest: a cycle's RED lines are written once, when it completes
    |   ok   mutant darwin_py_isolated killed by: darwin-selftest: a .py self-test runs as CI's plain python3, never -I (which drops the script dir)
    |   ok   mutant red_carried_to_next_cycle killed by: darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs
    |   ok   mutant no_per_run_remember killed by: darwin-selftest: a pass killed partway keeps the runs it finished
    |   ok   mutant postmerge_relay_all killed by: postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else
    |   ok   mutant darwin_lease_not_released killed by: darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes
    |   ok   mutant family_drops_designer_owed killed by: family: DESIGNER OWED matches tick-digest FAMILY regex
    |   ok   mutant verdict_case_sensitive killed by: designer-owed: reads VERDICT.md case-insensitively and flags missing designer dispatch
    |   ok   mutant verdict_ambig_takes_first killed by: designer-owed: case-colliding VERDICT.md and verdict.md is UNREADABLE, never silent
    |   ok   mutant designer_owed_always_fires killed by: designer-owed null: newer designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_strict_time killed by: designer-owed null: same-second designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_flags_approve killed by: designer-owed null: approve verdict owes no designer
    |   ok   mutant designer_owed_flags_seat_refused killed by: designer-owed null: seat-refused verdict owes no designer
    | Exception ignored while running getpath:
    | Traceback (most recent call last):
    |   File "<frozen getpath>", line 687, in <module>
    | OSError: failed to make path absolute
    | Fatal Python error: error evaluating path
    | Python runtime state: core initialized
    | 
    | Current thread 0x00007f2a894b0740 [python3] (most recent call first):
    |   <no Python frame>
    |   ok   mutant designer_owed_ignores_moved_design killed by: designer-owed null: design tip moved past revised sha owes no designer
    |   ok   mutant designer_owed_future_age_zero killed by: designer-owed: future verdict commit time prints age unknown, never 0
    |   ok   mutant designer_owed_ls_remote_ignored killed by: designer-owed: failed ls-remote is UNREADABLE
    |   ok   mutant designer_owed_closed_kept killed by: designer-owed null: done group in roster owes no designer
    |   ok   mutant designer_owed_ref_ambig_ignored killed by: designer-owed: case-colliding design-verdict refs is UNREADABLE, never silent
    |   ok   mutant designer_owed_vct_unread_ignored killed by: designer-owed: unreadable verdict commit time is UNREADABLE
    |   ok   mutant pr_unowned_future_fire killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_skip_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_train_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_truncated_ignored killed by: pr-unowned: truncated gh pr list (300 items) is UNREADABLE
    |   ok   mutant pr_unowned_fire_missing_clean killed by: pr-unowned: missing fire_ledger is UNREADABLE, never clean
    |   ok   mutant pr_unowned_gh_rc_clean killed by: pr-unowned: failed gh pr list is UNREADABLE
    |   ok   mutant carry_base_recheck_no_pin killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_keeps_marked killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_group_id_matched killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_log_rc_clean killed by: carry-base-recheck: failed git log is UNREADABLE
    |   ok   mutant carry_base_recheck_item_key_dropped killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    | beat_jobs self-test: 377 checks, 1 failed

selftest-bus rc=1
    | error: src refspec verdict/7 does not match any
    | error: failed to push some refs to '<scratch>
    |   ok   and dispatches once the group's carries name the pull request (P310, the null control)
    |   ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
    |   ok   null control: the same line under another group's head ref is still refused
    |   ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
    |   ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
    |   ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
    |   ok   watch --once under a live watcher's lock refuses and names its pid (P102)
    |   ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
    |   ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
    |   ok   ... its first line the contributor's, with the provenance line and the fork's evidence
    |   ok   ... under a dispatch record whose reviewer is outside:<login>
    |   ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
    |   ok   ... and the throwaway worktree of main is gone
    |   ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
    |   ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
    |   ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
    |   ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
    |   ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
    |   ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
    |   ok   adopt refuses a blocked verdict, moving nothing
    |   ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
    |   ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
    |   ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
    |   ok   adopt refuses an evidence path with a space, moving nothing
    |   ok   adopt refuses a body main's policy_lint refuses, moving nothing
    |   ok   adopt refuses a body main's carry_audit refuses, moving nothing
    |   ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
    |   ok   adopt refuses a head branch name a shell would expand, moving nothing
    |   ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
    |   ok   adopt-from-main refuses to run from a tree that is not the main it was handed
    |   ok   adopt refuses when main holds no outside contract, moving nothing
    |   ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
    | bus self-test: 276 checks, 1 failed

wave-03 rc=1
    | agreement_py restore: 29 closure file(s), 29 covered by the wave-script restore list, 0 missing
    |   pair rule-frontmatter-paths: 2 readers, 17 items, 0 divergent
    |   pair finding-class-id: 3 readers, 97 items, 0 divergent
    |   pair finder-report-form: 2 readers, 284 items, 0 divergent
    |   pair merge-subject-pr: 4 readers, 2599 items, 0 divergent
    |   merge-subject guard: 1857 first-parent commit(s) past 07a09406a, 101 merge call(s) in 13 file(s)
    |   pair dead-member-liveness: 2 readers, 213 items, 0 divergent
    |   pair governance-workflow-jobs: 2 readers, 58 items, 0 divergent
    |   pair budget-raise: 2 readers, 88 items, 0 divergent
    |   pair entity-names: 2 readers, 189 items, 0 divergent
    |   pair attribution: 2 readers, 478 items, 0 divergent
    |   pair raise-justification: 2 readers, 54 items, 0 divergent
    |   pair stored-figure-block: 2 readers, 43 items, 0 divergent
    |   discovery: 931 governance code files, 3249 distinct grammars, 54 shared by two or more files
    |   REFUSED       merge-subject-pr 484125722 "Merge #4914's closure recording at 03bf6dfc into batch A": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr a0fcecb38 "Merge main 4230235a into batch A (one merge base for GitHub)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 324ee832a "Merge #4913 at 7b9f96e9 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 3699c3cea "Merge #4911 at e5f718e3 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 98d2c7e5b "Merge entry-config-F at 12d93629 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr ea15492f1 "Merge harn-d15 at a9e1556f (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 55e8f363e "Merge #4909 at 30cde02f (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr ab86d4493 "Merge #4914's head 3fc2b8a5 (with #4908's da253ec1) into fix/r12-fix-learners-admission-f": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr a95507900 "Merge main b3809bfe into fix/r12-fix-learners-admission-f": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 197f4dc99 "Merge #4859's reviewed head c8e0dd05 into #4843": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr c20371f81 "Merge origin/main 7e94959a into #4843's live head": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr c0d43e053 "Merge remote-tracking branch 'origin/main' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr b4f56f84b "Merge commit '3fd246fc14627ede8b3a34258e12caf61a5e0e81' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 3a00e18d3 "Merge commit 'ff06048a55153aa50f2aebd67a982549881bd92b' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 74a9878f5 "Merge remote-tracking branch 'origin/main' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 9b0415ef2 "Merge origin/main (241d4b36b1) into r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    | RESULT divergent=0 unregistered=0 dead=0 refused=16 seconds=15.9
    | AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered

VERDICT: FAIL tail
