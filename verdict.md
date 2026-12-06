Fix review: blocked e2fe0e4b60b8295d2ca851c6759897da22eba828 mutation-vacuous: the full diff arm over tools/audit/seat/churn_guard.py leaves 65 of 315 drawn mutants alive (unreadable guards, both paginations, the memory write, the cp-dependent split, main()), and the body dispositions one

bus-nonce: b4a8c2096a84b1616f69ab69c778794a

## Block

fixer.md step 2: the prepr diff arm draws only the first 40 mutants, "mutate the rest of `--list` by hand. Each `SURVIVED` line ... gets a killing check or an `## Unpinned sites` disposition". The body ran `--max-mutants 40` and dispositions one site (line 74). At this head `mutant_run.py --diff 3f27f27d60...HEAD --path tools/audit/seat/churn_guard.py --list` draws 315; the driver over all of them with the body's own killing check (`python3 -I tools/audit/seat/churn_guard.py --self-test`) reports 65 SURVIVED (ev/driver_churn_guard_full.txt). Every survivor, by site:

tools/audit/seat/churn_guard.py:74 tools/audit/seat/churn_guard.py:168 tools/audit/seat/churn_guard.py:202 tools/audit/seat/churn_guard.py:218 tools/audit/seat/churn_guard.py:220 tools/audit/seat/churn_guard.py:246 tools/audit/seat/churn_guard.py:247 tools/audit/seat/churn_guard.py:268 tools/audit/seat/churn_guard.py:274 tools/audit/seat/churn_guard.py:278 tools/audit/seat/churn_guard.py:280 tools/audit/seat/churn_guard.py:290 tools/audit/seat/churn_guard.py:292 tools/audit/seat/churn_guard.py:293 tools/audit/seat/churn_guard.py:295 tools/audit/seat/churn_guard.py:296 tools/audit/seat/churn_guard.py:304 tools/audit/seat/churn_guard.py:305 tools/audit/seat/churn_guard.py:313 tools/audit/seat/churn_guard.py:314 tools/audit/seat/churn_guard.py:324 tools/audit/seat/churn_guard.py:325 tools/audit/seat/churn_guard.py:334 tools/audit/seat/churn_guard.py:339 tools/audit/seat/churn_guard.py:352 tools/audit/seat/churn_guard.py:357 tools/audit/seat/churn_guard.py:358 tools/audit/seat/churn_guard.py:360 tools/audit/seat/churn_guard.py:362 tools/audit/seat/churn_guard.py:364 tools/audit/seat/churn_guard.py:394 tools/audit/seat/churn_guard.py:395 tools/audit/seat/churn_guard.py:410 tools/audit/seat/churn_guard.py:413 tools/audit/seat/churn_guard.py:425 tools/audit/seat/churn_guard.py:426 tools/audit/seat/churn_guard.py:433 tools/audit/seat/churn_guard.py:434 tools/audit/seat/churn_guard.py:435 tools/audit/seat/churn_guard.py:436 tools/audit/seat/churn_guard.py:437 tools/audit/seat/churn_guard.py:438 tools/audit/seat/churn_guard.py:439 tools/audit/seat/churn_guard.py:440 tools/audit/seat/churn_guard.py:441 tools/audit/seat/churn_guard.py:442 tools/audit/seat/churn_guard.py:443 tools/audit/seat/churn_guard.py:444 tools/audit/seat/churn_guard.py:445 tools/audit/seat/churn_guard.py:446 tools/audit/seat/churn_guard.py:447 tools/audit/seat/churn_guard.py:448 tools/audit/seat/churn_guard.py:449 tools/audit/seat/churn_guard.py:452 tools/audit/seat/churn_guard.py:453 

Those that change behaviour the body claims as pinned, not equivalents:
- The all-or-nothing UNREADABLE claim ("A failed read is one `churn: UNREADABLE` line, rc 2, no memory written") is pinned only for owed-reds and the pull-request list: GUARD_OFF/STMT_DEL survives on the critical-path read (292/293), `ls-remote verdict` (295/296), the fetch (304/305), the per-PR commit log (313/314), the verdict log (324/325) and check-runs (357/358/360); the roster read's raise (290) too. A failed read there is silently treated as data.
- Pagination: `page = 2` as the first page survives at 268 and 352 (page 1 never read), and the `< 100` bound / `page += 1` at 278/280 and 362/364.
- Memory: deleting `json.dump(mem, fh, ...)` (413), the `os.makedirs` (410) and the unreadable-memory return (394/395) all survive, though the body says a readable pass writes memory and a pass that cannot read it writes none.
- Score: `cpd` with `<` for `<=` (339) survives, and my hand mutant `other_dependents = len(deps)` (cp dependents counted twice) survives too.
- The reminder: `m["remind"] = max(...)` deleted (202) survives: a standing line then re-emits its `remind=` event on every pass.
- The ledger catch (246 GUARD_OFF, 247): a non-`Unreadable` exception path.
- `main()`/argparse 433-453 and `replay`'s return (425/426): no CLI check at all.
- Lower value, still owed a disposition: 74, 168 (`[:9]` key), 218, 220, 274, 334, 358 slice widths.

Hand mutants I added at sites the driver draws as one comparison (ev/my_mutants.txt, script ev/hand_mutants_script.py), SURVIVED with no disposition: page_loop, check_cache_complete (incomplete check-runs cached forever), check_timed_out (`timed_out` not counted red), held_same_group (a PR of the same group counted as held), cpd_count, bot_author (`max` for `min`: the newest, not the first, move after the verdict decides AUTOFIX-RACE), main_merge_parent (any two-parent first-parent commit counted a main merge, not only one whose second parent is on main), rr_lo, failed_window, b24_cls_tiebreak, remind_max. The run was cut off before its last mutant (ack_firstline).

Repair: a killing check in churn_guard_selftest.py or an `## Unpinned sites` disposition (equivalent, with its reason) per site above, then re-run the full diff arm, not the first 40.

## Findings

- Note: hot-file driver read: `hot_files` treats a `merge` attribute value `set` (a bare `merge` in .gitattributes, git's built-in text merge, no driver) as a driver, so that file is dropped from `held`; the design says only a `merge=<driver>` file is excluded. Carry: R11-CHURN-GUARD

## Evidence

- RESULT head: measured e2fe0e4b60b8295d2ca851c6759897da22eba828 (= refs/pull/4127/head, ev/HEAD.txt); first round, no prior verdict on origin.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0, `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify <head> --pr 4127`: `GREEN e2fe0e4b60b8295d2ca851c6759897da22eba828 pending: none red: none` (ev/classify.txt). The only red in the packet, `tests / nightly-status`, is not in `merge_train.py owed-reds`: no Red checks answer owed. review_packet's `head-ready` refusal was a GraphQL 403 inside its classify read; the direct classify read above is the live one.
- RESULT figures re-derived at the head: churn_guard self-test `94 checks, 0 failed`; beat_jobs `296 checks, 0 failed`; owed_unactioned `71 checks, 0 failed`; merge_train `925 checks, 0 failed`; shards `28 checks, 0 failed`; replay of churn_3907 at 2026-12-04T21:00:00Z prints the body's line exactly (ev/selftest_*.txt, ev/replay_3907.txt, ev/shards.txt). Not re-derived: the live `scan` figures over the 20 open PRs (need the beat's state and token), and the calibration sets of design section 5.
- RESULT the body's own named mutants: its 26 MUTANTS-table mutants and my targeted cause/score/hold/clear mutants are killed (ev/my_mutants.txt).
- RESULT vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt): it reads production files only, so it does not see this tools/ diff; the block rests on fixer.md step 2's diff-arm rule and the driver run, not on the probe.
- RESULT VERSION, manifest version, RELEASE_NOTES.md: untouched (three-dot diff empty).
- RESULT D12: the diff touches no custom_components/ or www/; no axis is reached.
- RESULT step 14: selftest_closures.json's re-recorded entry adds only the reads the new self-test makes; closures.json adds the two new scripts to entities.py's inert reads; no budget moves.
