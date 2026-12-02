CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic R11-CARRY-MERGE-TRAIN, at head 6aee1e5b9277ca4291223fa50a1e3fd9221d8072. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=R11-CARRY-MERGE-TRAIN role=designer dimension=- model=opus seat=designer-R11-CARRY-MERGE-TRAIN
Setup: `git fetch --unshallow --tags origin`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render designer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base is 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (`git fetch origin 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`); name it in the note. Write no production code.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design R11-CARRY-MERGE-TRAIN <design.md>`, which pushes refs/heads/design/R11-CARRY-MERGE-TRAIN; that push is the return signal, and the design/R11-CARRY-MERGE-TRAIN tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row.
Never write to any branch except your return refs. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
The merge-train routing and shadow-benchmark residue of R11-PRE-PARALLEL-PIPELINE (PR #3675): the shadow benchmark of landing chains against the train's merge wait, the recorder of GREEN instants it needs, structure-budget-only batching, draft readiness, one train per repository, refresh of a green gate, the gate-conclusion readers left in tools/audit/seat/merge_train.py and orchestrator_tick.py, and the owed ruling on whether the carry-6 hold reaches workflow re-runs. Null control: the benchmark must show no gain when the train is forced serial. Done when each carry is built with its self-test arm, refused by a recorded ruling, or dismissed with a number. Sources: R11-PRE-PARALLEL-PIPELINE (PR #3675). Every carry below is copied verbatim from its source group; re-measure each carried figure at your own merge base before building, and dismiss with the number any carry that no longer reproduces there. Created by the round-11 carry map (handoff-wip/r11-carry-map, the round-11 carry map).

After: none

Carry 0: Owner ruling C9 (tvofi 2026-11-15, his words: "Keep them locally and benchmark them against the train"): the landing chains (chain_one.sh, chain_one_v2.sh, chain_after_green.sh, the per-PR copy) and land.sh with land_3568.sh stay session-local in $HPO_STATE_DIR/s14/bypass/, neither dropped nor tracked. The benchmark against the train is carried on this group because the batch names it as the owner (entries P789 and P790, both now DEFER under C9; the train's redesign and its handoff-to-merge replay baseline are this group's); it runs during this group's shadow, and its result is triaged at round 11's end. land.sh enters only by its normal-merge path; its ruleset-release arm is not run for the benchmark. The batch's benchmark text, verbatim:

The benchmark, owned by R11-PRE-PARALLEL-PIPELINE (the group that owns the train's redesign
and its replay baseline of handoff-to-merge wall clock):
- measures, per pull request, the merge wait: minutes from the later of (a merge verdict
  posted at, or carried to, the live head) and (`merge_train.py classify` reading GREEN) to the
  committer time of its merge commit on main, with the landing path (chain or train) as the
  factor, plus each path's refusals and wrong merges (a wrong merge must read 0);
- reads main's moves and lead time per size from `python3 tools/audit/merge_throughput.py flow`,
  which publishes those from git alone; that instrument has no per-PR merge-wait column, so the
  benchmark adds it there (or reads it from the design's baseline harness in
  `$HPO_STATE_DIR/s14/seat/pipeline-design/`, which P754 lands on its design ref), never as a
  third parser of the bus;
- null control: the train's own entries in the same window, same classes;
- decision rule, stated now so the benchmark cannot pick it later: if the chains' median merge
  wait is more than 20% below the train's over at least ten pull requests each, with no wrong
  merge, their posting-at-GREEN behaviour becomes a proposal into P750 and P754 at round 11's
  end; otherwise they are retired.

Carry 1: Moved from R11-INTAKE-R10-RESIDUE carry 2 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P754 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

From r10-ci-priority-pause, body item 97b9c91c: Carry 11 (item 6e06de7f), three residuals in the gate-conclusion readers of `merge_train.py` and `orchestrator_tick.py` (a read bypassing `classify`, an empty `Busy` built from made-up runs, refusal only at run time): new code outside this part's brief. Carry: R11-INTAKE-R10-RESIDUE (items 97b9c91c)

Carry 2: Moved from R11-INTAKE-R10-RESIDUE carry 115 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P754 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

From r10-hotfix-sweep-deferral-dispatch, body item 2e903859: Whether `refresh` should re-run a green gate that already covers the newest event (each re-run is a deferral red that only the sweep can clear) is out of this group's scope by the brief. `tools/ci/gate.py` `refresh`, ci.yml's `refresh` job. Carry: R11-INTAKE-R10-RESIDUE (items 2e903859)

Carry 3: Moved from R11-INTAKE-R10-RESIDUE carry 124 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P754 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

Owner-accepted carry (tvofi 2026-11-14, "Yes"), for the train-routing part: let the merge train batch a pull request whose only budget-file change is to the structure budgets with no cap moving up, instead of routing it serial by path. Today tools/audit/merge_fastpath.py file_class returns budget for any budgets JSON whose closure unit is not in its measured set, and the batch routes that serial (one recarry and one full CI pass per entry; on 2026-11-14 two of four serial entries, pull requests 3481 and 3581, were serial for this alone). Precondition to demonstrate per case, not assume: the batch proof runs tests/structure.py on the combined tree, so a lowered cap beside another entry's growth reddens the proof and drops the entry to serial; show that with a planted pair and its null control. Keep serial: any raise (the owner's approval at that head, Train.raise_hold), the machinery budgets (they grade main's merge window, so a combined proof does not represent each merge), the CI-time ratchet budget (priced in runner seconds, noisy), and the policy budgets unless the proof is shown to run the policy linter's budgets arm. One mutant per new arm. Re-measure the share of serial entries that are budget-only at the round-11 merge base before building; build only if it is worth the cost test.

Carry 4: Moved from R11-INTAKE-R10-RESIDUE carry 153 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P754 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

Carry 6 (ii)'s hold at the workflow-side re-runs and dispatches (`tools/ci/gate.py`'s gate-job re-run, `tests.yml`/`merge-main.yml` `gh workflow run ci.yml` after a bot commit). They run in Actions without the roster, so whether carry 6 reaches them needs a ruling before a build. Carry: R11-INTAKE-R10-RESIDUE

Carry 5: Proposals PC-1113-11 and PC-1113-16 and sweep candidates at sweep.md lines 1494, 1560, 1593 and 2213 (TRAIN-ROUTING design input, read by the design reviewer at the delta; prototype $HPO_STATE_DIR/s14/train_guard.sh, then dropped), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P775 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

PC-1113-11 merge_train.py merges fail 8x on a draft PR (GraphQL: still a draft) and skip it; merge_pr.sh has --ready, the train has none (3531, 22:12Z). Local: gh pr ready by the orchestrator after reading verdict + classify. Permanent: the train marks an approved, green, verdicted draft ready before its merge attempt.
## PC-1113-16 a second train starts in the default state dir beside a live one
Observed 2026-11-14T00:57:44Z: with a train live under state-dir r10s6, an automatic add (bus auto-add or the tick sweep) started a second train under ~/.local/state/hpo/merge_train over seven PRs, four without the orchestrator's approval. train.sh's pidfile refuses a second train only per state dir. Proposal: one train per repository (a lock keyed on the repo, not the state dir), and the sweep and bus add read the live train's state dir from one place. Cost of the slip: one stop by hand, no wrong merge.

- 2026-11-13T07:10:36Z #3492 deadlock cause (seat/diag-3492/REPORT.md): ci.yml run 43167378212 stuck with attempt-3 failed gate still counted as latest+required beside attempt 4's green. Deleted that completed run (11-09 ruling: CI cleanup is mine), gate latest 9/9 success, CLEAN, merged directly (deadlock; verdict SAME head, classify GREEN). PROPOSAL CANDIDATE: train/classify should read check-runs filter=latest per suite and name a stuck-attempt gate instead of [BRANCH-POLICY]

- 2026-11-13T10:25:36Z MERGED #3528 3b9749da direct (train SKIP on transient gate red; GREEN/CLEAN/APPROVED, verdict c3fa2b58 CARRY). #3541 merge verdict posted, GREEN -> appr.sh (5889404440) -> merge seat train add. PROPOSAL CANDIDATE: train reads a red gate as final while a second ci.yml run at the head is in flight (two gate runs 09:58/10:06 both success after the skip)

- 2026-11-13T11:43:44Z #3490: code run green 11:37Z, edit run's failed job re-run (queued), classify read GREEN while the re-run gate was still queued and the merge was refused by branch policy (correct). Second waiter merges when all gate check-runs at b7c97340 read success. FINDING: merge_train classify reads GREEN while a re-run gate attempt is queued (the queued attempt replaces the failed one in filter=latest as pending; classify did not count it) -> proposal candidate / check against #3499's barrier

- 2026-11-14T11:35:13Z WORKAROUND armed: s14/train_guard.sh 48358 (session-local, background): SIGSTOPs the train at 'merge attempt 6/8 refused' so a pending head gate cannot skip an entry after 8 x 30 s; I SIGCONT when classify reads GREEN. Permanent fix is a proposal: land() should wait on a pending required context as the head wait does.

Carry 6: The baseline harness ($HPO_STATE_DIR/s14/seat/pipeline-design/), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P754 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

It lands on design/R11-PRE-PARALLEL-PIPELINE before the build, or the cost test has no enumerator (HANDOVER).

Carry 7: From r11-pre-toolchain-pin-p2, body item 0feb43b0: For R11-PRE-PARALLEL-PIPELINE part 2, which edits `REQUIRED` and `event_class` in `tools/ci/gate.py`: `status` computes product as `REQUIRED[cls]` less `MACHINERY_JOBS`, and the self-test row `<class>: every required name reddens exactly one verdict` runs over every key of `REQUIRED`, so a new event class or required name is covered without an edit; a renamed machinery job must be renamed in the tuple, which the row `the machinery tuple names push-required jobs and the one self-tests lane` refuses otherwise. Carry: R11-PRE-PARALLEL-PIPELINE (items 0feb43b0)

Carry 8: From r11-pre-parallel-pipeline, body item 4c94356f: Lands in dev/programme/rosters/wave-r10-groups.json, R11-PRE-PARALLEL-PIPELINE's brief, for the later TRAIN-ROUTING part (part 2 or 3): carry 1's precondition: a serial entry is worth pre-approving only if its head will not move before its merge; under a strict ruleset every serial entry behind a merge recarries, so the pre-approval pays only under `strict_update()` False or a head already containing main. Measured by `P628 (vi)` and `pre_approval_refusal`'s main-inside arm. Carry: R11-PRE-PARALLEL-PIPELINE (items 4c94356f)

Carry 9: From r11-pre-parallel-pipeline, body item c5d7f7ba: Lands in dev/programme/rosters/wave-r10-groups.json, R11-PRE-PARALLEL-PIPELINE's brief, for the SHADOW part: carry 0 needs a recorder of GREEN instants (`{pr: iso}`) during the shadow; this part adds the reader only. Carry: R11-PRE-PARALLEL-PIPELINE (items c5d7f7ba)

Carry 10: Moved from R11-INTAKE-R10-RESIDUE carry 0 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Enabling `priority_cancel` needs the after measure this carry names (carry 27 of the same group, merged here). Text verbatim:

From r10-ci-priority-pause, body item d76fe7a3: Carry 9 (item 7bd3e57f), name the process sending `@tvofi` cancels at live heads, then land P267's bounded pause or refuse at that seat's cancel path: the pause is built here (`ci_pause.py`, Carry 1) but the sender naming and the landing check against R10-TRAIN-MERGE-LOOP-2 were not established in this part; re-home it with the round-11 residue. Carry: R11-INTAKE-R10-RESIDUE (items d76fe7a3)
