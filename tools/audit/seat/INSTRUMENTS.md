# Instruments — the operator's guide to tools/audit/ and tools/audit/seat/

This is a usage guide, not policy: it says what each instrument does, when a
real lane reaches for it, and which refusal saves you. The obligations live in
`CLAUDE.md` and `.claude/rules/`; nothing here adds one. Every `--self-test`
runs offline. Each linked line below indexes one instrument; its text is
`instruments/<name>.md`, beside this file.

The records are not here: round evidence is under `dev/audit/rounds/`,
root-cause analyses under `dev/audit/rca/`, the seat contracts and dimension
briefs under `dev/governance/`, the architecture score under
`tools/audit/archscore/`, and the JSON and schema files the instruments read
(`bugclasses.json`, `scopes.json`, `rotation.json`, `finding.schema.json`)
under `dev/audit/config/`. `dev/audit/harnesses/` holds the
re-runnable measurement harnesses a fixer or judge lands with a PR — 
`dev/audit/README.md` sets the harness contract; anything a later seat must rerun belongs there
(fixer contract step 18), not in a session's scratch.

## tools/audit/

- [`app_approve.sh` (tools/pr/)](instruments/app_approve.sh.md) — approves a pull request as the `hpo-approver` App at one exact head SHA
- [`app_comment.sh` (tools/pr/)](instruments/app_comment.sh.md) — posts one fix-review verdict on a PR as `hpo-approver` and reads the posted comment back byte-identical
- [`app_push.sh` (tools/pr/)](instruments/app_push.sh.md) — pushes a branch and opens or re-bodies its pull request as the `hpo-author` App
- [`depgraph.py` (tools/pr/)](instruments/depgraph.py.md) — compares GitHub's dependency graph with the tree's pins
- [`figure_block.py` (tools/pr/)](instruments/figure_block.py.md) — renders the registered figures and refuses a PR body that stores a figure block
- [`head_note.py` (tools/pr/)](instruments/head_note.py.md) — prefixes a note under a body's `## Head` heading, found as `checkPrBody`'s `sections()` reads it (outside a fence, `##`, whitespace, `Head`)
- [`outside.py` (tools/pr/)](instruments/outside.py.md) — the outside-contributor contract (decision 0017): admission, the three path classes, the class-O check and its one mandated approval writer
- [`role_pack.py` (tools/policy/)](instruments/role_pack.py.md) — renders one seat's policy pack: its role contract, the rules its reads load and the INSTRUMENTS.md entries it names, verbatim, in one file
- [`approve_held_runs.sh` (tools/pr/)](instruments/approve_held_runs.sh.md) — approves the workflow runs GitHub holds `action_required` on a branch
- [`check_scopes.py`](instruments/check_scopes.py.md) — proves the finder scopes are disjoint and complete within each dimension
- [`enumerate.py`](instruments/enumerate.py.md) — prints one audit universe, one item per line, so a finder reports examined over a command's output
- [`product_reads.py`](instruments/product_reads.py.md) — reads `operation` and `generality` off a cell ledger, counting a row only on the read's own witness
- [`operation_runner.py`](instruments/operation_runner.py.md) — symbol-keyed `(module, qualname, state)` operation ledger schema, hold/release runner, and legacy `operation.tsv` migration shim
- [`regret_oracle.py`](instruments/regret_oracle.py.md) — reads `regret` per grid cell against the same-information oracle, and the cost record per install-day from a bundle
- [`text_ledger.py`](instruments/text_ledger.py.md) — enumerates every unit a D5 or D6 seat judges and refuses a ledger that skips one
- [`fold_ledger.py`](instruments/fold_ledger.py.md) — folds a round's JUDGE.json and sweeps into `bugclasses.json`
- [`judge_batch.py`](instruments/judge_batch.py.md) — re-runs every finding's harness, perturbation and null control serially under the gate lease
- [`machinery_ratchet.py`](instruments/machinery_ratchet.py.md) — caps the nonproduction merges and the nonproduct churn per product line in main's newest merge window, graded in `governance.yml`'s `policy-docs`
- [`merge_fastpath.py`](instruments/merge_fastpath.py.md) — classifies a changed file as workflow, claim, grader or budget for `merge_train.py`'s batch routing
- [`merge_throughput.py`](instruments/merge_throughput.py.md) — measures whether merges land inside the previous merge's gate window often enough to justify a merge queue
- [`preflight.sh` (tools/pr/)](instruments/preflight.sh.md) — mechanical checks on anything the orchestrator publishes (merge body, issue body, comment, brief)
- [`prepare_baseline.sh`](instruments/prepare_baseline.sh.md) — builds a round's audit baseline
- [`prepr.sh` (tools/pr/)](instruments/prepr.sh.md) — the pre-PR self-check on your own branch and body
- [`push.sh` (tools/pr/)](instruments/push.sh.md) — pushes a branch and attaches a body that has already passed the contract check, in that order (#678)
- [`worktree_gc.sh`](instruments/worktree_gc.sh.md) — collects a merged PR's worktree, branch and seat scratch

## tools/audit/seat/

The two standing seats that drive these instruments for the orchestrator each
have a contract under `dev/governance/roles/standing.md`:
`standing-merge.md` (the train) and `standing-dispatch.md`
(dispatch, relay, verdicts). The tick board and roster ops are the beat rows
`tick-digest`, `owed-check` and `roster-drain`. `pulse.py` and the sweep's
standing-seat liveness step keep the seats alive.

- [`features_block.py`](instruments/features_block.py.md) — runs one block of `tests/features.py`, or the script through a marker
- [`mutant_run.py`](instruments/mutant_run.py.md) — applies spec mutants or the diff's added lines one at a time to a git-archive copy and prints KILLED or SURVIVED
- [`body_push.sh`](instruments/body_push.sh.md) — publishes a handoff's BODY.md on the orphan ref `handoff-body/<topic>` (plus RESUME.md), parentless first commit, fast-forwards after
- [`body_patch.sh`](instruments/body_patch.sh.md) — repairs an open pull request's BODY, or any pull request's TITLE (`--title`), without moving its head
- [`autofix_statuses.sh`](instruments/autofix_statuses.sh.md) — re-derives what `mutation-autofix` and `closures-autofix` answered on recent pull-request runs
- [`bus.sh`](instruments/bus.sh.md) — git refs as the programme's message bus
- [`review_packet.py`](instruments/review_packet.py.md) — the fix reviewer's packet at the frozen head
- [`head_ready.py`](instruments/head_ready.py.md) — the one answer to whether a pull request's head is ready for review, a verdict, the train or a merge: ready, pending on named contexts, or not ready with one cause, each red classed introduced, inherited or unread (`--self-test`; asked through `merge_train.py classify --pr N --stage`)
- [`ci-watch.sh`](instruments/ci-watch.sh.md) — watches open PRs' check states and alerts only on NEW states (per-PR signature file)
- [`ci_critpath.py`](instruments/ci_critpath.py.md) — one workflow run's critical path from its job and step timestamps (each job's queue, duration and longest step), its `needs:` read from the run's own head
- [`probe_bridge.py`](instruments/probe_bridge.py.md) — re-derives the host probe's reference seconds from probed push runs on the hosted fleet itself
- [`cloud-setup.sh`](instruments/cloud-setup.sh.md) — the cloud seat environment's setup script (interpreter, CI-run pinning)
- [`cloud_dispatch.py`](instruments/cloud_dispatch.py.md) — renders the whole cloud-runner trigger payload (reviewer, fixer, probe, designer, design-reviewer)
- [`cloud_relay.sh`](instruments/cloud_relay.sh.md) — the orchestrator's half of a cloud reviewer's return
- [`daemonize.py`](instruments/daemonize.py.md) — detaches one long-running instrument from the session that started it
- [`delivery_row.sh`](instruments/delivery_row.sh.md) — the one seat-script writer of a PR's own `**open**` row on its branch, sourced by `open_pr.sh` and `update_pr.sh`
- [`failure_logs.sh`](instruments/failure_logs.sh.md) — answers why a PR's newest red at its live head is red
- [`flow_metrics.py`](instruments/flow_metrics.py.md) — a round's flow over one window
- [`gantt_drift.py`](instruments/gantt_drift.py.md) — compares the replanned gantt with the real state and prints one `GANTT-SLIP` line per unacknowledged IDLE, LATE or CLOSURE slip
- [`gh_read.py`](instruments/gh_read.py.md) — the retry/backoff wrapper most seat GitHub reads import (some scripts call `gh` directly)
- [`gh_read_run.py`](instruments/gh_read_run.py.md) — runs one `gh` read under `gh_read.py`'s rule, for a workflow step
- [`handoff_push.sh`](instruments/handoff_push.sh.md) — the legacy one-shot
- [`handover_prompt.py`](instruments/handover_prompt.py.md) — generates the next-session prompt from the roster (and optionally a resume doc)
- [`merge_pr.sh`](instruments/merge_pr.sh.md) — merges one PR after its evidence checks
- [`merge_train.py`](instruments/merge_train.py.md) — lands a queue of verdicted PRs one at a time
- [`ledger.py`](instruments/ledger.py.md) — the obligations ledger
- [`moved_paths.py`](instruments/moved_paths.py.md) — lists every line in the given files that names a path `tests/layout.json` marks moved
- [`offline_spy.py`](instruments/offline_spy.py.md) — runs a seat instrument's `--self-test` under a throwaway HOME and counts what it reaches outside
- [`open_driver.py`](instruments/open_driver.py.md) — the open arm: one pass opens the pull requests the tick board owes (topic→group incl. `-p<N>`/`-<N>` parts, priority, cap, STARVED, retry)
- [`seat_gen.py`](instruments/seat_gen.py.md) — the generation token a superseded seat's writers check before writing, and the session lock keyed on the session binary's pid
- [`open_pr.sh`](instruments/open_pr.sh.md) — opens a draft PR from `handoff/<topic>` as `hpo-author`, adds its own delivery row, re-pushes, prints N and the head
- [`orchestrator_tick.py`](instruments/orchestrator_tick.py.md) — the heartbeat's dispatch list
- [`owed_unactioned.py`](instruments/owed_unactioned.py.md) — says which tick owed lines have outlived a sweep with no live acknowledgement
- [`p3/make_packs.py`](instruments/p3_make_packs.py.md) — splits a round's judged register into seam packs and looks up records by id (`find`)
- [`p3/merged_bodies.py`](instruments/p3_merged_bodies.py.md) — writes stand-in body files for last round's merged groups (`settle --bodies`)
- [`p3/plan_check.py`](instruments/p3_plan_check.py.md) — refuses a P3 plan that drops, doubles, or misstates findings, cards, items, targets, spread, or privacy
- [`plan_audit.py`](instruments/plan_audit.py.md) — P3's measuring half (R10-FLOW-AUDIT-PLAN, R11-ARCH-OBJECTIVE), beside the `audit-plan` workflow
- [`plan_page.py`](instruments/plan_page.py.md) — renders the round's plan page (HTML) from `tools/plan/replan.py`'s plan.json, the roster through `roster_lib`
- [`plan_table.py`](instruments/plan_table.py.md) — renders the plan artifact from a wave-groups roster
- [`policy_reread_check.py`](instruments/policy_reread_check.py.md) — says whether a session owes a policy re-read
- [`pr_args.sh`](instruments/pr_args.sh.md) — sourced by `open_pr.sh` and `update_pr.sh`
- [`pr_cap.py`](instruments/pr_cap.py.md) — the soft cap, on dispatch since 2026-10-20
- [`proof_watch.py`](instruments/proof_watch.py.md) — watches one named check-run at one pinned head of one pull request and, once it completes `success` beside green required contexts and a valid merge verdict at that exact head, merges through `merge_pr.sh`
- [`ci_probe.py`](instruments/ci_probe.py.md) — the writes a CI-layout probe needs
- [`ci_priority.py`](instruments/ci_priority.py.md) — the one CI-priority tier and rank rule over the roster's mapping
- [`ci_pause.py`](instruments/ci_pause.py.md) — the merge train's pause and resume of the worst-ranked PR's CI while the head's job queues
- [`ci_rerun.py`](instruments/ci_rerun.py.md) — reruns only the failed required jobs of a PR head's newest runs, capped at attempt 6
- [`ci_supersede.sh`](instruments/ci_supersede.sh.md) — the cancel-sweep of superseded PR runs, once or on a loop with a STOP file
- [`closeout.py`](instruments/closeout.py.md) — the round's final act: archive, prune and clean up, a dry plan by default and refused while any other group is open
- [`prune_refs.py`](instruments/prune_refs.py.md) — reconciles the remote branch refs down to main plus a few development branches at programme closure, archive-as-tags first; `--lossless --dry-run` is the round-closeout check that deletes only a ref proved merged
- [`pulse.py`](instruments/pulse.py.md) — says whether the programme is still being driven
- [`queue_pre_flight.py`](instruments/queue_pre_flight.py.md) — runs a merge queue's admission reads offline, before the train launches
- [`record_row.py`](instruments/record_row.py.md) — the record-autofix generator
- [`ref_privacy.py`](instruments/ref_privacy.py.md) — the one owner of what a push may say about the host (#2310)
- [`content_guard.py`](instruments/content_guard.py.md) — reads the content a push publishes, in our push scripts, CI and git's own pre-push hook
- [`origin_scan.py`](instruments/origin_scan.py.md) — reads each ref that arrived on origin and names the ones that publish a host or a credential
- [`remerge_main.sh`](instruments/remerge_main.sh.md) — merges origin/main into an open PR (claimnotes merge driver), drops inherited claims, pushes as the App with `app_push.sh --recarry`
- [`cancel_superseded.py sweep`](instruments/cancel_superseded.py.md) — cancels each open PR branch's active runs at a superseded head (`tools/pr/cancel_superseded.py`, one predicate), never a live-head, main, non-PR-event or bot-head run; ghosts reported; the sweep's step 4e
- [`run_twins.py`](instruments/run_twins.py.md) — counts a workflow's cancelled `pull_request` runs that sat beside a same-SHA sibling (two events at one head, not a supersession)
- [`resume_doc.py`](instruments/resume_doc.py.md) — generates the resume markdown from the roster plus live PR state, under a byte budget
- [`review_carry.py`](instruments/review_carry.py.md) — answers, from two shas and their commit range, whether a moved head still needs its own review
- [`review_strength.py`](instruments/review_strength.py.md) — real-catch blocks per reviewed PR, incidence and first-pass share from the `review/*` bus and its `archive/review/*` tags, over git only (no REST), per window and per stratum
- [`roster_edit.py`](instruments/roster_edit.py.md) — the safe roster edit
- [`roster_lib.py`](instruments/roster_lib.py.md) — shared roster parsing and wave logic (depth, critical path, open groups, the branch-to-group lookup)
- [`carry_fold.py`](instruments/carry_fold.py.md) — the orchestrator's pre-merge writer for a body's `Carry: <GROUP>` items, asserting each id landed after the fold
- [`roster_sync.py`](instruments/roster_sync.py.md) — derives the factual half of a roster group's `resume` from pull-request state
- [`roster_queue.py`](instruments/roster_queue.py.md) — the `roster-drain` beat row's queue runner
- [`seat_name.sh`](instruments/seat_name.sh.md) — the git name a tool or the hook commits under, with the plain base and one stderr line when `seats.py` gives none; never a stop
- [`seat_venv.sh`](instruments/seat_venv.sh.md) — builds the seat interpreter venvs reproducibly and installs the `shims/`
- [`selftest_wiring.py`](instruments/selftest_wiring.py.md) — refuses a self-testing file under `tools/` (widened from `tools/audit/seat/` by #2444's forward-carry) that no workflow `run:` line, comments removed, invokes with its self-test (`--check`, `--self-test`)
- [`tick_loop.sh`](instruments/tick_loop.sh.md) — the tick's driver loop (tvofi approved, 2026-10-18)
- [`heartbeat.sh`](instruments/heartbeat.sh.md) — the andon
- [`beatd.py`](instruments/beatd.py.md) — the one supervised beat (R10-ORCH-BEATD arm (a))
- [`beat_jobs.py`](instruments/beat_jobs.py.md) — the rows of `beatd.jobs.json`: each beat job's predicate, writing only actionable lines to one digest the orchestrator's one wake reads; its `darwin-selftest` row is the macOS self-test leg
- [`beatd_shims/git`](instruments/beatd_shims_git.md) — the beat jobs' `git`, reached only through the `PATH` `beatd.py` builds
- [`batch_build.py`](instruments/batch_build.py.md) — plans, builds and checks a batch of reviewed heads: the largest set that joins without a conflict, one merge per member, and what in the joined head still needs a review (`--self-test`)
- [`train.sh`](instruments/train.sh.md) — one invocation shape for `merge_train.py batch`
- [`state_docs.py`](instruments/state_docs.py.md) — one call regenerates the four state docs (`plan_table.py`, `merge_throughput.py flow`, `resume_doc.py`, `handover_prompt.py`), commits exactly their outputs to the orphan ref `handoff/audit-r<N>-plan` at `handoff/round<N>/state/`, N the roster's round
- [`plan_public.py`](instruments/plan_public.py.md) — stages the ongoing round's plan page from the newest state ref for the public site, refusing a page that would publish a host path or a tool's attribution
- [`churn_guard.py`](instruments/churn_guard.py.md) — the loop detector over every open pull request: blocked verdicts, pushes, remerge-reds and stale merge verdicts counted against calibrated thresholds, ranked by downstream impact, owed on the board through the beat `churn` row, and the critical path's merge verdict fronted in the live train
- [`bottleneck_check.py`](instruments/bottleneck_check.py.md) — prints one `BOTTLENECK:` line per flow metric past the owner's threshold, with a suggested action the orchestrator decides on, and nothing when none is
- [`selftest_absorb.py`](instruments/selftest_absorb.py.md) — the actor half of main's self-test table repair: absorbs the `selftest-closures` artifacts of main's red or owed push runs at main's tip and force-pushes the one standing ref `handoff/selftest-absorb`; `land` (`.github/workflows/selftest-absorb.yml`) opens and merges that table-only pull request behind its guard and `verify`, its mechanical review; the beatd row `selftest-absorb` monitors without pushing
- [`scorecard.py`](instruments/scorecard.py.md) — report-only convergence lines (gate and run health, first-verdict yield, machinery blocks, train skips, hotfix share, size, escapes, detection delay, seat cost, and round_metrics.py's reads over the open round), each but the hotfix naming measure held to a null control, written daily to `S/beatd/scorecard.txt`
- [`round_metrics.py`](instruments/round_metrics.py.md) — decision 0018's flow reads per round and per week (merges by class, lead_time from the roster-entry commit per class, product_green with the gate's check count, restore, runner seconds and tokens per merge), unread on no input, and the producer of the scorecard's inputs
- [`token_ledger.py`](instruments/token_ledger.py.md) — decision 0018's token ledger: usage per seat from Claude and Antigravity transcripts, every field apart, keyed by the seat key each dispatch writes, into the `tokens.tsv` round_metrics.py reads; `publish-cloud` publishes each cloud seat's validated usage rows and count-only yield JSON to `refs/heads/cloud-telemetry` for `collect --cloud-repo`
- [`session_yield.py`](instruments/session_yield.py.md) — decision 0018 section 3's session reads: loads per rule, instrument refusals by exit status with their outcome, a run line per Workflow call
- [`toolchain.py`](instruments/toolchain.py.md) — the stable tools ref `toolchain/stable`: `behind` counts what the ref holds over a checkout on the seat paths, `promote` moves it along main to the newest commit whose push run reads MACHINERY green, and prints `PROMOTE-HELD` when the newest three past it do not
- [`plant_recall.py`](instruments/plant_recall.py.md) — plants a held-out seat's objective bugs into the baseline export before the finders, refusing an unsound plant list, and counts recall after the judge (found / planted, whole, per space and per kind), unread on no input
- [`finder_overlap.py`](instruments/finder_overlap.py.md) — seats independent twin finders on product-dimension `scopes.json` areas (single or `--all`; `D5/D6/D11/D13` single unless asked; never `owner_only`), joins reports for the judge, estimates per-area/dimension overlap + unseen bugs, and reads `tokens.tsv` seat/token deltas (`unread` on missing finder ledger)
- [`owner_only.py`](instruments/owner_only.py.md) — launches a session of an owner-only audit dimension under a seat account and an allow-listed environment, and probes that the account can publish nothing
- [`corpus_mirror.py`](instruments/corpus_mirror.py.md) — reads every published source once into the private root for an owner-only dimension, one serial stream under `gh_read.py`'s budget floor, pausing at its cursor
- [`leak_detectors.py` (tools/audit/)](instruments/leak_detectors.py.md) — candidate spans of already-published data by class, written only under the private root, and the location harness a finding cites
- [`loop_ledger.py`](instruments/loop_ledger.py.md) — the convergence record per round and week: escapes by found_by and owning dimension, injected, refix and card L1's countermeasure loop, read from the roster fields `roster_edit.py set-field` validates; unread on a partial ledger
- [`outside_intake.py`](instruments/outside_intake.py.md) — lists submissions by outside users since a cursor with what each is owed (triage, answer, reply), and answers or refuses one, marked so none is answered twice
- [`postmerge.py`](instruments/postmerge.py.md) — after a merge: the record-issue line, the roster stage and main's suite state (the state docs are the plan-beat's); a failed step is printed OWED and opens the ledger's `postmerge-owed`
- [`record_beat.py`](instruments/record_beat.py.md) — one merged pull request's record-issue line from a fixed template, the full merge sha, read back byte-identical
- [`sweep_driver.py`](instruments/sweep_driver.py.md) — the probe PR's sweep, where `workflow_run` never fires (`gate-sweep.yml` runs only from the default branch)
- [`sweep_render.py`](instruments/sweep_render.py.md) — renders the orchestrator sweep from `sweep_template.md` and a session's JSON overlay (stdout or `--out`)
- [`sweep_template.md`](instruments/sweep_template.md.md) — the orchestrator's recurring sweep, steps in order
- [`sweep_gantt.py`](instruments/sweep_gantt.py.md) — compares the live state to the plan's Gantt and prints each unacknowledged `GANTT-SLIP`
- [`verdict_audit.py`](instruments/verdict_audit.py.md) — maps every open PR to its latest verdict and holder; prints `UNHELD` lines
- [`survivor_list.py`](instruments/survivor_list.py.md) — refuses a `mutation-vacuous` verdict that omits a survivor its evidence's driver output reports; `bus.sh push-verdict` runs it
- [`mutant_router.py`](instruments/mutant_router.py.md) — routes `survivors.txt` and `mutation_table.py` survivor outputs into deduped, risk-ranked top-5 per-module fixer briefs (`--changed-files`, `--format md|json`, `--self-test`)
- [`bare_array.py`](instruments/bare_array.py.md) — refuses three macOS bash 3.2 failures in tracked `tools/**/*.sh`: a bare `"${name[@]}"` (empty under a caller's `set -u`), a `case` pattern lacking its `(` in `$( )`, and a non-neutral here-document inside `$( )` (`--check`, `--self-test`)
- [`shell_hazard.py`](instruments/shell_hazard.py.md) — refuses `wc`, `sed -i`, planted-`HOME` and early-exit-pipe hazards in `tools/**/*.sh` (`--check [--all]`, `--self-test`)
- [`nightly_ha_local.sh`](instruments/nightly_ha_local.sh.md) — runs `tests/nightly_ha.py` at a named Home Assistant version with no Docker daemon: a `docker run` shim over a mount namespace and a venv
- [`tmp_paths.py`](instruments/tmp_paths.py.md) — refuses a tracked script, workflow or decision record that depends on a temp or machine path (`--check`, `--self-test`)
- [`update_pr.sh`](instruments/update_pr.sh.md) — brings an open PR branch to its head + a code SHA (merge) + origin/main (merged when `DIRTY` or `merge-tree` conflicts), adds the PR's own delivery row when the head lacks it (`delivery_row.sh`), prefixes ## Head with what happened, pushes as `hpo-author`
- [`wt_sync.sh`](instruments/wt_sync.sh.md) — snapshots every worktree whose state is not already on origin (unpushed commits, uncommitted or untracked files) to `origin/wip-sync/<slug>`
- [`shims/seat-python`, `shims/seat-python3`](instruments/shims_seat-python.md) — the seat interpreter
- [`shims/seat-gh`](instruments/shims_seat-gh.md) — the seat's `gh`: one log line per call (caller, subcommand, api path, no values), then the real gh
- [`gh_calls.py`](instruments/gh_calls.py.md) — reads that log: `--top` ranks callers and endpoints, `--coverage` names the processes whose PATH misses the shim
- [`hooks_setup.py`](instruments/hooks_setup.py.md) — reports and installs the user-level hooks (liveness, seat interpreter, git identity) and reports the project-level checkout guard, from `tools/audit/seat/hooks/`
- [`agy_cloud_dispatch.py`](instruments/agy_cloud_dispatch.py.md) — Antigravity cloud seat dispatcher via `ConversationService` and `dispatch/agy-cloud-queue` git-ref bus (delegating queue pushes through `cloud_dispatch.publish_tree_updates`)
- [`agy_cloud_health.py`](instruments/agy_cloud_health.py.md) — read-only Cloud dispatcher heartbeat and queue health evaluator over `dispatch/agy-cloud-queue` (`--dir`, `--expected`, `--strict`, `--self-test`)
- [`agy_dispatch_brief.py`](instruments/agy_dispatch_brief.py.md) — verifies cited `PROMPT.md` commit SHAs before firing `fires-pending` payloads (`--mode inspect|subagent|trigger`, `--self-test`)
- [`agy_sync_from_claude.py`](instruments/agy_sync_from_claude.py.md) — syncs master `CLAUDE.md`, `steward/SKILL.md`, `orchestrator.md`, and `dev/governance/rules/*.md` into an Antigravity plugin root under 24 KB (`--sync|--if-changed|--check|--self-test`)
- [`agy_capacity_sample.py`](instruments/agy_capacity_sample.py.md) — samples Antigravity (`Account C`) weekly token usage from transcript `PLANNER_RESPONSE` logs into `usage-samples.jsonl` (`--self-test`)
- [`agy_board.sh`](instruments/agy_board.sh.md) — read-only Antigravity orchestrator snapshot (sync check, standing daemons, disk headroom, undisposed lines, resume summary, cloud health; `--self-test`)
- [`agy_wake.sh`](instruments/agy_wake.sh.md) — Antigravity reactive wake runner cycling `$HPO_STATE_DIR/s9/wake.sh` cleanly for turn wakeups (`--self-test`)
- [`agy_compact_done.sh`](instruments/agy_compact_done.sh.md) — Antigravity-isolated post-compact proof verifier (corpus sha12, daemons, relay freshness, sync, overlays; `--self-test`)
- [`hpo_exec.sh`](instruments/hpo_exec.sh.md) — Antigravity seat-environment bash wrapper pinning `PYTHON`, seat `PATH`, and `tvofi` noreply git identity (`--env-only`, `--self-test`)
