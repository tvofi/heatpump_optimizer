# D6-s7, round 13: claim verification of the plan record, CONTRIBUTING.md, the dimension briefs and the role contracts

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Universe: 3927 text units in 43 files; every one is rowed in LEDGER.tsv.

## Method

Each unit was read and classed as a claim or as no claim. Each claim got a list of executed checks in `checks.jsonl` (path, pattern, JSON value, command output, merge, commit, tag, file at a commit); `claimcheck.py` runs them and writes LEDGER.tsv. Helper agents drafted the checks, made an adversarial pass over the governance files and a second pass over every claim left open, which reads the content of the named commits; the seat read every row proposed false or stale, overruled those that did not stand, and read a random sample of 45 true rows.

Rules of judgement: a record of the plan is read at its own commit; a status word ("in review", "unstamped", "next"), an open row and a standing section are read at the baseline. A claim supported only by the message of its own merge commit is unverifiable, not true.

Part 2 (second session) took the 764 claims part 1 left open. It ran past commits' own suites and instruments (`past_runs.sh`, `pin_mutants.py`; readings in `PAST_RUNS.tsv`), read published packages (`package_facts.py`, `hacs_pipeline.mjs`; readings in `PACKAGE_RUNS.tsv`) and drove the D15 brief's commands (`replay_bundle.py`). The rows cite those readings. A sentence is true only when its whole statement was decided.

Result: 2123 true, 98 false, 104 stale, 728 unverifiable, 874 without a claim.

## Findings

### D6-s7-01 D0.md: 2 sentences the tree or its history contradicts

Severity low, hygiene, class I5. Value: 2; with one sentence taken out: 1.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D0.md`

- L50 (false): 'per grid cell ... print C_real, C_same': grid prints values only for plant 'plain' (tools/audit/regret_oracle.py:55 LOOP_PLANTS); every other plant cell prints NO-READ (regret_oracle.py:270-271)
- L70 (stale): DHW cells are already certified: _CERT_DHW_CELLS at tests/optimality.py:696, raced with _CERT_CELLS at :919, so the DHW seed set is no longer unguarded

### D6-s7-02 D1.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D1.md`

- L48 (false): the census prints no self.<attr> line: only coord.<attr> and experiment rows from _hybrid_replayed and _sysid_step_off_loop (tools/audit/enumerate.py:386-423); coordinator.py's self.hass dispatch sites (:4121, :8068) are not listed

### D6-s7-03 D11.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D11.md`

- L103 (false): proposal-triage.md does not exempt them from gain: they are exempt from the 20% bar only (dev/governance/roles/proposal-triage.md:28-29)

### D6-s7-04 D12.md: 2 sentences the tree or its history contradicts

Severity low, hygiene, class I5. Value: 2; with one sentence taken out: 1.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D12.md`

- L60 (false): `thermal_model.py:wood_share` does not exist; `wood_share` is defined in custom_components/heatpump_optimizer/valve_store.py:728
- L71 (false): (U+L) is 0.150 kW per degree at every lower-floor ratio, the effective loss 0.115 at ratio 0.5 and 0.185 at 1.5: below it only above 1 (sysid._zone_heat_loss against ThermalParameters.house_heat_loss_base; the ratio's range is 0.3 to 3.0, const.py)

### D6-s7-05 D16.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D16.md`

- L46 (false): not every `services.async_call` is listed: READ_ONLY_DOMAINS (weather) calls are excluded (tools/audit/enumerate.py:73,149), e.g. coordinator.py:4574

### D6-s7-06 D6.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D6.md`

- L14 (false): nothing orders D6 before D5's comment pass: audit-find.js:150 puts D5-s1 and D6-s1 in box B1 and the boxes are dispatched together (audit-find.js:638)

### D6-s7-07 D8.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D8.md`

- L45 (false): no 'first hour' list exists in README.md, docs/ or the card (no match for 'first hour')

### D6-s7-08 D9-criteria.md: 2 sentences the tree or its history contradicts

Severity low, hygiene, class I5. Value: 2; with one sentence taken out: 1.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/criteria/D9-criteria.md`

- L3 (false): D9.md's Metric definitions (dev/governance/dimensions/D9.md:20-43) define no solver-CPU-per-cycle (B1) and no memory-peak (B5) metric
- L16 (false): D9.md Traps (dev/governance/dimensions/D9.md:68-70) says only 'Pin threads before numpy'; no pinning to one core is stated there or in COMMON.md/README.md

### D6-s7-09 fix-review.md: 2 sentences the tree or its history contradicts, 1 on record at most

Severity low, hygiene, class I5. Value: 2; with one sentence taken out: 1.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/fix-review.md`

- L54 (stale): scoped prepr prints no D12-matrix line (no D12 in tools/pr/prepr.sh or ci_predict.py) and fixer.md:68-70 (step 5) asks only for bare self-test lines; a98364af36 removed 'D12 matrix check' from it, not from fix-review.md:60
- L138 (stale): fix-review.md now numbers 18 steps (step 18 Simplicity/matrix, fix-review.md:130, added by da9e22602b), not 17 as 'steps 1 to 17'

### D6-s7-10 proposal-triage.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/proposal-triage.md`

- L14 (stale): dev/audit/README.md:78-82 no longer states the exemption (cut by 75e91b6f67); it only points back to proposal-triage.md and ratchet-budgets.md, where the text is (ratchet-budgets.mdc:105)

### D6-s7-11 standing-dispatch.md: 2 sentences the tree or its history contradicts

Severity low, hygiene, class I5. Value: 2; with one sentence taken out: 1.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/standing-dispatch.md`

- L3 (false): queue_pre_flight.py:2-20 validates a merge queue's admission preconditions before the train; it does no dispatch routing of three queues to low/mid/top models
- L7 (false): card C8 does not refuse at bus.sh dispatch: it is graded when a merge verdict is posted (bus.sh:667-697, post_verdict); only C4 refuses in dispatch (bus.sh:998-1001)

### D6-s7-12 standing-merge.md: 3 sentences the tree or its history contradicts

Severity low, hygiene, class I5. Value: 3; with one sentence taken out: 2.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/standing-merge.md`

- L8 (false): merge_train.py routes serial only workflow/claim/grader/budget/bot-head (merge_fastpath.py:60-72); a code-owned policy head (CLAUDE.md classes None) batches, its approval posted under --mandate (merge_train.py:236-239 doc, policy_approve :4235)
- L8 (false): merge_pr.sh takes no --merge flag: its usage is <pr> <sha> <evidence-dir> <owner|app> [--mandate id] [--ready] [issues] (merge_pr.sh:2, arg loop ~:590); it always runs gh pr merge --merge itself (:654)
- L24 (false): empty stdin is not silent: preflight.sh still runs check 5 and prints the 'policy corpus' line and 'clean no refusal' (preflight.sh, final say lines)

### D6-s7-13 verifier.md: 1 sentence the tree or its history contradicts

Severity low, hygiene, class I5. Value: 1; with one sentence taken out: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/verifier.md`

- L3 (false): Over SHARD_SIZE (15) findings a dimension gets several verifiers, split by finder seat: .claude/workflows/audit-verify.js:75, shardsFor :160, 'verifiers split by finder seat'

### D6-s7-14 plan-2026-09-open-issues.md: 144 sentences the tree or its history contradicts, 21 on record at most

Severity low, hygiene, class I5. Value: 144; with one sentence taken out: 143.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/programme/plan-2026-09-open-issues.md`

- L14 (stale): Model routing now says every seat runs as a Claude Code subagent, not a Cursor Task agent (dev/programme/plan-2026-09-open-issues.md:2101-2107)
- L154 (stale): no seat writes a per-PR dev/programme/delivery/<N>.md row any more (dev/governance/rules/delivery-status-tracking.md step 1, card C5)
- L172 (stale): W3-G1 merged as #454 (1585435c24), so it is no longer the next seat
- L174 (stale): W4-G10 (S9) has since landed (#557 through #666) and Wave 4 is closed (dev/programme/plan-2026-09-open-issues.md:352)
- L177 (false): 34 items: the collision table it cites lists lanes of 12+9+6+4+2 = 33 items (dev/programme/plan-2026-09-open-issues.md, 'UX programme' table)
- L182 (stale): the docs-examples row is now done, not todo (custom_components/heatpump_optimizer/quality_scale.yaml:130-131)
- L182 (stale): the flip no longer waits: docs-examples is done with the Blueprints Exchange listing cited (quality_scale.yaml:20-21,130-131)
- L190 (stale): row says 'in review' but PR #1057 merged as 117663a (v6.5.1)
- L191 (stale): row says 'in review' but PR #1056 merged as c662274
- L191 (false): The one non-matching subject is 7dd68dd, not a direct push: it adds the row of PR #898 ('written before the merge, and it is this pull request'), a squash merge whose title lost (#898)
- L192 (stale): tools/release/stamp.py now reads the window with --first-parent (window_log_args, stamp.py:492-500); fixed by #1057
- L192 (stale): status 'open, unscheduled' no longer holds: #1057 merged as 117663a fixed the enumerator
- L192 (stale): the enumerator's log now carries --first-parent and its own format (stamp.py:500), not `git log <range> --format=%s`
- L193 (stale): row says 'in review' but PR #1058 merged as cb30d98
- L194 (stale): row says 'in review' but PR #1061 merged as b36d47c
- L194 (stale): decided since: dev/governance/dimensions/D11.md:12 hands cost and DORA's four keys to D13.md (#1073)
- L195 (stale): row says 'in review' but PR #1062 merged as e2300dc
- L195 (stale): 'the merge waits on per-pull-request approval' no longer holds: #1062 merged as e2300dc
- L196 (stale): row says 'in review' but PR #1064 merged as 2f15d9b
- L196 (false): tools/audit/prepr.sh at the merged head is not the 0694633 blob (the e2300dc absorb changed it, 7+/2-); only three of the four authored files are identical
- L197 (stale): row says 'in review' but PR #1063 merged as 5ffe0d9
- L198 (stale): row says 'in review' but PR #1071 merged as 059f047 (and the publish lane has since been removed)
- L199 (stale): row says 'in review' but PR #1075 merged as 0ef1ea5
- L199 (stale): 'exact wording waits on the owner's approval before merge' no longer holds: #1075 merged as 0ef1ea5
- L200 (stale): row says 'in review' but PR #1073 merged as fee0507
- L200 (stale): 'still owes a merge verdict and green checks': #1073 merged as fee05075fb with 'Fix review: merge b64cfd1'
- L201 (stale): status says 'in review - PR #1074'; #1074 merged as a56da1e1a0
- L290 (stale): README.md:10 badge now links an absolute GitHub LICENSE URL; tests/entities.py:1548 says the defect is gone
- L335 (stale): W4-G10 is done (dev/archive/rosters/wave-4-groups.json: stage done, merged_pr 666) and Wave 4 is closed
- L340 (false): 3L-G2 (2abe2f7a2a) made node recording abort without strace ('closure: node recording requires strace'); it did not unblock a full derive on macOS
- L385 (stale): coordinator.py coverage landed as six tranches (roster note 'Tranche 6 of 6'), not four
- L401 (false): Not silent: v6.3.15 coordinator.py logs _LOGGER.error('Optimization failed', exc_info=True) and raises the persistent 'solve_failures' repair issue (strings.json 'Optimization keeps failing')
- L402 (stale): 'unstamped': 6cd2c28 is in tag v6.3.17
- L403 (stale): 'unstamped' and docs/HANDOVER.md: b6a21f1 is in tag v6.3.17 and the handover is dev/programme/HANDOVER.md
- L409 (stale): tools/audit/round4/ moved to dev/audit/rounds/round4/ and no RESUME.md is there
- L416 (stale): 'unstamped': c68259b is in tag v6.4.4
- L417 (stale): 'unstamped': c247770 is in tag v6.4.4
- L440 (stale): the block greps docs/plan-2026-09-open-issues.md, which is now dev/programme/plan-2026-09-open-issues.md
- L452 (stale): most PRs merged since #375 are not mentioned in this file (about 2678 of 3235 merge numbers)
- L452 (stale): .claude/rules/delivery-status-tracking.md: the record is the PR list and #3394; no seat writes a per-PR row, so a missing number is no longer a row this document owes
- L492 (stale): W5-G1 has landed (#596, plan line 617), so #504 is no longer merely 'scheduled' as its precondition
- L516 (stale): the lane no longer counts the A4 injected fault (tests/nightly_ha.py:3819-3828 excludes it) and the probe window was fixed by #763 (ba81d36)
- L517 (stale): the lane no longer counts the A4 injected fault (tests/nightly_ha.py:3819-3828 excludes it) and the probe window was fixed by #763 (ba81d36)
- L518 (stale): the lane no longer counts the A4 injected fault (tests/nightly_ha.py:3819-3828 excludes it) and the probe window was fixed by #763 (ba81d36)
- L519 (stale): the lane no longer counts the A4 injected fault (tests/nightly_ha.py:3819-3828 excludes it) and the probe window was fixed by #763 (ba81d36)
- L535 (stale): one identity no longer authors and approves: hpo-author opens and hpo-approver approves (tools/pr/app_push.sh, app_approve.sh; decision 0009)
- L535 (stale): the corpus is now ten rules (dev/governance/rules/) and 18 role contracts (dev/governance/roles/), not nine and seven
- L535 (stale): the enumerator is tools/policy/figure_census.mjs; .claude/workflows/figure_census.mjs no longer exists
- L538 (stale): #732 merged (83b1645), so #679 is not 'open on branch awaiting approval'; figure_lint.mjs now lives in tools/policy/
- L544 (stale): docs/HANDOVER.md is gone (now dev/programme/HANDOVER.md) and its traps are unnumbered bullets (line 315 on), so there is no 16-18 renumbering to fix
- L544 (stale): HANDOVER.md is no longer policy: CLAUDE.md excludes dev/programme/HANDOVER.md from the policy set
- L590 (false): a blocked tag push is not one of stamp.py's refusals: it is reported and returns exit 3, distinct from a refusal, with nothing rolled back (tools/release/stamp.py:3225-3238; a2c4982 message)
- L599 (false): the list is not complete: record PRs merged before it was written are missing, e.g. #413, #434, #442, #446, #450, #452, #459, #508 (git log: 00d8079, bd4bb99, 24c5f07, e744792, 6cc3318, cd4c5a5, a5797eb, e46fb15)
- L600 (false): at the merged head the count re-derives to 70 entities (57 sensors), not 69 (f0042ad message; README.md at f0042ad line 337 'All 70 entities')
- L626 (false): preflight's 0 of 3 is not because the figures are spelled as words: HANDOVER at 3b5a318 trap 12 says rewriting all three with digits leaves them just as clean
- L627 (false): a killed run does not report success: held-open stdin blocks and reports 143 when killed; it is empty stdin that prints clean and exits 0 (5a7c9e6 message and orchestrator.md diff)
- L632 (false): the rosters used four stage values (done, in-review, pending, blocked), not six, and a pending/blocked group was not skipped: it fell to the fresh-fixer branch (web-fix-wave.js at 6438406~1 lines 271-292; 6438406 message)
- L632 (false): there is no `STAGES` definition: the symbols are STAGE_ALIASES and KNOWN_STAGES (web-fix-wave.js at 6438406 lines 163-164)
- L641 (false): _async_save is a prefix of twelve method names at 6b71e85^1 (eleven in coordinator.py, one in config_flow.py), not five; the rest holds
- L666 (false): Only two of the three sites say why in place (__init__.py cancel callback, frontend.py getattr); b8de27d adds no comment at the services.py parsed-expiry local
- L716 (false): nightly-ha and slow run on workflow_dispatch as well as schedule (tests.yml nightly-ha/slow `if:` at 4e287241c8)
- L721 (false): GITHUB_TOKEN is also on the --stats and sunset steps of governance.yml at e49b2fb168; #720 only added it to the record step
- L728 (false): at a07f435e8a docs/HANDOVER.md is 408 lines against a cap of 406: over its cap, not at it
- L728 (false): the re-flow did not leave the handover at its cap: 408 lines at a07f435e8a against cap 406
- L728 (false): the handover landed at 408 lines against its 406 cap (a07f435e8a), over rather than at it
- L728 (false): the handover is not at its cap: docs/HANDOVER.md has 408 lines against a cap of 406 at a07f435e8a
- L728 (false): the handover was over its cap, not at it: 408 lines vs 406 at a07f435e8a (writing-for-agents.md 65/65 is right)
- L734 (false): stale_claims_judged was added to env_drift.py by #662 (2d06e06573); #658 (ac423c839a) did not touch env_drift.py
- L746 (stale): at the baseline rows are one file per pull request (dev/programme/delivery/N.md) and no seat writes a per-PR row (delivery-status-tracking.md rule 1), so there is no shared anchor
- L746 (stale): two record pull requests no longer collide at one anchor: rows are separate files under dev/programme/delivery/
- L749 (stale): a record-class merge (rows, carry ledgers, plan only) merging without a row no longer reddens record (tools/policy/policy_lint.mjs mergeRecordClass / RECORD_CLASS_RES)
- L781 (stale): cites docs/decisions/0010-merge-commits-on-main.md; the record is now dev/governance/decisions/0010-merge-commits-on-main.md
- L833 (stale): status says #722 is open awaiting approval; it merged as e713ab4
- L844 (false): at a6d7a14 optimizer.py had 0 errors (census 83, all coordinator.py; scipy-stubs pinned, max_cc 50), not 52 to 4
- L844 (false): no residual of 4: at a6d7a14 tests/typing_budgets.json census is 83 (none in optimizer.py) and tests/structure_budgets.json max_cc is already 50
- L845 (false): #303's census read 0 at 4da4cce (tests/typing_budgets.json "errors": 0), not 4
- L845 (false): at 4da4cce wave-5-groups.json has W5-G4 resume stage "in-review", not done (flipped later, in #812)
- L845 (false): census was never 4 after #769: tests/typing_budgets.json reads 0 at 4da4cce, before #772
- L849 (false): the breakdown 6+7+3+7=23, not 19; the commit gives 7 aborts, 3 store arms, 2 shadowed inputs, 1 ordering check, 6 production facts
- L850 (false): #842 also changed docs/HANDOVER.md (25 lines each way), not only tests, the row and the roster
- L851 (false): #858 also changed docs/HANDOVER.md (20 lines each way), not only tests, the row and the roster
- L856 (false): the roster change at #757 is one line (git diff 5eb606c9b0^1 5eb606c9b0 -- .claude/workflows/wave-3l-groups.json: the note only), as the same row says later ('one changed line in the roster')
- L939 (false): not every row is `reported`: at ea0e045 tools/audit/round4/ledger/findings-index.tsv gives D9-06 status 'quiet-confirmed' (D11-06/07 'reported (provisional)', the D3 rows 'survivor')
- L949 (false): delivery-status.json as #972 committed it (f593eee) holds 15 rowed / 0 pending / 0 overdue, not 14 (docs/delivery-status.json at f593eee, counts.rowed = 15)
- L997 (false): the guard is not in Home Assistant 2025.5.0 or 2025.7.4 and first appears in 2025.8.0 (helpers/update_coordinator.py of the released wheels; probe ha_wheel_frame.py); the merged check says 2025.8 too
- L997 (false): the guard is not in Home Assistant 2025.5.0 or 2025.7.4 and first appears in 2025.8.0 (helpers/update_coordinator.py of the released wheels; probe ha_wheel_frame.py); the merged check says 2025.8 too
- L1000 (false): the +4 feature checks are #1013's (b2478d4, tests/features.py), not #1010's: 2e9a4d8 does not touch tests/features.py (#1010 supplies the +2 entities checks)
- L1057 (stale): sizer no longer targets max_excursion_c exactly: it targets max_excursion_c - SIZING_NOISE_HEADROOM_C (0.15 K) first (sysid.py:92, _size_step_power ~sysid.py:2013-2040)
- L1057 (stale): the knife-edge was removed by SIZING_NOISE_HEADROOM_C = 0.15 (sysid.py:85-92)
- L1067 (false): the same section's lane table sums to 33 items (B12 C9 D6 E4 F2), not 34 (dev/programme/plan-2026-09-open-issues.md, table under this heading)
- L1069 (false): 'Thirty-four' items: the lane table in the same section sums to 33 (12+9+6+4+2)
- L1075 (stale): docs/ is still an INERT prefix but INERT_EXCEPT now puts docs/configuration.md, architecture.md, dashboard-card.md and others in recorded closures, so a docs edit can select scripts (tests/closure.py:599-800)
- L1075 (stale): coordinator_loc is no longer a budget: merged into max_class_loc (tests/structure.py:205; tests/structure_budgets.json)
- L1081 (false): the table under it shows three lanes colliding with remaining wave stages (D: W5-G2; E: S11/W5-G3; F: S12/S13, W5-G4, W5-G7), not two
- L1099 (stale): coordinator_loc no longer exists as a budget; it was merged into max_class_loc (tests/structure.py:205)
- L1105 (stale): hacs.json no longer sets render_readme (hacs.json; removed by 80bf468d83; tests/entities.py:1444-1446 says HACS does not know the key)
- L1124 (stale): the README licence badge now links an absolute URL, so that defect is gone (README.md:10; tests/entities.py ~1590 says 'used to be a defect')
- L1124 (stale): rule 3 is now pinned: tests/entities.py transcribes the rewriter (_HACS_LINK, ~1558) and fails on a later '://' on the line
- L1132 (stale): C4 has landed (#633): the contrast witness already covers dark theme and graphics, so it no longer 'fails immediately' (tests/card_browser.mjs:103,494)
- L1147 (false): #385 (W1-G10) closed #247 #248 #249 #250 #252, not #251; #251 belongs to #402 (commit 48f4263 subject; wave-1b-groups.json)
- L1149 (false): #433 was not a record PR: it is the W1-G16 fixer PR (Tidy up button, merge ac35bf8); 3bcea26 is a direct commit 'Record W1-G16 merge (PR #433, ac35bf8)'
- L1256 (false): at 8e99ad1e files on main did name the SHAs: .claude/workflows/web-triage.js:144 names 757e164 and docs/audit-2026-09.md:428,433 name c398fc8
- L1320 (stale): section 5 of delivery-status-tracking.md no longer states any seat grep/re-check (dev/governance/rules/delivery-status-tracking.md, item 5)
- L1359 (stale): dev/programme/HANDOVER.md no longer has an "Owed from #1116" entry
- L1377 (stale): #1119 has merged (1b22d4a245), so the deferral pending its merge no longer holds
- L1377 (stale): dev/programme/HANDOVER.md no longer records the two-branches-cannot-both-comply item as owed
- L1426 (stale): #1119 has merged (1b22d4a245), so "deferred pending its merge" no longer holds
- L1494 (stale): #1132 has merged (799d94e6b1), it is no longer in review
- L1504 (stale): #1132 has merged (799d94e6b1), it is no longer in review
- L1549 (false): CLAUDE.md rule 1 says nothing about a closure not scoping its own correction (neither at 9c06529e nor now, CLAUDE.md:23-29)
- L1617 (false): merged #623 (03af74bd) HANDOVER numbers run 1-15,17,18,16,19-25 with no duplicate; the duplicate 8/9/10 existed only on the branch before renumbering (commit message)
- L1617 (stale): tests/entities.py no longer cites any numbered trap; only tests/env_drift.py and tools/pr/prepr.sh (moved from tools/audit/prepr.sh) remain outside this file
- L1627 (stale): the HANDOVER cap deadlock was closed by #660 (graduation rule; plan Standing rules "CLOSED by #660"), so it is no longer true that the file can take nothing new
- L1627 (stale): Standing rules marks that constraint "CLOSED by #660", not owed work
- L1851 (stale): HANDOVER has no line cap since 2026-09-16 (tools/policy/policy_lint.mjs:498-501) and #660 landed the graduation rule (dev/programme/HANDOVER.md:317), so it can accept new facts
- L2024 (stale): the section is not unchanged from the protocol: it says 'Part of #201' and '#201' records where the protocol uses #3394 (.claude/workflows/web-fix-wave.js:419, dev/governance/rules/delivery-status-tracking.md:13)
- L2027 (stale): HANDOVER has no cap since 2026-09-16 (tools/policy/policy_lint.mjs:498-501; no row in policy_budgets.json)
- L2040 (stale): the living handover has no cap since 2026-09-16 (tools/policy/policy_lint.mjs:498-501), so nothing stops it taking new facts
- L2040 (stale): the living handover has no cap since 2026-09-16 (tools/policy/policy_lint.mjs:498-501), so nothing stops it taking new facts
- L2040 (stale): already resolved: #660 graduated traps and the handover cap was then removed (tools/policy/policy_lint.mjs:498-501)
- L2040 (stale): HANDOVER accepts findings again: no cap (tools/policy/policy_lint.mjs:498-501) and it is the durable record (dev/governance/rules/writing-for-agents.md 'One living handover')
- L2073 (stale): rule 2 gates on the PRODUCT verdict only; 'tests / closures' is a MACHINERY job, so a red closures does not stop a stamp (tools/release/stamp.py:23-28, tools/ci/gate.py:331)
- L2098 (stale): fix PR bodies carry 'Part of #3394', not #201 (.claude/workflows/web-fix-wave.js:419; dev/programme/HANDOVER.md:11)
- L2103 (stale): seats are also fired as separate cloud sessions: tools/audit/seat/cloud_dispatch.py dispatches fixer and reviewer roles, so they are not all subagents of one session
- L2103 (stale): pull requests are authored by the hpo-author app (tools/pr/app_push.sh), not under the claude-web identity
- L2109 (stale): seats are also fired as separate cloud sessions: tools/audit/seat/cloud_dispatch.py dispatches fixer and reviewer roles, so they are not all subagents of one session driven by hand
- L2109 (stale): seats are also fired as separate cloud sessions: tools/audit/seat/cloud_dispatch.py dispatches fixer and reviewer roles, so they are not all subagents of one session
- L2114 (stale): merges are a standing merge seat's work (dev/governance/roles/standing-merge.md), not the orchestrator's
- L2115 (stale): the current roster routes fixers and reviewers to claude-fable-5-2 as well (dev/programme/rosters/wave-r12-groups.json fixerModel/reviewerModel), not to Opus 5 alone
- L2117 (stale): the current roster routes fixers and reviewers to claude-fable-5-2 as well (dev/programme/rosters/wave-r12-groups.json fixerModel/reviewerModel), not to Opus 5 alone
- L2119 (stale): the current roster routes fixers and reviewers to claude-fable-5-2 as well (dev/programme/rosters/wave-r12-groups.json fixerModel/reviewerModel), not to Opus 5 alone
- L2131 (stale): Fable is routed: RULINGS.md 2026-11-15 reserves it for the most complex architectural work and rosters name claude-fable-5-2
- L2131 (stale): there is no absence: Fable is routed (dev/programme/RULINGS.md; wave-r12-groups.json claude-fable-5-2)
- L2135 (stale): rosters carry full ids (claude-fable-5-2, claude-opus-5-5) which RANK {haiku,sonnet,opus} does not rank (.claude/workflows/web-fix-wave.js:88), so tokens do not all map
- L2166 (stale): at this tree a test file selects 4 or 6 scripts, optimizer.py 39 and coordinator.py 34 (python3 tests/closure.py select --files <f>); only the card's 10 still holds
- L2196 (stale): agents may pass --allow-red when the red's cause is established as not the PR's and recorded (dev/governance/roles/orchestrator.md section 11; dev/programme/HANDOVER.md step 7)
- L2213 (stale): the Delivery-status table is frozen (plan:157) and the wave record goes on #3394, not #201 (.claude/workflows/web-stamp.js:168)
- L2215 (stale): volatile state, including running seats and next action, goes on #3394 (dev/governance/rules/writing-for-agents.md 'Volatile state goes on #3394')
- L2232 (false): lanes B-F had a roster when this was written and have one now: dev/archive/rosters/wave-ux-groups.json lists B1..F2 (added ac84d86c26, before f0042ad183)
- L598 (false): they do not predate the wave rows: the plan's wave table came with #375 on 2026-09-03 and wave 1a's record with #380; #391, #392 and #393 merged later on 2026-09-04
- L633 (false): records already covered four of the ten: on the tree before #612 the record check names six merges without a disposition (#601, #604, #607, #608, #610, #611), and #602, #603, #605 and #606 were already in the plan or the handover
- L966 (false): 6 of 18 and 0.486 to 1.329 reproduce, but (0.24, 0.24) to (23.0, 2.0) is the range of the harness's three houses: the shipped presets' derive() also gives (26.5, 2.0), masonry of before 1960 on a heated basement at 200 m2
- L1228 (false): the two ratio figures are those of 70 C water alone, not of 'any ratio': at the commit that wrote them (f7b58811cf) the 55 C ratio gives -0.01039/K and -0.03810/K, the 45 C one -0.00635/K and -0.02667/K
- L2006 (stale): the cited branch claude/dazzling-gauss-7l3u2b is no longer on origin and 30c57744a is no object of the repository, so the citation cannot be followed

### D6-s7-15 D15.md's timeline replay cannot run: debug_replay.py --bundle crashes on every bundle with stores

Severity low, bug, class new. Value: 3 of 5 commands; with `--fix`: 0.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/replay_bundle.py`

D15.md step 5 (L25) and step 8 (L28) prescribe debug_replay.py over a bundle, and all three of those forms end in a traceback on the synthetic bundle the brief names as its null control. tools/replay/debug_replay.py:enable_store_loads swaps in an async_create_task that returns None after asyncio.run(coro); custom_components/heatpump_optimizer/entry_tasks.py:55 then calls add_done_callback on that None. tests/harness.py's own double returns an EndedTask. Every debugger bundle carries stores, so the swap is always on with --bundle; only a fixture without stores replays. Resembles D6-s7-07 (D15.md, one claim, whose sentence was not named to this seat), which may be one of the two sentences.

## Non-findings

- known open D6-s7-05 still reproduces: dev/governance/dimensions/D13.md holds 5 contradicted sentence(s), no more than the 5 on record: contradicted=5 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D13.md`)
- known open D6-s7-10 still reproduces: dev/governance/dimensions/D3.md holds 1 contradicted sentence(s), no more than the 2 on record: contradicted=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D3.md`)
- known open D6-s7-11 still reproduces: dev/governance/dimensions/D4.md holds 1 contradicted sentence(s), no more than the 1 on record: contradicted=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D4.md`)
- known open D6-s7-12 still reproduces: dev/governance/dimensions/D5.md holds 1 contradicted sentence(s), no more than the 2 on record: contradicted=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D5.md`)
- known open D6-s7-14 still reproduces: dev/governance/dimensions/D7.md holds 3 contradicted sentence(s), no more than the 3 on record: contradicted=3 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D7.md`)
- known open D6-s7-16 still reproduces: dev/governance/dimensions/D9.md holds 2 contradicted sentence(s), no more than the 2 on record: contradicted=2 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/dimensions/D9.md`)
- known open D6-s7-18 still reproduces: dev/governance/roles/COMMON.md holds 4 contradicted sentence(s), no more than the 5 on record: contradicted=4 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/COMMON.md`)
- known open D6-s7-19 still reproduces: dev/governance/roles/designer.md holds 1 contradicted sentence(s), no more than the 1 on record: contradicted=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/designer.md`)
- known open D6-s7-21 still reproduces: dev/governance/roles/fixer.md holds 4 contradicted sentence(s), no more than the 4 on record: contradicted=4 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/fixer.md`)
- known open D6-s7-22 still reproduces: dev/governance/roles/orchestrator.md holds 9 contradicted sentence(s), no more than the 9 on record: contradicted=9 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/orchestrator.md`)
- known open D6-s7-23 still reproduces: dev/governance/roles/standing.md holds 1 contradicted sentence(s), no more than the 1 on record: contradicted=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file dev/governance/roles/standing.md`)
- known open D6-s7-01, D6-s7-25 still reproduces: docs/CONTRIBUTING.md holds 4 contradicted sentence(s), no more than the 6 on record: contradicted=4 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO" --file docs/CONTRIBUTING.md`)
- 2094 claims of the 43 files hold against their executed check: true=2094 check_errors=0 mismatches=0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO"`)
- every link of these files to this repository's own GitHub pages and to slsa.dev answers: links=448 not_ok=0 (`python3 dev/audit/rounds/round13/D6/s7/link_heads.py dev/audit/rounds/round13/D6/s7/LINKS.tsv <urls.json>`)
- enumerate.py d16-writes does not crash on the repository: the crash seen in this box's export comes from untracked macOS ._*.py files: 1022 lines, exit 0 (`python3 -I tools/audit/enumerate.py d16-writes --cells, on a copy without ._* files`)
- the plan row that the frame guard of an entry-less DataUpdateCoordinator dates from Home Assistant 2025.5 is wrong; it first appears in 2025.8.0: 2025.5.0=0 2025.7.4=0 2025.8.0=1 (`python3 dev/audit/rounds/round13/D6/s7/ha_wheel_frame.py`)
- no contradicted sentence in: D10.md, D14.md, D17.md, D2.md, DX0.md, D10-criteria.md, D4-criteria.md, D5-criteria.md, architect-planner.md, design-review.md, evaluator.md, judge.md, plan-review.md, root-cause.md, standing-roster.md, standing-tick.md: contradicted=0 for each (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo "$REPO"`)

- the plan record states the figures its old commits still give: 13 and 11 matrix rows, the record check, the #606 brief repair, 1105 to 1112 entity checks: 13/0 and 11/2; rc 0/0 and 1/1; 1 and 0 errors; 1105 and 1112 (`bash dev/audit/rounds/round13/D6/s7/past_runs.sh matrix|record|brief|entities, each but the last also with --perturb`)
- the plan's coverage figures for coordinator.py at #788 and config_flow.py at #543 hold, and the leave-one-out at 8e99ad1: 83.32 to 85.35 %, 75 newly covered, 0 newly missed; 96.13 to 99.26 %; 90.42 against 90.41 or 90.42 % (`bash dev/audit/rounds/round13/D6/s7/past_runs.sh coverage <sha>`)
- the null control of #659, the #546 schema refusal and the #843 chip contrast hold: 12 held across 5 shapes at rc 0; outdoor refused at v6.3.16 and accepted at 137b6d5; 16.10:1 and 13.03:1 (`bash dev/audit/rounds/round13/D6/s7/past_runs.sh matrix659|tidy; contrast from the card source`)
- all 21 config_flow.py statements #543 covered are pinned one by one: killed=21 of 21; 0 of 21 with no mutation (`python3 dev/audit/rounds/round13/D6/s7/pin_mutants.py`)
- D0.md's winner-only polish figures hold at the merge of #2612: +0.15 %, flat -0.79 %, 1 of 6 cells worse (`bash dev/audit/rounds/round13/D6/s7/past_runs.sh polish`)
- D8.md's carried card_headline reading still holds at the baseline: 1 block and 1 interloper; 0 and 0 with the id added (`bash dev/audit/rounds/round13/D6/s7/past_runs.sh d8 [--perturb]`)
- the plan's ten decidable statements about the HACS README view hold on the published packages; the table renderer of its own is in home-assistant-frontend 20260128.6 and not in the copy inside hacs-frontend 20250128065759, and a bare '#a' src is kept as well: contradicted=0 of 10 (`node dev/audit/rounds/round13/D6/s7/hacs_pipeline.mjs`)
- four statements of D1.md, D9-criteria.md, D10.md and D11.md about Home Assistant and Scorecard hold: contradicted=0 of 5 (the fifth is part of a plan sentence) (`python3 dev/audit/rounds/round13/D6/s7/package_facts.py DIR`)
- D3.md's 'flat_prices may drift' holds: env_drift.py:_may_drift lists it at the baseline: 22 names, flat_prices among them (`PYTHONPATH=tests/hastub:tests, tests/env_drift.py:_may_drift('.')`)

### Sentences behind the known open entries

- dev/governance/dimensions/D13.md L41 (stale): GOV (tools/audit/round4/D11/governance_cost.py:83) now matches every governance-workflow job, pinned both ways by tests/entities.py:38046; no job is missing from it
- dev/governance/dimensions/D13.md L44 (false): histogram keys do not resolve that way: a role or dimension file's bare name (`fixer`, matching path fixer.md) is deliberately not claimed and stays verbatim, and -step-N and suffixed ids also resolve (tools/policy/policy_lint.mjs policyKeyIndex, frictionKey, ~:2770-2855)
- dev/governance/dimensions/D13.md L49 (false): proposal-triage.md does not exempt them from being priced against gain: they are exempt from the 20% bar only (dev/governance/roles/proposal-triage.md:28-29), so the benefit-outweighs-cost bar still applies
- dev/governance/dimensions/D13.md L55 (false): excluding a job does not move the rate by that job's count: a merge stays failed while any other check-run name is red, and one whose only red is excluded without a green gate leaves the denominator (dev/audit/rounds/round4/D11/dora_keys.py failing/kept/judged)
- dev/governance/dimensions/D13.md L75 (false): d11lib.py does not decode concatenated page objects one by one: it passes --paginate --slurp and parses one array once, then joins check_runs (tools/audit/round4/D11/d11lib.py api() and check_runs :203-206)
- dev/governance/dimensions/D3.md L25 (false): a finder's output has no `prescreened` list: the return schema's fields are findings, non_findings, harnesses, leads etc. (dev/audit/config/finding.schema.json; .claude/workflows/audit-find.js FINDING_REPORT); only the quiet-window prompt uses the word (audit-find.js:767)
- dev/governance/dimensions/D4.md L12 (false): the round driver's BASELINE.md says nothing about the browser lane's lock: Prepare records only paths, python, node and the Chromium path (.claude/workflows/audit-find.js:493) and calls prepare_baseline.sh --strip, which exits before writing its BASELINE.md (tools/audit/prepare_baseline.sh:238-243); only the non-driver full mode writes the lock recipe (:410-413)
- dev/governance/dimensions/D5.md L27 (false): (U+L) reads above the effective UA only when the lower-floor ratio is below 1; above 1 it reads below (sysid.py:221-223, thermal_model.py:631-689; sysid.py:538-543 says ABOVE (<1) or BELOW (>1))
- dev/governance/dimensions/D7.md L3 (stale): last_buffer_trajectory no longer exists in production (removed; tests/features.py:17375 says it is gone, e1a14f9f24)
- dev/governance/dimensions/D7.md L14 (false): presets.py defines no three building presets (4 STRUCTURES, presets.py:62-67); the three named buildings are tests/stress.py:861 BUILDINGS
- dev/governance/dimensions/D7.md L20 (false): CoordinatorContext is documented as immutable and republished by rebinding _ctx, 'so a holder of the old one keeps a consistent view' (coordinator.py:1801-1805), not write-once
- dev/governance/dimensions/D9.md L3 (false): only one of the two 2 ms yields sits between L-BFGS starts (optimizer.py:1526, _lbfgsb_restart); the other is between the DHW and space stages (optimizer.py:5502)
- dev/governance/dimensions/D9.md L23 (false): enumerate.py d9-solves prints solver call sites (path/solve X <- file:line), no two-zone DHW or single-zone solves (tools/audit/enumerate.py:617)
- dev/governance/roles/COMMON.md L15 (false): COMMON binds every dimension, but owner-only (DX0) seats get an unstripped export: .claude/workflows/audit-find.js:380 'no path is stripped', so registers and backlog are there
- dev/governance/roles/COMMON.md L25 (false): DX0 seats write harnesses and reports under args.private_root, outside the export: audit-find.js:400 (privateDir, :370), dimensions/DX0.md Owner-only
- dev/governance/roles/COMMON.md L81 (false): A non-isolated seat cannot commit: its tree is a git-archive export with no .git and no git init (tools/audit/prepare_baseline.sh:287; COMMON.md line 15)
- dev/governance/roles/COMMON.md L109 (false): A DX0 seat returns only {path, done}, not the JSON report: audit-find.js:401 (schema OWNER_ONLY_REPLY)
- dev/governance/roles/designer.md L41 (false): brief_lint.mjs reads only roster/carry JSON; a markdown note errors 'could not be read as JSON' (tools/policy/brief_lint.mjs main(), line 1970ff; rules/brief-citations.md says it does not read role briefs)
- dev/governance/roles/fixer.md L70 (false): prepr.sh prints no 'bare self-test' line: the P797 code half (dev/programme/triage/r11-fold-in.md:51-56, group R11-INSTR-PREHANDOFF-CHECKS) is absent from tools/pr/prepr.sh and ci_predict.py; only the policy half merged (d7892d1)
- dev/governance/roles/fixer.md L91 (stale): docs/decisions/0011-app-authored-identity.md does not exist; the decision is dev/governance/decisions/0011-app-authored-identity.md (cited at dev/governance/roles/fixer.md:99)
- dev/governance/roles/fixer.md L101 (false): '--carry' moves no head: app_approve.sh --carry only prints 'CARRY: yes/no' and exits (tools/pr/app_approve.sh:831-836); the mover besides the orchestrator and bot is the recarry (app_push.sh --recarry, tools/pr/app_push.sh:7)
- dev/governance/roles/fixer.md L306 (false): mechanical rounds do count: blocked_rounds counts every blocked head regardless of class (tools/audit/seat/bus.sh:763-767); only a mechanical LATEST block is exempted (bus.sh:831), so earlier mechanical rounds count toward 3/4
- dev/governance/roles/orchestrator.md L25 (false): fixer.md step 9 (dev/governance/roles/fixer.md:138-141) is about correcting or deleting a wrong claim; it says nothing about describing an unopened artifact
- dev/governance/roles/orchestrator.md L59 (stale): docs/decisions/ no longer exists; the record is dev/governance/decisions/0010-merge-commits-on-main.md (moved by bc0f17ddb6)
- dev/governance/roles/orchestrator.md L84 (false): only tick and roster are retired; standing-merge.md:1 and standing-dispatch.md are live standing seats (standing.md:3), which sweep_template.md:70 restarts
- dev/governance/roles/orchestrator.md L111 (false): Seats other than the orchestrator write to GitHub: standing-dispatch.md:30 runs open_pr.sh (opens PRs) and :7 approve_held_runs.sh; standing-merge.md seats merge
- dev/governance/roles/orchestrator.md L126 (false): fix-review.md states no dispatch-at-green-CI rule; standing-dispatch.md:10-13 dispatches a reviewer at handoff before any PR/CI exists, and only a red holds one
- dev/governance/roles/orchestrator.md L173 (stale): dev/audit/README.md has no handover-rotation or ledger-clean rule; commit 75e91b6f67 cut the orchestrator rotation text, and README.md:71-77 points only to fixer.md, fix-review.md, standing.md
- dev/governance/roles/orchestrator.md L212 (false): a Track A diff is light, and its push to main is scoped GATE_SCOPE=auto, not FULL (.github/workflows/tests.yml:52-58, tools/ci/prelude.py:695-701)
- dev/governance/roles/orchestrator.md L213 (false): merge_pr.sh has no --merge flag (parses only --mandate/--ready; extra args are issue numbers, merge_pr.sh:608-615); Track B also includes .github/ (batch_build.py:222)
- dev/governance/roles/orchestrator.md L214 (false): a code-owned policy head is batched like any other under a policy mandate (merge_train.py:236-238); only workflow/claim/grader/budget route serial (merge_fastpath.py:64-72)
- dev/governance/roles/standing.md L29 (false): a red autofix job can have pushed: mutation-autofix with a survivor pushes the kills and then goes red (ci-autofix.md 'A survivor is red'; tests.yml push step then report step in mutation-autofix)
- docs/CONTRIBUTING.md L20 (false): ## Head need not name the 40-character head: checkPrBody accepts a 7-character prefix (tools/policy/policy_lint.mjs:8171), and an autofix chain or a carried review head besides (:8173-8179)
- docs/CONTRIBUTING.md L56 (false): a new tracked file outside docs/ can be accepted: the pull request's own dev/programme/delivery/<N>.md and a new blueprints/ file are class F (tools/pr/outside.py:212-218) and INERT by prefix (tests/closure.py INERT), so no closure edit is owed
- docs/CONTRIBUTING.md L60 (false): a fork's pull request is not tested like any other: the lane-skip step is closed to fork heads, which always run every lane it would skip (.github/workflows/tests.yml:2057-2067; decision 0017 Consequences), and mutation-pins and the three autofix jobs require a same-repository head (tests.yml:1363-1367)
- docs/CONTRIBUTING.md L60 (false): a production push does not run every lane: mutation-pins, nightly-ha, replay, setup-outcomes, graders-head-copy and nightly-status run on pull_request only (.github/workflows/tests.yml:1363-1365, 1535-1537, 1586-1588, 1629-1631, 1705, 1785)

## Harnesses

- `claimcheck.py`: the ledger engine; about 40 s for all files.
- `past_record.sh`, `past_rows.py`: called by checks that replay a past commit.
- `link_heads.py`: the link check.
- `ha_wheel_frame.py`: reads three Home Assistant wheels from PyPI.
- `past_runs.sh`, `pin_mutants.py`: figures of past commits, re-run there.
- `package_facts.py`, `hacs_pipeline.mjs`: statements about Home Assistant, Scorecard and the HACS README view, on the published packages.
- `cop_slopes.py`: the log-slopes of the COP law; `COP_RUN.txt` is its output at f7b58811cf.
- `replay_bundle.py`: the D15 brief's commands on the synthetic bundle.

## Not finished

- 728 claims stay undecided: no deciding source in the tree or the git history: GitHub comments, runs and issue state, session events, outside products, or a merge commit's own message as the only record. Obstacle tried: a second and a third pass searched the tree and the content of the named commits for each of them; what is left needs GitHub comments, reviews, runs or issue state, which COMMON.md bars D6 from reading, or records nobody kept. Each has its reason in LEDGER.tsv. The third pass also ran old commits and read published packages.
- host blocked (developers.home-assistant.io, img.shields.io): the HEAD check of each external link to these hosts. The orchestrator's note of 19:35Z reports that every link of the tree to them answers 200. developers.home-assistant.io, docs.github.com, genai.owasp.org and community.home-assistant.io are refused by this box's network.
- https://github.com/ossf/scorecard (D11.md) was not requested: this session may read no GitHub repository but tvofi/heatpump_optimizer.
- Part of the known open D6-s7-10, -12, -18, -01 and -25 was not found again: fewer contradicted sentences were found in those files than are on record, so the true rows of these files may hold misses. Whether D6-s7-07 is one of the two D15.md sentences of D6-s7-15 cannot be told from its title.
- Most true rows rest on a pattern match of the deciding file, flag, step or commit, not on running the behaviour the sentence describes.
- Runs of old commits used Python 3.14.7, numpy 2.5.5 and scipy 1.18.1 on this box, not the toolchain of their day; where a figure came out near but not equal (89.7 % coverage at 8e99ad1, 427 and 743 typing errors) the claim stays undecided.

## Leads

- tools/audit/enumerate.py:parse: a .py file that is not UTF-8 (here an untracked macOS ._*.py file in the seat export) ends the enumerator in a UnicodeDecodeError traceback; the comment on that line says only a missing source is refused
- tools/replay/debug_replay.py:enable_store_loads: its async_create_task double returns None, so any seat or person replaying a bundle with stores gets a traceback at entry_tasks.py:55; no check runs --bundle (D6-s7-15)

## Exposure

The task named the open findings of dimension D6 by title. The plan record quotes earlier findings and dispositions; commit messages and, at past commits, docs/audit-2026-09.md and tools/audit/round4/ledger/findings-index.tsv were read to decide the sentences that cite them. No GitHub API was read; 447 GitHub pages got a HEAD request. Part 2 also ran two earlier-round finder harnesses that the briefs or the plan name (round 4 D7 sysid_plant_r4.py, round 5 D8 naming_splits.py) and read the head and the unit key of round 4 D12 units.py; no earlier report was read. git ls-remote of origin was read for two cited refs.
