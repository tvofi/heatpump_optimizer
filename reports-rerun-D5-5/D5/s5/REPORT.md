# D5-s5, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 117 files, 4272 comment and docstring units.

## Method

Each unit was read beside its code by a helper agent, which named a code anchor or a contradiction. An executed check confirms every anchor. This seat judged every proposed contradiction and wrote an executed predicate for each one it kept. A fresh reader then tried to refute them: none of the 85 it was given was refuted, 8 were doubted on wording; 4 of those were dropped and one was narrowed. A second reader read 72 units blind.

| step | universe | examined | result |
|---|---|---|---|
| D5.M1 | 0 | 0 | No document lies in the cells: the enumerator prints no document row, so no reader path crosses them |
| D5.M2 | 0 | 0 | No heading and no link row lies in the cells |
| D5.M3 | 12197 | 12197 | Every printed row was classified by its carrier: 12152 in .py, 23 in .mjs, 22 in .sh files; 27 are file rows and 12170 string rows; none lies in a document outline prints (0 rows), so no row is a document paragraph that explains a mechanism |
| D5.M4 | 4272 | 4272 | LEDGER.tsv: 3695 true (executed code anchor), 91 false (executed predicate), 51 unverifiable, 435 no-claim (shebangs, pragmas, banners); text_ledger.py check --plant exits 0, unrowed=0 orphan=0 malformed=0 plant_refused=1 |

## Findings

41 findings, one per file, 91 false units; all low severity, hygiene.

### D5-s5-01 merge_train.py: 28 of 886 comment units contradict the code (C1)

- line 702 (`#a4cb2b2f3d`): says "`gate` is ci.yml's last job"; sweep-self needs gate and runs after it
- line 1486 (`#9ba4a78a6c`): says "Every Actions job-log read in the tree goes through here"; replay_draws.py, inherited_red.py and others read the log endpoint themselves
- line 2652 (`#fd3e3df7d9`): says "the newest failed one carry a stamp"; every failed entry must carry one
- line 3064 (`#b25616ea05`): says "when a GITHUB_TOKEN push put it there"; None once the head's pull_request runs are approved
- line 3113 (`#b498d526ed`): says "Reads only."; it runs git fetch, which moves the remote-tracking ref
- line 3250 (`#4406be31dc`): says "a HOTFIX name or kind "bug""; is_hotfix ignores kind; it reads the hotfix field or the name
- line 3345 (`#b0034fe334`): says "[] on any failed read"; one proof's failed read drops that proof alone
- line 3650 (`#ec1208307b`): says "and returns None; success returns"; every refusal raises Stop
- line 3966 (`#4f55010e8f`): says "the newest review at <h> must carry this body"; any approved review at the head carrying it passes
- line 3991 (`#78048f2fc1`): says "`self.mandate_read` here"; the method is _mandate_read; Train has no mandate_read
- line 4649 (`#9037d66214`): says "anything else parks the entry with the reason"; a settling approver review run with every context green waits as well
- line 4726 (`#25feab4313`): says "merge_tries x 30-s loop bounds the wait"; a wait is given back to the attempt count and bounded by polls
- line 4887 (`#7e2000a3d2`): says "(unreadable, or dated ahead of this clock)"; a hold dated ahead returns its negative age, not None
- line 4927 (`#4a66d9008f`): says "release the worktrees, then the hold, ignoring a second stop"; it resumes the paused CI as a third step
- line 5341 (`#eb967b39eb`): says "the merge_fastpath classes that route it serial"; a GITHUB_TOKEN tip adds BOT_ROUTE, which is no merge_fastpath class
- line 5475 (`#3f116ef484`): says "lie in the closure of every script the proof's failing jobs name"; a file in ONE failing script's closure is enough
- line 5647 (`#ff121620ef`): says "is a function of two things and nothing else"; grade_tree also runs undefined_collisions over base and head, which the key omits
- line 5239 (`#5cadda6761`): says "the verdict grammar's one Python reader"; churn_guard.parse_verdict reads the same first line
- line 6571 (`#ad0447e385`): says "`_outside_self_test` puts the real reader back"; no such function exists
- line 402 (`#a1365eaab5`): says "budget_raise_gate.stale_run"; budget_raise_gate has no stale_run
- line 6011 (`#5cfeab0815`): says "in spool order, then outside entries"; blast keys order the entries inside each rank
- line 6134 (`#ba56e7a7ba`): says "drain the spool into ONE new batch"; every batch drain_batches returns is appended
- line 6184 (`#e5d6893505`): says "Rules: `shape`, `open`, `base`, `verdict`"; a ninth rule, `readiness`, refuses too
- line 9907 (`#840a7a40ed`): says "the spool drains priority (HOTFIX) entries first, then critical-path, then arrival order"; front and roster-hotfix entries rank first, and outside entries with critical
- line 13686 (`#fe7af16723`): says "a `carry` PARK has none"; it is recorded with class PREFLIGHT_PARK
- line 9288 (`#ee6dacc619`): says "None an unreadable listing"; None makes one push's check-run read answer HTTP 502; `listed` False is the unreadable listing
- line 11230 (`#9ee5f796b0`): says "(ev/check-runs-head.jsonl)"; no such file is tracked
- line 11711 (`#73b8f806f2`): says "asks head_ready's table through `Train.readiness`"; classify_cmd calls readiness_facts and head_ready.decide itself

### D5-s5-02 orchestrator_tick.py: 6 of 330 comment units contradict the code (C1)

- line 1691 (`#9d634c83e7`): says "(dispatch/fixer-<topic>, handoff/<topic>, handoff-wip/<topic>)"; SEAT_REFS lists five families
- line 1816 (`#ed0300baa2`): says "`n/a` for a group with no predecessor"; it returns `(no predecessor)`
- line 2637 (`#1d97026087`): says "Each ORPHAN line is printed whole"; a held topic's repair word is rewritten to `held by ruling`
- line 805 (`#2429bc9aed`): says "One `ls-remote` over the handoff families"; one ls-remote per family: three
- line 1387 (`#dd411a6814`): says "One batched GraphQL read for every open PR's updatedAt"; only the first 50 pull requests are read
- line 169 (`#fd91ec9c86`): says "(budget_raise_gate's own shape)"; the gate also takes `issuecomment-<id>`, which the tick's pattern misses

### D5-s5-03 corpus_mirror.py: 5 of 104 comment units contradict the code (C1)

- line 2 (`#9030ef040c`): says "[--checkout DIR]"; the parser refuses --checkout
- line 657 (`#89851b6ad8`): says "in a way a later run cannot repair"; a failed depth-1 fetch returns 1, and the next run fetches again
- line 119 (`#332aa3b5c3`): says "an asset or artifact above this"; the cap is read for release assets alone; no artifact is read
- line 136 (`#67f3bda79c`): says "Any other state is no answer"; answered() also takes every `refused: ` state
- line 1252 (`#2df97d4943`): says "MemoryError is no Exception's child"; issubclass(MemoryError, Exception) is True

### D5-s5-04 closeout.py: 3 of 63 comment units contradict the code (C1)

- line 2 (`#1ebab90c7d`): says "[--json]"; the parser has no --json
- line 323 (`#b5d662fcff`): says "A count that cannot be read is None, never 0"; a failed tag, worktree or branch read counts 0
- line 440 (`#d15fad48f7`): says ""problems": [...]}"; the returned dict carries a fourth key, gc

### D5-s5-05 cloud_relay.sh: 3 of 322 comment units contradict the code (C1)

- line 875 (`#5760c14897`): says "is recorded as applied and left alone"; a body newer than the head is owed and NOT recorded
- line 572 (`#6ac97ca85b`): says "or a detached worktree of this checkout at <head>"; review_freeze reads bus.sh's dispatched record alone
- line 2668 (`#1901cfe3c6`): says "body_push.sh keeps each refused body as a NEW parentless commit"; a second refusal is committed onto the kept ref's tip

### D5-s5-06 runs.py: 2 of 36 comment units contradict the code (C1)

- line 54 (`#b04afbe40d`): says "times the horizon's dearest price"; commit prices it at the largest ABSOLUTE price: a -0.5 hour beside 0.1 gives 0.5
- line 114 (`#37ecbd9289`): says "infinite where the scalar is out of bounds"; commit's own rule charges a finite `fine * outside`

### D5-s5-07 archscore_layering_seam_census.py: 2 of 24 comment units contradict the code (C1)

- line 86 (`#9fd7cfc015`): says "as the product of the statement slots against their relations plus the dynamic and guard slots"; keys() also yields read_* slots
- line 287 (`#bf0aeda515`): says "is planted here without a second edit"; snippet() returns the guard spelling for any slot it does not name

### D5-s5-08 beat_jobs_selftest.py: 2 of 53 comment units contradict the code (C1)

- line 1 (`#c0ba364f9a`): says "no subprocess"; the loop-cwd cases start and poll real child processes
- line 1150 (`#408eccde1e`): says "No row runs git itself"; the gantt row runs git fetch and git show

### D5-s5-09 beatd.py: 2 of 65 comment units contradict the code (C1)

- line 1036 (`#1ef1aa0788`): says "no PATH: the fixture sets it"; _shim_env sets PATH from the environment
- line 660 (`#e9438e44df`): says "Each case has a null control"; case6_beat and case7_cli carry none

### D5-s5-10 body_push.sh: 2 of 48 comment units contradict the code (C1)

- line 2 (`#1f89f53c5b`): says "leaves a parentless commit the push then refuses as a non-fast-forward"; a failed fetch exits 1 before any commit is made; only a failed ls-remote goes on without a parent
- line 14 (`#c5f6ee8df5`): says "and still exit 1"; the CARRY-LANDED refusal exits 4, and the test expects 4

### D5-s5-11 cloud_dispatch.py: 2 of 164 comment units contradict the code (C1)

- line 2 (`#7bfe6e790a`): says "or a reviewer with no --pr"; render accepts a reviewer with a topic and no --pr
- line 852 (`#ca35740f96`): says "(the verdict ref's commit count plus one)"; design_rounds leaves seat-refused commits out of the count

### D5-s5-12 finder_overlap.py: 2 of 25 comment units contradict the code (C1)

- line 58 (`#64a98be34a`): says "the one declaration, read by every caller"; paired_dims reads the raw key itself
- line 933 (`#09f308791f`): says "-> seat --prior-estimate"; the self-test never passes --prior-estimate

### D5-s5-13 hooks_setup.py: 2 of 33 comment units contradict the code (C1)

- line 2 (`#9b9c63e257`): says "liveness SessionStart, PostCompact hooks/liveness.py"; HOOKS wires liveness to UserPromptSubmit too
- line 256 (`#9989033c93`): says "each status line shape it reads"; the stub prints no UNREADABLE line, which liveness.py reads

### D5-s5-14 ledger.py: 2 of 80 comment units contradict the code (C1)

- line 916 (`#9fc895d7fc`): says "of every owed-family kind this module decides"; DESIGN-BUILD and DESIGN-REVIEW OWED have no arm
- line 850 (`#bbca103501`): says "A draft, DIRTY, BEHIND, UNKNOWN or an unsettled check (one_pr's) prints no merge level"; a draft or unsettled pull request whose merge state is CLEAN prints MERGE-READY

### D5-s5-15 loop_ledger.py: 2 of 66 comment units contradict the code (C1)

- line 812 (`#55c706560a`): says "two countermeasures"; the fixture holds three groups with an rca
- line 1333 (`#0f3346df15`): says "a two-commit repository"; the loop commits three times

### D5-s5-16 ancestry_tip_runs.py: 1 of 2 comment units contradicts the code (C1)

- line 2 (`#786f91d355`): says "(each SHA given, else each commit of"; the merged branches' commits are measured besides the SHAs given

### D5-s5-17 boost_freeze_fold_walk.py: hooks coordinator.fold_house_heat_loss, which is gone; the harness dies on load

- line 1 (`#0471d8242c`): says "patched on the coordinator module"; the coordinator module has no fold_house_heat_loss: the harness dies with AttributeError when loaded (harness_imports.py)

### D5-s5-18 ceiling_probe.py: 1 of 5 comment units contradicts the code (C1)

- line 1 (`#ccc0c41d23`): says "an arm whose symbols the tree lacks prints ``absent``"; one of the four arms has an absent branch

### D5-s5-19 pr_contract_shapes.py: 1 of 3 comment units contradicts the code (C1)

- line 2 (`#9bf6da3c7a`): says "step of .github/workflows/governance.yml"; governance.yml holds no pr-contract job; it has its own file, pr-contract.yml

### D5-s5-20 ci3885_light.py: 1 of 12 comment units contradicts the code (C1)

- line 316 (`#bb51224e64`): says "its line says jobs_unread"; the line prints `job listings unread`

### D5-s5-21 ci3885_queue.py: 1 of 15 comment units contradicts the code (C1)

- line 2 (`#d924196e5f`): says "It also counts minutes of jobs that never started"; it counts the jobs, one each, and publishes jobs_started_after_newer_head

### D5-s5-22 closing_keyword_ownership.py: 1 of 11 comment units contradicts the code (C1)

- line 89 (`#5281f0202c`): says "The twelve instances"; REVIEWER holds 13

### D5-s5-23 codescan_1217_regex.py: 1 of 22 comment units contradicts the code (C1)

- line 218 (`#d9719386e1`): says "3-token tails"; tails run to 4 tokens: range(0, 5)

### D5-s5-24 cop_dither_fabric.py: 1 of 8 comment units contradicts the code (C1)

- line 2 (`#c544fd54e5`): says "("no space interval ...") ``_interval_space_power`` returns for several gates"; the coordinator's method returns a float or None; the text is built elsewhere

### D5-s5-25 agy_cloud_admin_merge.py: 1 of 27 comment units contradicts the code (C1)

- line 2 (`#481d50d927`): says "unconditionally restores `enforcement: active`"; the finally block puts back the enforcement it read, and only if that was not disabled

### D5-s5-26 agy_cloud_dispatch.py: 1 of 16 comment units contradicts the code (C1)

- line 2 (`#02a14b525b`): says "fire --role fixer|reviewer|designer|design-reviewer --topic"; fire takes ROLES, ci-runner included

### D5-s5-27 agy_sync_from_claude.py: 1 of 9 comment units contradicts the code (C1)

- line 2 (`#c9cccc5f49`): says "skip if origin/main SHA + outputs match"; the fast path compares a digest of the sources' content, never the SHA

### D5-s5-28 beat_jobs.py: 1 of 64 comment units contradicts the code (C1)

- line 2 (`#e22227c2cb`): says "Outside `digest/` the one write is the pulse row's"; scorecard.txt, toolchain.txt and postmerge.drain.log are written outside digest/ too

### D5-s5-29 bottleneck_check.py: 1 of 20 comment units contradicts the code (C1)

- line 420 (`#e730069647`): says "(`judge`'s, or `state_of`'s)"; run_mutants plants in `worse` and `remembered` too

### D5-s5-30 churn_guard.py: 1 of 34 comment units contradicts the code (C1)

- line 211 (`#13ad757512`): says "`act(pr, c)` returns"; act is called with three arguments

### D5-s5-31 ci_pause.py: 1 of 21 comment units contradicts the code (C1)

- line 72 (`#6e695a93d4`): says "through train.run like every other read here"; _roster reads git through roster_lib, not train.run

### D5-s5-32 ci_predict_replay.sh: 1 of 3 comment units contradicts the code (C1)

- line 2 (`#d14ad1e379`): says "closures:<ci>/<predicted> mutation:<ci>/<predicted>"; each row ends in a fifth column, fast-unclassified

### D5-s5-33 ci_probe.py: 1 of 22 comment units contradicts the code (C1)

- line 107 (`#2be206fcc5`): says "JSON fields go as -F / --input"; only --input is ever sent

### D5-s5-34 content_guard.py: 1 of 28 comment units contradicts the code (C1)

- line 432 (`#6c50ab0f3e`): says "each case's content is on main or is empty"; the second-name cases use a new blob, `new here`

### D5-s5-35 delivery_row.sh: 1 of 11 comment units contradicts the code (C1)

- line 2 (`#8d28afa0c6`): says "refuses a head without its row"; dispatch no longer reads the row; bus.sh's self-test pins that

### D5-s5-36 failure_logs.sh: 1 of 10 comment units contradicts the code (C1)

- line 42 (`#bf5ee10584`): says "the one reader"; replay_draws.py reads the job-log endpoint itself

### D5-s5-37 gh_read.py: 1 of 64 comment units contradicts the code (C1)

- line 2 (`#df6848354f`): says "stated once in `INSTRUMENTS.md`"; INSTRUMENTS.md states no such rule

### D5-s5-38 handoff_push.sh: 1 of 28 comment units contradicts the code (C1)

- line 196 (`#e481010eaf`): says "the body's own "Fixes/Closes #N" lines"; `resolves #N` counts as well

### D5-s5-39 handover_prompt.py: 1 of 14 comment units contradicts the code (C1)

- line 2 (`#666735d150`): says "neither not-started nor done"; absorbed, refused and deferred groups are left out as well

### D5-s5-40 git_identity.py: 1 of 1 comment unit contradicts the code (C1)

- line 2 (`#c408a0dd60`): says "prints one `GIT-IDENTITY set` line"; one line per differing key: two when name and email both differ

### D5-s5-41 owed_watch.py: 1 of 47 comment units contradicts the code (C1)

- line 403 (`#87135fe74e`): says "every timestamp 60 min before now"; the world also stamps t+60, t+90, t+120 and t+300 seconds

## Non-findings

- 3695 units state something the code beside them shows: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/anchors.py` gives units=3695 anchors_missing=0; --perturb anchors_missing=3695
- 29 of the 30 Python harnesses under dev/audit/harnesses/{a,b,c}** load without a missing symbol or module (4 of them stop at a missing argument): `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/harness_imports.py` gives harnesses=30 load_failures=1; --perturb load_failures=0
- The cells hold no document, heading or link: `python3 tools/audit/text_ledger.py outline --dim D5 --seat D5-s5 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` gives 0 lines, exit 0
- Known open "sentences over 40 words" (D5-k3-51 to D5-k3-117, D5-s6-08, D5-s10-07) still reproduces; per file in C5_BY_FILE.txt: `python3 dev/audit/rounds/round13/D5/s5/sentences.py UNITS.tsv` gives long_units=292 in 66 files; --perturb long_units=0
- known open D5-s5-06 still reproduces: `grep -n 'HEARTBEAT_SECONDS =' tools/audit/seat/merge_train.py tools/audit/seat/orchestrator_tick.py` gives merge_train.py:1665 240, orchestrator_tick.py:219 480
- room_record.py (known open D5-s4-09 says 2 of 10 units): all 14 units at this baseline were read against the code and none contradicts it: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/anchors.py` gives 0 false units in room_record.py

## Proposed contradictions this seat turned down

- `custom_components/heatpump_optimizer/replay_doc.py#025d35fe1a` line 63: says CONF_* entry keys 'parsed from the installed const.py'; code loads it as a module via importlib at tools/replay/export.py:122 and takes conf_keys of the loaded namespace (export.py:159)
- `custom_components/heatpump_optimizer/room_record.py#b983196156` line 79: says the store refuses a save before the read lands (room_record.py:80-83); store.py:506 waits instead: await self.async_wait_for_read() in async_save
- `custom_components/heatpump_optimizer/running_cycle.py#1690d6e573` line 70: says silence as long as the stall (after which count starts over); code uses > at running_cycle.py:86, so a silence of exactly STALL_MINUTES is not silent
- `custom_components/heatpump_optimizer/runs.py#1ea2fc367a` line 92: says approach.entry_levels, approach.ramp_levels; Approach fields are entry, ramp (runs.py:97-98); entry_levels/ramp_levels are functions at approach.py:214,222
- `dev/audit/harnesses/ci-version-edit/recheck_stamp_forgery.py#18ab286f80` line 2: says three CI shapes; rows list four: recheck, pr-merge, main-push, schedule (recheck_stamp_forgery.py:75-88)
- `dev/audit/harnesses/ci3885_light.py#f74f5192e3` line 2: says a gate-sweep.yml job created in the prior hour and updated within 5 minutes; code filters gate-sweep workflow runs by created range and updated_at (ci3885_light.py:353-354)
- `dev/audit/harnesses/closing_keyword_ownership.py#2a89856040` line 109: says every printable ASCII separator, generated; PUNCT is a hand-typed literal at closing_keyword_ownership.py:111-114 omitting '#' and single '.'
- `dev/audit/harnesses/cop_scale_probe_sweep.py#862a779557` line 2: says latched self-setting rows off the configured scale; code counts selfset rows whose verdict is does_not_follow (not latched follows) with scale != 1.000 at cop_scale_probe_sweep.py:115
- `tools/audit/seat/agy_board.sh#92d7c30656` line 2: says Prints resume counts; code prints first 22 lines of RESUME-CURRENT.md (agy_board.sh:141) or r11/RESUME-auto.md, no counts
- `tools/audit/seat/agy_sync_from_claude.py#9249e59584` line 120: says render strictly < 24,000 bytes; code: header-minimal + CLAUDE.md returned at agy_sync_from_claude.py:130-131 with no size check; size refusal only in sync() at :266-267
- `tools/audit/seat/bare_array.py#2cd0512dc9` line 2: says a case in a plain ( ... ) subshell is not refused; code refuses it inside $( ) (self-test :311-312 expects hit at line 1)
- `tools/audit/seat/batch_build.py#974e3a77cf` line 2: usage synopsis omits plan's --name, --batch-ref, --keep-colliding (batch_build.py:1083-1085); check synopsis omits --roster/--roster-ref, --listing, --repo (batch_build.py:1076-1082)
- `tools/audit/seat/beatd.py#db2d24d4a6` line 1282: says the case runs over the case's own fixture on the (mutant-run path); no MUTANTS entry has case "7c" (beatd.py:1433-1564), plant() only runs MUTANTS' cases (beatd.py:1616-1622)
- `tools/audit/seat/beatd.py#a138962569` line 1431: says one predicate change per case; MUTANTS has 7 entries for case "3" (beatd.py:1445-1466) and 4 for case "2" (beatd.py:1439-1476)
- `tools/audit/seat/body_patch.sh#6b22f300d1` line 185: says live head read before anything else is done; code runs mint_identity (body_patch.sh:181) and a gh presence check (:179) first, read at :187
- `tools/audit/seat/bottleneck_check.py#461b243c72` line 2: says 'Nothing here re-reads a source'; live_metrics reads the roster via roster_lib at bottleneck_check.py:229 and critical_read at :233 before calling bottleneck_metrics
- `tools/audit/seat/bus.sh#a6872ffceb` line 2: header usage lists dispatch without --force (code bus.sh:954) and orphans without --exclude-topic (code bus.sh:1329)
- `tools/audit/seat/bus.sh#a45151fa0c` line 1007: says shadow row appended when last_merge_verdict != h; code appends whenever rh is set and no --nonce (bus.sh:1003-1014), so an explicit --reviewed-head equal to the head is still written (the die at bus.sh:1001 guards only the auto-derived rh)
- `tools/audit/seat/bus.sh#b58bf8ba6a` line 2971: says changed_files != 1 fails closed to normal dispatch; code accepts an omitted changed_files (cf is None) at bus.sh:890, and test bus.sh:3055 asserts that case stays exempt
- `tools/audit/seat/carry_fold.py#39448d6e36` line 180: says a drain op starting now takes the lease without waiting; code at carry_fold.py:182 records inside.append(fd is None) and the check at :186-187 expects [True], i.e. the drain op is refused while the fold holds the lease
- `tools/audit/seat/ci_pause.py#2f93907518` line 165: says an unreadable roster pauses; _open None makes pick return None (ci_pause.py:206-207), no cancel issued
- `tools/audit/seat/closeout.py#70e9f62fc0` line 543: says 0 = complete; dry run returns 0 with a group open (closeout.py:606-607; self-test asserts rc 0 at :877-878 with would REFUSE)
- `tools/audit/seat/cloud-setup.sh#755c7b606c` line 81: says the one way a script builds a throwaway repository is tests/throwaway_git.sh; closeout.py:625 builds one via tests/throwaway_git.py throwaway_git_init
- `tools/audit/seat/cloud-setup.sh#b740e55845` line 142: says every child runs with stdin from /dev/null; code runs children without it: line 146 W=$(mktemp -d), line 213 git -C "$W/r" config, line 215 git log inside $(...)
- `tools/audit/seat/cloud_dispatch.py#8fb45d61d6` line 129: says neither cloud_relay.sh handoff arm nor bus.sh orphans lists handoff-wip prefix; cloud_relay.sh:1012 and :1067 ls-remote refs/heads/handoff-wip/ (a handoff arm)
- `tools/audit/seat/cloud_dispatch.py#264526284d` line 1926: says carry_fold_arm lists handoff-wip/*; no carry_fold_arm defined or referenced in code under tools/ (only comment cloud_dispatch.py:1927); code at cloud_dispatch.py:1930 excludes handoff-wip from cloud_relay globs
- `tools/audit/seat/cloud_relay.sh#44e9111f23` line 2: says ledger written only after push-verdict succeeded; code writes it with no push_run in the delivered-guard branch at cloud_relay.sh:342 ('nothing pushed')
- `tools/audit/seat/cloud_relay.sh#c2fd95267d` line 552: says usage 'watch() [--interval N] [--once]'; code also accepts --confirm and --log at cloud_relay.sh:555
- `tools/audit/seat/cloud_relay.sh#599eac5e7e` line 1363: says --confirm logs POSTED or OWED; code logs only POSTED (posted() :195, logline); OWED goes to the level file via level_line/level_set, unposted() :196 writes stderr only
- `tools/audit/seat/cloud_relay.sh#d7ce04c204` line 1742: says update stub advances PR head to a new commit containing the handoff; code writes fixed sha $N40 (40 x a, not a commit) to the prs file at cloud_relay.sh:1743
- `tools/audit/seat/failure_logs.sh#169c1396ca` line 2: says needs gh and jq; main path uses only gh api --jq (failure_logs.sh:125); jq binary used only in self-test fake gh (failure_logs.sh:86)
- `tools/audit/seat/gantt_drift.py#d5dce8508a` line 236: says each old occurs exactly once in this file; code: "return idle + rest" occurs 2x (gantt_drift.py:88, :243) and "if d > late_h * 3600:" 3x (:81, :245, :246) in the same file; self_test counts only the text above the MUTANTS marker (gantt_drift.py:261)
- `tools/audit/seat/gh_calls.py#ecd1afc5cf` line 259: says a dir of symlinks to "the few utilities the shim runs"; code lists cat, sed, env, python3 which seat-gh never names (grep count 0 in tools/audit/seat/shims/seat-gh)
- `tools/audit/seat/hooks_setup.py#1bafaf2c75` line 482: lists tests/typing_budgets.json as read by cases(); hooks_setup.py has no read of it (only this line)
- `tools/audit/seat/loop_ledger.py#fca4962c4c` line 395: says a recorded escape the register lacks counts too; code adds every bugs-row key of the round's groups absent from the register, with no escape test (line 395)
- `tools/audit/seat/loop_ledger.py#790c8404fc` line 1072: says needle occurs once in this file; code counts only head, the text above the MUTANTS table (line 1233)
- `tools/audit/seat/loop_ledger.py#6bc2c23622` line 1503: says fix lands alone as #5 and docs lands two groups as #6; code merges branch alone as #5 (1504) and batch as #6 (1505); no branch named fix or docs is merged
- `tools/audit/seat/merge_train.py#9768ef0e89` line 11296: says job started ten minutes later; fixture swept started 08:42:30Z = 11m13s after sweep created 08:31:17Z (11310) and 11m16s after green END 08:31:14Z
- `tools/audit/seat/merge_train.py#9713a4d753` line 15048: says compact JSON; code merge_train.py:15049 json.dumps(x) default separators emit spaces
- `tools/audit/seat/merge_train.py#f285633698` line 3384: says polls=24 is ~5832 s; code sleeps min(POLL_SECONDS,HEARTBEAT_SECONDS)=240 s per poll (merge_train.py:3591, 1652, 1665): 24x240=5760 s, which the file's own note at 1651 gives as ~96 min
- `tools/audit/seat/merge_train.py#adf7f63f90` line 5232: lists the conditions for a verdict (on the bus, newest app comment is the tip's posting, is merge); code also refuses a merge verdict made stale by a blocked verdict at the same head (stale_verdict) at tools/audit/seat/merge_train.py:5259-5261
- `tools/audit/seat/merge_train.py#42db9cb189` line 5528: says 'both checks' (policy_lint, structure.py) read files in the worktree; code runs a third check, undefined-names, reading via git show at base/head/merge, at tools/audit/seat/merge_train.py:5565-5568
- `tools/audit/seat/merge_train.py#ebe87a0f14` line 5577: says a merge base git cannot read is a Stop, never a green on a guess; a merge-base that exits 0 with non-sha output returns [] (green) at tools/audit/seat/merge_train.py:5583-5584 (a non-zero exit does Stop; edge case)
- `tools/audit/seat/merge_train.py#da9b86bf51` line 5895: says a head still WAIT wait_cap_s after its skip stays skipped; code subtracts idle time (unreadable reads / Actions stalled), so the wait can run well past wait_cap_s after the skip, at tools/audit/seat/merge_train.py:5931-5934
- `tools/audit/seat/merge_train.py#34e597e259` line 6250: says posted-verdict gives merge_pr.sh; no tools/pr/merge_pr.sh in tree; posted-verdict is read by tools/pr/merge_main_bot.py:298
- `tools/audit/seat/merge_train.py#05e8eabb9e` line 6982: says poll sleeps only until the next beat is due; code sleeps fixed min(POLL_SECONDS, HEARTBEAT_SECONDS) at merge_train.py:3591, not computed from due
- `tools/audit/seat/merge_train.py#39a7ad6882` line 9921: says priority or front first; drain_order at merge_train.py:6029-6030 also ranks roster hotfix entries in the first rank; the middle rank is then ordered by blast keys (merge_train.py:6033) before arrival
- `tools/audit/seat/merge_train.py#fbfe230eac` line 10737: says logs at 5 s, then 310 s, 610 s, 910 s; review_settle logs the cumulative counted wait, so the logged values are 5, 315, 615, 915 s (merge_train.py:4783-4799). 310/610/910 hold only as offsets from the first log
- `tools/audit/seat/merge_train.py#0ac10e8828` line 11941: says unsigned/wrong-key/missing-key fail closed; block 11941-11949 covers wrong key (other_key) and missing key (empty-id) only; no unsigned receipt is built anywhere (every mk_rcpt call passes sign_key)
- `tools/audit/seat/merge_train.py#e4cc885c0b` line 12039: says all 6 adversarial fail-closed probes (2a-2e); labels give five groups and 2d (12064-12071) is a ciproxy_lane=False keep-pending null, not a fail-closed probe; no count of six in code
- `tools/audit/seat/merge_train.py#7bf26e4406` line 13286: says ruleset non-strict; arm 1 at merge_train.py:13296 sets no strict and stub default is strict "true" at merge_train.py:12746
- `tools/audit/seat/merge_train.py#3ae5f7f8b0` line 13614: says #5 and #6 refused; check asserts live_rc == [0, 0] and ALREADY rc 0, nothing spooled at merge_train.py:13663-13664
- `tools/audit/seat/merge_train.py#ac49eaee70` line 14475: says every step runs the CLI into train_add; code merge_train.py:14496-14497 drained() runs no CLI, only drain_order(spool_read(...))
- `tools/audit/seat/mutant_router.py#8cfbc7a924` line 69: says every line other than a row is producer prose; code mutant_router.py:184-186 marks unmatched non-prose lines MALFORMED (rc 2)
- `tools/audit/seat/mutant_router.py#01ed52b422` line 113: says mutated is stripped; code keeps the raw group at mutant_router.py:176 and mutant_run.py:790 prints unstripped {new} carrying mutate_line indent
- `tools/audit/seat/open_driver.py#5873345f56` line 2: says live runs are counted from their PIDs alone; code settles a run from its .rc file first (open_driver.py:285) and counts live=len(runs) at :362
- `tools/audit/seat/open_driver_selftest.py#f2b4c1767d` line 111: says driver reads only bare lines; code accepts the -> OWED: flagged form at open_driver.py:97 and selftest asserts it at open_driver_selftest.py:115
- `tools/audit/seat/orchestrator_tick.py#10ddfe961f` line 3024: docstring lists 4 settling events; code also settles on MINT-UNFIRED (line 3050)
- `tools/audit/seat/orchestrator_tick.py#bbd5a9f8f9` line 2010: says state file is the tick's only write; roster_invariants also writes a tempfile at orchestrator_tick.py:2760-2762
- `tools/audit/seat/orchestrator_tick.py#3d9b6e5dcc` line 2341: says matching is record_beat.thread_holds; code uses inline regex here, thread_holds (record_beat.py:130) is not called
- `tools/audit/seat/orchestrator_tick.py#9ea296307b` line 148: says window since the previous sentence end; code cuts at the last '.', ';', ':' or newline (orchestrator_tick.py:2412), and its own comment at 2410-2411 says 'the clause ..., not the sentence'
- `tools/audit/seat/orchestrator_tick.py#2ff2d0f848` line 2406: says code spans are prose; code blanks them before matching at orchestrator_tick.py:2406
- `tools/audit/seat/outside_intake.py#45aed9a297` line 2: says answered = on roster AND OURS ANSWER_MARK; code owed() disposes any answered/refused thread with no roster check at outside_intake.py:247-249
- `tools/audit/seat/owner_only.py#e5ab27aeeb` line 2: docstring step 2 lists the session env keys without LANG; session_env sets LANG at owner_only.py:293. Also says a private key under its home is refused; probe checks only home/.ssh, .zcode, .config/gh (owner_only.py:233-240)
- `tools/audit/seat/owner_only.py#5d8fc4f394` line 669: says its three refusals stand in for the kernel's; code overrides two: _access (owner_only.py:672) and _listdir (676-677)
- `tools/audit/seat/owner_only.py#168e45ca24` line 87: says app_mint.sh, app_comment.sh, app_approve.sh, bus.sh read these; github_known_hosts has no reader in those files (grep), read only by tools/release/stamp.py:232; identity-ciproxy.pem and hpo-runs.* not named by any of them (app_mint.sh reads generic $MINT_ID files, line 37-38)

## Unfinished

- D5.M4: A true row says its code anchor stands in the code; not every sentence of a long unit was executed. A blind second reading of 72 units found 2 false ones the first reading had passed (failure_logs.sh "the one reader", boost_freeze_fold_walk.py), both now rowed false, so a share near 3 % of the true rows may still be wrong.
- D5.M4: 51 units are rowed unverifiable: they rest on history, a past measurement, GitHub behaviour or a universal claim the tree cannot settle. Four of them (mutant_router.py lines 556, 569, 752, 825) turn on mutation_table.candidates output or a CI job id and were not executed.
- D5.M4: C3 (restatement), C4 (history over half) and C5's undefined terms were judged by one helper reading each unit once, with no executed criterion: 309, 20 and 355 units flagged. None is returned as a finding. Issue numbers were not resolved: the seat reads no GitHub.
- D5.M4: The units were first read by helper agents; each contradiction they proposed was judged by this seat against the code, and 66 proposals were turned down as wording or as omissions of detail.

## Leads

- tools/audit/seat/merge_train.py `Train.grade_tree / self.graded`: The grade cache is keyed on (tree, structure), but grade_tree also runs undefined_collisions(commit, base, head), whose answer depends on base and head. Whether a second car with the same merge tree and other sides can be handed a green that collision check would refuse was not measured.
- tools/audit/seat/closeout.py `snapshot`: A failed `git ls-remote --tags`, `worktree list` or `for-each-ref` counts 0, not None; the closeout report then shows a zero for a read that failed.

## Harnesses

- `dev/audit/rounds/round13/D5/s5/claims.py`
- `dev/audit/rounds/round13/D5/s5/claims_table.py`
- `dev/audit/rounds/round13/D5/s5/anchors.py`
- `dev/audit/rounds/round13/D5/s5/anchors.tsv`
- `dev/audit/rounds/round13/D5/s5/sentences.py`
- `dev/audit/rounds/round13/D5/s5/harness_imports.py`
- `dev/audit/rounds/round13/D5/s5/LEDGER.tsv`
- `dev/audit/rounds/round13/D5/s5/C5_BY_FILE.txt`

## Exposure

Comments in the cells cite earlier finding ids, issue numbers and rulings; the dispatch brief listed the known-open D5 findings by id and title. No earlier audit report, no GitHub and no docs/ page was read.
