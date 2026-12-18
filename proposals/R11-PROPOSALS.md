# Round-11 instrument proposals (local prototype now, permanent fix triaged at round end)

Shape (tvofi 2026-11-13, restated 2026-11-15): "this repos shape is fix locally first, file a proposal that will be triaged for permanent implementation at round end".

## P-R11-01 Openers run prepr scoped
- Owner: "THE OPENER ALSO RUNS SCOPED. this is important" (2026-11-15).
- Defect: open_pr.sh passes only PREPR_SKIP_CLOSURES=1; with no full-prepr receipt (a fixer that ran scoped, as fixer.md step 5 now asks) the opener runs prepr's whole code-step set, about 1 h per opening at load 100-150.
- Local prototype (applied 2026-11-15T19:24Z): beat opener row env_pass += PREPR_SKIP_CODE; beatd/launch.json env PREPR_SKIP_CODE=1; beatd restarted.
- Permanent fix proposed: open_pr.sh (and update_pr.sh on a code move) default to PREPR_SKIP_CODE, an explicit opt-in for a full run, self-test arm + null + mutant. A tracked fixer was mistakenly dispatched and disabled before it ran (trig_01MKMVXXdytFDtF4oBnPTbFn).

## P-R11-02 ci_predict: a replay timeout is not a predicted red
- Defect: tools/pr/ci_predict.py replay_step maps TimeoutExpired (fixed 180 s) to rc 124, read as a predicted red; refused #3598's update and owner-criteria p1's opener on 2026-11-15 at load 100-150.
- In flight as PR #3624 (R11-HOTFIX-CI-PREDICT-TIMEOUT); tvofi 2026-11-15: "Let it merge" (exception to the shape). Closed as a proposal once #3624 merges.

## P-R11-03 bus.sh confirm judges the carried live head
- Defect: a merge verdict carried to a head that adds only the delivery row cannot be posted when the verdict's own head concluded red (card C8), and merge_train refuses an unposted verdict: #3618 deadlocked 2026-11-15, merged by hand.
- Proposed: confirm judges the PR's live head when review_carry answers CARRY from the verdict head.

## P-R11-04 Opener needs no full prepr when the fixer ran scoped
- Same root as P-R11-01: body_push records no receipt for a scoped run, so the opener re-ran prepr in full (rulings-file, 2026-11-15). Folded into P-R11-01.

## P-R11-05 Train admits a record PR on a plain add
- Defect: train.sh add (no --stamp) started a train over #3608 (a record PR) twice on 2026-11-15; records wait for the stamp (G4).
- Local prototype: queue files built by hand without #3608.

## P-R11-06 cloud_relay dispose cannot clear carry-fold lines
- Defect: carry-fold levels name handoff-wip refs; `cloud_relay.sh dispose` refuses any ref outside probe/, handoff/, handoff-body/, review/, so resolved lines stand forever and hide new ones.
- Local workaround: read past them.

## P-R11-07 Slips the board does not raise (two found by hand 2026-11-15)
- A fixer's BLOCKED.md on handoff-wip (R11-PRE-NEW-DIMENSIONS, 17:31Z, unanswered 2h15m) appears only as a carry-fold line that reads like the CARRY-LANDED case.
  Correction (20:10Z): the tick does print `OWED blocked-stop <topic> <sha> Question: ...` for these; the orchestrator's session-local wake filter (r11/wake_filtered_r11.sh) listed `carry-fold`, `UNACTIONED` and most owed families as noise, so neither line reached the orchestrator. The filter is rewritten to drop only no-obligation lines and to re-wake an undisposed line every 30 min. The first half of this proposal reduces to: make `blocked-stop` the line, not the carry-fold one.
- A design tip pushed after a `revise` verdict (product reads, standing scripts, toolchain pin, 17:33Z) raised no DESIGN-REVIEW OWED line; no reviewer for 2h15m.
- Proposed: the tick prints `BLOCKED-QUESTION <topic> <age>` for any handoff-wip tip carrying BLOCKED.md newer than the topic's dispatch, and `DESIGN-REVIEW OWED <group>` when design/<g>'s tip is newer than design-verdict/<g>'s, each keyed for owed_unactioned.
- Local workaround: the orchestrator scans handoff-wip BLOCKED.md and design-vs-verdict tips every sweep (added to my sweep by hand).

## P-R11-08 Stale board lines have no disposition path for every kind (2026-11-15, tvofi: every line disposed when acted on)
- `cloud_relay.sh dispose` refuses `handoff-wip/` refs although `ledger.py`'s ARMS accept them (blocked-stop), and the carry-fold arm rewrites its level from the live refs without reading dispositions; a resolved BLOCKED.md is cleared only by deleting the ref (done here: archive tag first, then a leased delete).
- `push-stuck` lines stand on dead PIDs until the next relay pass, and a relay pass held 40 min by one update_pr's prepr self-test freezes every level line meanwhile.
- The relay's update_pr runs prepr without PREPR_SKIP_CODE (tick_loop's env), so the opener-scoped ruling does not reach relay updates.
- Proposed: dispose accepts handoff-wip/ and the fold arm honours it; the stuck arm drops a lock whose run and holder PIDs are both dead; the relay's update inherits the scoped prepr env.
- Applied locally 2026-11-15 as commit 0e292ce3 in the tick loop checkout; a restart onto origin/main drops it. Also found: the carry-fold arm uses GNU `date -d` (Darwin self-test FAIL).

## P-R11-09 cloud_dispatch: more than five carries per fixer when they are small or mechanical (tvofi 2026-11-15)
- Ruling: "The dispatch tool should accept more than 5 carries if they are small and/or mechanical." Same direction as the 11-13 ruling that light text carries may exceed five, which proposal PC-1113-08 carries; triage both together.
- Today `part_line` refuses any fixer dispatch over `PART_CARRIES` (5) pending carries and forces serial parts (R11-PRE-STANDING-SCRIPTS: 18 carries, 4 serial parts).
- Local fix (live 2026-11-15): `r11/dispatch/light-carries.patch`, applied by `pub-group.sh` after each tools refresh. With `HPO_DISPATCH_LIGHT_CARRIES="<reason>"` set, an unsplit fixer dispatch over five renders one seat with a brief line naming the reason and telling the seat to stop and report a carry that is neither small nor mechanical. Unset, behaviour is unchanged; `--part` is unaffected.
- Proposed permanent shape: a per-carry weight in the roster (for example `kind: text|mechanical|code`) read by `pending_carries`, so the cap counts weighted carries rather than a free-text flag; fixer.md's "at most five findings" amended to match; a self-test arm for the light path and its null control.

## P-R11-10 Local overlay fixes survive a loop restoring to main (tvofi 2026-11-15)
- Why it matters: it is the mechanism behind the repository's canonical shape for instrument fixes mid-round, fix locally and file a proposal for round-end triage (orchestrator.md section 5; tvofi 2026-11-13 freeze ruling). Without it a local fix lives only until the next restore to main, so the shape silently degrades into no fix at all.
- Today: tick_loop.sh restarts onto origin/main, and pub-group.sh refreshes its checkout to origin/main, silently dropping local instrument fixes made under the freeze.
- Local mechanism: r11/overlays/registry.tsv (one row per local fix: checkout, path, base copy, patched copy, marker) and overlay_check.sh, run first in every wake pass. It re-applies a lost fix atomically when main left the file unchanged, and otherwise prints OVERLAY-REBASE-OWED until rebased.
- Proposed permanent shape: a tracked overlay registry the beat reads (one beatd row), so the loops themselves re-apply after a restart, with a self-test of both arms.

## P-R11-11 Local runs match CI: env bash shebangs, GNU userland on the host (tvofi 2026-11-15)
- 56 tracked .sh files hard-code `#!/bin/bash`, which is bash 3.2 on macOS even when the login shell is a modern bash; 32 already use `#!/usr/bin/env bash`. This is the root of the Darwin-only self-test class (R10-PREPR-DARWIN-SELFTEST-LANE, bare_array.py).
- GNU-only calls run on the host: `date -d` (tools/audit/seat/cloud_relay.sh carry-fold arm: its Darwin self-test FAIL; one harness), GNU `sed -i` (tools/audit/seat/pr_args.sh and four round scripts).
- Proposed: every tracked shebang becomes `#!/usr/bin/env bash`, with a lint refusing `#!/bin/bash`; the host runs its daemons with GNU coreutils and sed first on PATH (local setup, documented in the seat setup); or the scripts use portable forms. The owner switched the login shell to Homebrew bash 5.3 on 2026-11-15.

## P-R11-12 cloud_dispatch --group --part: a `fix/` resume branch yields a slash topic (2026-11-15)
- Found dispatching part 1 of R11-PRE-ROUND-METRICS (9 carries): `--part 1` refused "a published seat needs a topic". `_topic_of` strips only `handoff/`, so the group's `resume.branch` `fix/r11-pre-round-metrics` became the topic `fix/r11-pre-round-metrics`, which `dispatch_ref`'s topic pattern refuses; the message names neither the group nor the branch. `--topic` is refused with `--group` by design, so there was no way round it.
- Not defects: `--part` is 1-based, so `--part 0` means no part and prints the split (the refusal text "0-4, 5-8" lists parts 1 and 2). Part 1 keeps the plain topic; part k>1 gets `-p<k>`.
- Local fix (live 2026-11-15): `r11/dispatch/part-dispatch.patch`, applied by `pub-group.sh` after light-carries.patch: `_topic_of` takes the last path segment of a non-`handoff/` branch.
- Proposed permanent shape: validate the roster's `resume.branch` namespace at `set-resume` (or make `_topic_of` total over any branch); the refusal names the group and topic; the self-test gets a `fix/` branch group and a `handoff/` null control; the `--part` help states "1-based".

## P-R11-13 Outside-contributor friction notes from #3420 (filed 2026-11-15T22:05:21Z)
Source: the contributor on #3420 reported three frictions: designer.md contradicts itself on what a design note may contain; classifying a new module (closure or INERT) costs an outsider disproportionately; the entities self-closure rule is not discoverable. Proposal: one contributor-cycle pass that resolves the designer.md contradiction and documents classification in CONTRIBUTING with a worked example. Weigh at round-end triage.

## P-R11-14 Case-colliding archive tags break tag fetches on macOS (filed 2026-11-15T22:20:44Z)
origin holds archive tags differing only by case (archive/design/R10-CLONE-2238 vs r10-clone-2238, R10-WHY-NOW-WIDGET vs r10-why-now-widget); on a case-insensitive disk `git fetch --tags` fails, which stops stamp.py. Local overlay: r11/overlays/gitshim/git adds --force to tag fetches. Proposal: lowercase every archive tag name in the archiving instruments and fold the existing pairs once.

## P-R11-15 A roster gate field (filed 2026-11-15T22:56:03Z)
The roster has no field for which phase a group gates (finder-critical lives in free-text notes and the evaluation cards); set-field allows only source, hotfix, hotfix_by, savings, savings_source, class. Proposal: a gates field (start-record|finders|verify|plan|fix|close) set by roster_edit, read by the plan page and round-check gate.

## P-R11-16 A board line for an unconsumed design verdict (filed 2026-11-15T23:13:25Z)
Four design-review revise verdicts (21:53-21:56Z 11-15) sat 80 min with no line on the board; verdict pulses cover only fix verdicts. Local: r11/slip-check.sh compares every verdict and design-verdict ref to the last FIRED line. Proposal: the pulse row covers design-verdict refs (revise -> designer owed, approve -> fixer owed).

## P-R11-17 Name the pre-round phase "prelude" in the playbook (filed 2026-11-15T23:28:49Z)
Owner naming 11-15: the work before the start record (the R11-PRE groups, evaluation, finder-gating) is the prelude. Proposal: dev/audit/README.md names it as phase 0 with its gate (start record + baseline pin), and the plan page shows it as the first phase.

## P-R11-18 Figure-block base mismatch between update_pr and prepr (filed 2026-11-16T00:24:33Z)
update_pr.sh refreshes a body figure block against the PR recorded base.sha (stale after main moves), prepr.sh verifies it against origin/main; one block cannot pass both, so any PR whose base.sha lags main deadlocks on update (#3638, 11-16). Local workaround: PATCH the PR base to main to refresh base.sha, then rerun. Proposal: both read one base (the merge base with origin/main) via one helper.

## P-R11-19: hot-file check reads every verdict unboarded in a cloud seat
review_packet.py handoff (via body_push.sh) refuses `hot-file: #N holds an unboarded merge verdict` whenever HPO_BUS_TRAIN_STATE is unset, which is every cloud seat; two finder-gating handoffs (r10-gh-read-residue-p3, r11-pre-ack-completion) stalled on #3627 at 2026-11-16T00:50Z. Proposal: read boarding from the train's published state (or treat unknown as advisory in a seat with no train state), so a seat is not blocked by a fact it cannot read.

## P-R11-20: class-open is 32% of review blocks (6/19 at 2026-11-16T03:45Z)
Recurring: fixers hand off with an incomplete enumerated universe or surviving self-test mutants (census #3625 twice). Owes a root-cause seat at round end and a check before review (e.g. prepr runs the group enumeration and mutant_run on the self-test).

## P-R11-21: Fix review runs on the opus family at minimum; no sonnet-family reviewer (filed 2026-11-16, planted-defect audit lines 7 and 8)
Measured (review_strength.py --guardrail on bus at origin/main f9b680fee4; evidence in r11/planted-audit/*.txt): model:sonnet real-catch incidence 5/164 = 0.030, record PRs 0/79 vs opus 6/21 in the same period, other PRs 5/77 vs opus 81/195; three consecutive disjoint sonnet blocks trip; model:claude-sonnet-5-5 1/20 (13 records, 0 caught). Routing source: tools/audit/seat/sweep_template.md:65 dispatches record-PR reviewers (triage, roster batches) on sonnet; 21 roster groups name a sonnet reviewer. Proposal: route every fix review, records included, to the opus family or above (template line and the roster reviewer field), with a dispatch-time refusal of a sonnet-family reviewer model and a self-test case plus null control; keep the model:<m> guardrail arms as the monitor and re-read model:claude-opus-5-5 on records after one round.

## P-R11-22 Define the planted-defect audit procedure
audit-dispatch (#3240) dispatches a planted-defect audit, but the tree defines no procedure (plant list, sample size, reviewer scoring); three of eight 11-16 trips stayed unreadable for that reason. Evidence: r11/planted-audit/REPORT.md.

## P-R11-23 Expire audit-dispatch DISPATCH lines
DISPATCH lines persist in the digest after their episode (#3240 carry 5 dismissed), so past trips re-raise every sweep. Evidence: digest 2026-11-16 held eight, two of one episode.

## P-R11-24 Reviewers on opus in the tree
Ruling, tvofi 2026-11-16, verbatim: "Switch all sonnet reviewers to opus"; scope ruling, verbatim: "Fix all of it with local overlay and file proposal". Applied now as a roster edit (handoff/audit-r10-roster a49efabfb2, R10-PREPR-DARWIN-SELFTEST-LANE model.reviewer and reviewerModel sonnet -> claude-opus-5-5) and a local overlay (r11/dispatch/pub-group.sh and pub-reviewer-relay.sh coerce a sonnet reviewer model to claude-opus-5-5; four one-shot reviewer scripts re-pointed). Related: P-R11-21 (same measurement, adds a dispatch-time refusal). Evidence: r11/planted-audit/REPORT.md.
Tracked sites at origin/main f9b680fee4 and the change each needs:
- tools/audit/seat/sweep_template.md:65 "Dispatch a record pull request's reviewer (triage, roster batches) on sonnet" -> every reviewer, records included, on opus or above.
- tools/audit/seat/cloud_dispatch.py:189-191 `LIGHT_REVIEW_MODEL = "sonnet"` (the model `--carry-only` and `--record-pr` resolve when no --model is given, resolve_model line 199-200) -> "opus", comment citing the ruling; :1551 and :1552 argparse help "(sonnet)" -> "(opus)".
- tools/audit/seat/instruments/cloud_dispatch.py.md:94 "`--carry-only` and `--record-pr` run a reviewer on sonnet" -> on opus.
- .claude/workflows/wave-3l-groups.json:36,52,68,100 `"reviewerModel": "sonnet"` (a retained wave roster, dev/archive/README.md:18) -> "opus", or left as a historical record by ruling.
- .claude/workflows/{audit-fix,audit-wave,web-fix-wave,web-decomp-stage,web-stamp,web-triage}.js and web-fragments.md:93: reviewer defaults are already 'opus'; the RANK tables admit sonnet as a reviewer when the fixer is haiku or sonnet -> add a floor (reviewer RANK >= opus). The `model: 'sonnet'` agents at web-fix-wave.js:362,400, web-decomp-stage.js:191, web-stamp.js:159,162,172 are reconcile, gate-wait, records and record-author seats, not reviewers: no change.
- dev/governance/roles/*.md: no reviewer-model sonnet found (standing-merge.md:4 is the merge seat's model, standing-dispatch.md and fix-review.md name none). A reviewer-model floor written into fix-review.md would be a policy change, owner approval before merge.
- dev/programme/RULINGS.md:227 records 2026-10-28 "that kind of reviews are for sonnet seats" (record PR reviews) -> mark superseded by the 2026-11-16 ruling.
- Roster tooling: roster values use family names ("opus"); web-fix-wave.js:91-92 RANK/tierOk has no entry for a full id such as claude-opus-5-5 and throws for it, while cloud_dispatch._family normalises it. The roster edit above wrote claude-opus-5-5 per the brief; either normalise in tierOk or write "opus".
Self-tests that pin the old model:
- tools/audit/seat/cloud_dispatch.py:1018-1020 check "a carry-only review and a record-PR review resolve sonnet whatever the roster rules" -> resolve opus, using a fixture group whose roster reviewer is sonnet so the override is visible.
- dev/audit/harnesses/r10_flow_dispatch_mutants.py:139 mutant "record-pr-opus" becomes equivalent once the constant is opus -> replace with "record-pr-sonnet" and "carry-only-sonnet" mutants, both killed by the new check.

## P-R11-25 Figure block goes stale on every head move outside the openers
2026-11-16: #3651, #3654 and #3657 each went pr-contract red (or app_push refused) because a scope-line figure block named a head the PR had moved past (a hand conflict merge, then the relay's row push). The openers refresh the block; a conflict-resolution push through app_push.sh --recarry does not, and the reviewer then sees a red that is paperwork. Countermeasure candidates: app_push.sh refreshes registered figure blocks at the head it pushes, as open_pr.sh/update_pr.sh do; or pr-contract's figure check is advisory on a head whose only new commits are main merges and row commits. Cost test owed at triage. Evidence: sweep.md 2026-11-16 05:3x-07:2x.

## P-R11-25 addendum (2026-11-16T10:0xZ)
Measured again on five remerges after hotfix #3661: `remerge_main.sh` -> `app_push.sh --recarry` runs prepr on the live body, which refuses (a) a figure block naming the pre-merge head, unrefreshable before the merge commit exists, and (b) reds inherited from main unnamed in `## Red checks`. Workaround used: strip the block for the push, `body_patch.sh` it back refreshed at the new head; name inherited reds first. Proposal: `--recarry` refreshes figure blocks at the merge commit it builds, and treats reds the merge base also carries as inherited.

## P-R11-26 design dispatch has no owed line that wakes the orchestrator (4th slip, 2026-11-16)
Instances: four rounds of design dispatch slipped (latest 11-16: six redesigns pushed 05:29-06:24Z sat with no design review at their tips until 10:35Z, ~5 h each, 6 groups; the earlier three the owner flagged in this round). Cause: `cloud_dispatch.py` and the tick's `DESIGN OWED:`/`DESIGN-BUILD:` lines cover a designer due and an approved design with no build, but nothing reports a design tip that moved past its latest verdict (a redesign after revise), and the tick's lines reach the digest only through owed_unactioned's two-sweep latch, which an acked or quiet board never trips. Process state (c): the process ran and did not produce the result.
Prototype (measured): `$HPO_STATE_DIR/r11/proto/design-watch/design_watch.py`, classifier over design/<G> vs design-verdict/<G> tips and the fire ledger: DESIGN-REVIEW OWED (tip past verdict, no reviewer fired since), DESIGN-BUILD OWED (approve at tip, no fixer since), DESIGN-REVISE OWED (revise at tip, no designer since). Self-test 8 cases incl. null controls; live run at 10:45Z before the ledger names were matched printed the five real gaps (positive control), and after the 10:35Z fires prints none (null control). Wired into wake.sh's 15-minute blind-spot slot, so a gap wakes the orchestrator within 15 min.
Proposal: land it as a `beat_jobs.py` row (`design-watch`) writing those lines to the digest, with the classifier in `roster_lib`/`cloud_dispatch.py`'s design reader, and add `DESIGN-REVIEW OWED` to owed_unactioned's owed family. Cost: one ls-remote + up to 2 fetches per design per 15 min (~20 s). Benefit: ~5 h x 6 groups of design latency this round alone.

P-R11-26 note: the watch must read after-edges (ROOMS-P3 approved 10:43Z but after ROOMS-P2): a build is owed only when every after-group is done or handed off.

## P-R11-27 pr_branch_lock never frees a lock whose holder and run pids are both dead in drain state
Measured 11-16: upd-fix-r11-pre-owner-criteria.lock read `69574 69597 <epoch> drain` with both pids gone; remerge_main.sh waited its full 1500 s with no output line. Workaround: move the lock aside after `ps -p` shows both dead. Proposal: pr_branch_lock takes over a drain-state lock whose holder pid is gone, and prints a WAITING line naming the holder before it blocks.

P-R11-27 RETRACTED (11-16 11:25Z): every upd-*.lock rests at <dead pids> drain; the lock is the flock on the fd, not the file, so the hold was not stale. The 1500 s silence was prepr FULL inside app_push --recarry, which buffers output until exit. Replacement proposal, same id: app_push --recarry streams prepr progress lines, so a long run is distinguishable from a hang.

P-R11-25 addendum 2 (11:55Z): measured fix for the remerge timeouts. body_patch the live body first (inherited reds named, figure block refreshed at the current head), then remerge_main.sh with that live body: app_push printed `prepr SKIPPED: HEAD 36eb8805 is the clean merge of the live head and origin/main, and the body is the live one`. The push took minutes, against two 25-30 min timeouts. Then body_patch again to refresh the figure block at the merge head.

## P-R11-28 a fixer handoff whose body still names the previous tip strands the PR (handoff-body-stale)
Measured 11-16: #3633 conflict fixer pushed handoff 81119045 but left handoff-body naming a59eafe2; the relay owed handoff-body-stale and never updated the PR for an hour; the delta-reviewer publisher then published at the old head. body_push.sh refuses head-stale only for ## Head, not for a body commit whose Code: trailer lags a later code push. Proposal: cloud_dispatch fixer prompt ends with a body_push step mandatory after any code push, and the relay prints handoff-body-stale to the digest (wake), not only the level file.

## P-R11-29 orchestrator scratch worktrees left on a PR branch block the relay (third instance 11-16)
#3657 (wt-3655) and #3602 (wt-3602) handoffs sat BUSY "checked out elsewhere" for 1-2 h each. Workaround now: detach clean worktrees holding open PR branches, skipping ones an update_pr/remerge run is using (I detached one in use and re-attached it at once; no push was lost). Proposal: worktree_gc.sh detaches a clean branch worktree whose branch has a pending handoff and no live pr_branch_lock, and the relay level line names the holder path in the digest.

## P-R11-30 a fixer BLOCKED.md on handoff-wip reaches no orchestrator wake
Measured 11-16: the finder-critical #3658 fixer pushed BLOCKED.md (figure-block base disagreement) at 11:16Z; nothing surfaced it for ~2 h; found only by a liveness audit the owner asked for. Proposal: the relay carry-fold arm already reads handoff-wip BLOCKED.md; print a BLOCKED <topic> <question first line> line to the digest (a wake), not only to the level file.

## P-R11-31 planted defects never reach isolated-worktree dimensions
The planting seat (11-16) found D0, D3, D9, D11, D13, D14, D15 and D16 work in their own git worktrees, which plant_recall.py refuses to plant (any tree inside a git work tree). So the 9 price-optimality and 7 actuator-write plants can be found only by export-reading dimensions, not by the dimensions whose brief owns those classes: recall per kind is biased low for exactly the classes D0 and D16 exist for. Proposal: plant into each isolated worktree as a separate unpushed commit the finder cannot see (or a per-worktree export), so every dimension faces the plants of its class.

## P-R11-32 — the cancel-sweep and tick read the round roster from origin/main only
The beat cancel-sweep prints "priority rule unreadable: no wave-r<N>-groups.json at origin/main" while the round-11 roster lives on handoff/audit-r11-roster; and the tick loop ran 5 h on a checkout lacking a merged hotfix (NameError SEAT_WINDOW_MIN) because its restart rule only fires on tick_loop.sh/cloud_relay.sh commits. Proposal: read the roster via roster_lib.default_roster_ref; restart the tick on any commit touching orchestrator_tick.py; surface tick Traceback as its own digest line instead of "no provenance".

## P-R11-33 — cloud finder boxes (prototype r11/proto/finder-cloud, PROPOSAL.md beside it)
audit-find.js runs finders only as sub-agents of the session running it, and cloud_dispatch.py has no finder/box role; planting has no step between Prepare and Finders; the overlap twin has no prompt renderer; cloud_dispatch still routes carry-only/record reviews to sonnet. Proposal: a cloud_dispatch --role finder-box rendering audit-find box prompts verbatim, a plant hook between Prepare and Finders taking a locally built tar, a twin renderer. Verify-stage recall caveat (plants absent in verifier trees) is carried to the verify stage brief.

## P-R11-34 — round-11 readback and handoff-wip disposal
roster_queue.py:72 hard-codes the r10 roster file, so every round-11 append-carry readback prints FAILED although it landed (3 false lines 11-16); and cloud_relay dispose refuses handoff-wip/ refs, so 15 stale carry-fold lines cannot be cleared. Proposal: readback via roster_lib.roster_path at the ref; dispose accepts handoff-wip/; open_driver clears a fails.json key once ledger.py landed says landed (42 stale keys cleared by hand 11-16).

## P-R11-35 — pub-group renders an already-merged part
cloud_dispatch --part k re-renders a part whose PR merged when its carries are unmarked (carry_fold failures), so 3 fixers fired 13:45Z on merged parts (MACHINERY-LIMITER p1 #3627, RELAY-REBUILD p1 #3648, CYCLE-P3). Root cause also mine: fired before the queued marks landed, against the triage seat's order. Proposal: the renderer refuses a part whose carries a merged PR body names as Carry-landed; orchestrator rule: no part dispatch while mark-carry lines for that group are pending in the queue.

## P-R11-36 — the cloud comms protocol becomes standard for every cloud seat (owner 2026-11-16)
Owner: "The cloud capability should be standard if it works well for all cloud seat." Prototype: r11/proto/finder-cloud/box_comms.sh (heartbeat, per-step checkpoint to handoff-wip/<topic>, inbox ref with numbered STOP/RESUME/SKIP/NOTE acked on the progress ref, resume-from-ref, result-only collect), proved by CAP2 (2026-11-16 14:17Z: sub-agent ran, 2 checkpoints, inbox NOTE acked, report check ok). Proposal: cloud_dispatch.py renders the protocol into every role (fixer, reviewer, designer, design-reviewer, probe, finder-box); finder_watch.sh generalises to seat_watch for all fired seats; the relay reads heartbeats for SEAT ENDED NO RETURN instead of the 2 h dispatch-age guess. Local overlay in use from 2026-11-16 (comms addendum appended to every fired stub) — uses and cost logged per fire.

## P-R11-37 C8 x CARRY deadlock (2026-11-16T15:27:40Z)
bus.sh confirm refuses a merge verdict whose head has a concluded red (card C8); bus.sh dispatch --reviewed-head refuses a range review_carry answers CARRY. A verdict at a red head whose carry lands on a green head can then be neither confirmed nor re-reviewed (#3654, b197da1e -> 616ecd82). Proposal: confirm accepts a carried verdict at the live head when classify --pr reads it GREEN and review_carry answers CARRY. Workaround: a full reviewer at the live head (cost about one review).

## P-R11-38 open_pr timeout closes an outside PR (2026-11-16T15:38:19Z)
A 7200 s timeout around open_pr.sh fired between its two pushes; the EXIT trap closed #3667 (outside, reviewer in flight). Proposal: the opener treats a timeout or TERM after the PR exists as leave-open plus ROWLESS (update_pr ensure_row owes the row), never a close, at least for outside, critical-path and hotfix groups; callers drop the outer timeout.

## P-R11-39 relay date -d on BSD (2026-11-16T15:48:54Z)
cloud_relay.sh prints an empty unchanged-since date on macOS: GNU date -d @epoch; BSD needs date -r. Log text only.

## P-R11-40 roster_edit lost-race leaves fold worktree unusable (2026-11-16T15:49:37Z)
After PUSH_ATTEMPTS lost races roster_edit refuses rc 2 and leaves its commit in the worktree; every later reuse refuses (HEAD on no origin ref). The relay cloud-fold-wt failed every carry-fold from 04:08 to 15:50. Proposal: on the final refusal, detach the worktree back to the fetched tip (or a fresh worktree per op).

## P-R11-41 self-test table: main absorbs its own drift; no per-red hotfixes (2026-11-16T16:05:33Z)
- Root cause: dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md, on handoff/r11-rca-selftest-table-drift (state (c)).
- Defect: the drift step on a push to main refused 54 of its 55 conclusions from 2026-11-14T14:59Z. Six re-record hotfixes landed or were handed off in 48 h (#3589, #3595, #3606, #3629, #3652, 142926ec66). Each was open for 62-152 min (median 105), with a fixer, a reviewer and a FULL CI run, and each was outrun by merges that added reads (#3622 merged 4 min before #3652).
- Refused, with numbers in the RCA:
  - the static PR-time detector: recall 14 of 67, precision 4%;
  - a Darwin approximation: no strace there;
  - traced pull-request CI: about +35 min per FULL job, over the 30-min cap.
  - precheck on fix/r11-pre-shared-files stays as built: at most 22 of 67.
- Proposal (C5): build the unbuilt half of P748 part 1, the main-side absorb.
  - On a red drift step, `selftest_scope.py absorb --from` that run's selftest-closures artifact into ONE standing pull request (union, updated in place on every red push), merged by the train.
  - Never one pull request per measurement, which races exactly as the hotfixes do.
  - Placement is the owner-pending D1/D2 of the R11-PRE-SHARED-FILES body: the record-autofix write set, or the callee's read-only grant.
  - Owes: the bugclasses.json class (additions); red on a planted read, green after the bot commit; null control, a green push writes nothing.
- Interim (C6, no tooling, legal under the freeze): dispatch no hotfix per drift red (non-required, inherited). Once per record batch, commit main's latest push run's selftest-closures artifact as tools/ci/selftest_closures.json, as 142926ec66 did.
- Legality: main is red from this class now (e352724335, the instance 142926ec66 repairs, not yet merged), so the main-red exception would admit the build. The owner's D1/D2 placement still gates it.

## P-R11-42 bare model alias in fixer payloads (2026-11-16T15:59:49Z)
pub-group rendered model "sonnet" (roster alias) into the payload for ACK-COMPLETION and PLAN-RENDER part 1; both seats fired 13:44Z returned nothing in 2 h. Proposal: cloud_dispatch.py resolves roster aliases (sonnet/opus/haiku/fable) to full ids and refuses a bare alias.

## P-R11-43 opener runs no prepr when the fixer did (owner ruling 11-16) (2026-11-16T16:10:29Z)
Owner: "the opener doesn't need to run prepr at all if the fixer did it." Today open_pr.sh calls app_push.sh --reuse. That runs prepr in full unless origin's handoff-body/<topic> tip carries a `Prepr: <sha> <tree>` trailer, and even with one, prepr still runs under PREPR_SKIP_CODE (merged structure, ci predict). Only body_push.sh writes the trailer, from a passing full-run receipt in the same checkout. Cloud fixers and scoped runs therefore never carry one: on this host, 192 of 329 p1 logs read "full prepr RUNS: ... no receipt", and 4 of the 5 open topics at onset had none. Measured: DX0's open spent 1:58 h in p1, with ci_predict --record-self-tests alone over 40 min, and reached its 7200 s timeout.
- Proposal: app_push.sh --reuse (open and update) replaces prepr with `prepr.sh --body-check <body>` whenever the fixer's pass is evidenced. That covers the pr-contract body check, carry, preflight, figures, figure blocks, ref_privacy --check and body privacy. judge_commits and row_only_checks stay unchanged.
  - Evidence: the Prepr: trailer, or a receipt line that body_push.sh writes into the handoff-body commit from any passing prepr, scoped runs included, with the skips named. Cloud fixers then qualify.
  - Anything else keeps today's path. CI pr-contract and the suite gate the merged head as now.
- Owes:
  - an app_push self-test case: when evidenced, prepr is not called, --body-check is called, and a refusal stops the push; null control: no evidence runs prepr;
  - body_push writes the receipt line;
  - open_driver needs no new environment.
- Prototype (local, untracked, in use from onset) in r11/proto/opener-noprepr/:
  - open_pr_noprepr.sh: the gate and the environment;
  - noprepr_bash_env.sh: a BASH_ENV hook that re-executes prepr.sh as --body-check, only in open_pr's pr/<topic>/{body.md,wt} shape;
  - noprepr_lib.sh: np_key.
  - Test: the receipted r11-pre-new-dimensions-p2 passed --body-check (rc=0) in 3m15s on the loaded host. Null controls (no key, no flag, another script) fell through to the normal prepr.

## P-R11-44: update_pr figure-block base disagrees with prepr verify base
update_pr.sh re-renders a body figure block at the PR recorded base.sha, while prepr.sh --body-check (via app_push) verifies it against live origin/main. When main changed tests/closure.py after the recorded base and the head does not need a main merge (not DIRTY, no conflict: ruling R4), the two renders differ (SCOPED vs FULL) and every update refuses. Measured on #3658 (two update runs refused) and on finder-gating #3633 (2026-11-16 17:4xZ). Workaround: remerge_main.sh first. Fix: one base for render and verify (the base pr-contract uses).

## P-R11-45 merge_pr.sh refuses UNSTABLE after saying it proceeds
Onset 2026-11-16T18:17:20Z (#3630). merge_pr.sh prints "OPTIONAL-RED, proceeding (mergeState=UNSTABLE): tests / nightly-status" and then exits 1 on "not clean", because its last state check admits only CLEAN and HAS_HOOKS. While nightly-status is red on main every head is UNSTABLE, so the landing tool cannot land any pull request. Workaround: gh pr merge --merge --match-head-commit at the verdicted, approved head, then postmerge.py by hand (#3630). Overlay from 2026-11-16T18:18:40Z: $HPO_STATE_DIR/r11/proto/merge-unstable/wt, origin/main plus one line admitting UNSTABLE at the final state check. Proposed fix: admit UNSTABLE where every red is outside merge_train.py owed-reds.

P-R11-44 measurement (#3670, 2026-11-16T18:29:32Z): candidate head 342b78e2 (live efc63b60 + 95e70c96); merge-base is 367c3b9c against both bases, so mb is not the difference. figure_block.py render scope-line --base 6f422812 (recorded base.sha) prints "MODE: SCOPED -- 28 script(s) run, 5 scoped out."; --base origin/main 95e81782 prints "MODE: FULL -- every test script runs, nothing is scoped out." The base-overlaid program differs, as stated above. After remerge_main.sh moved the head, base.sha read 95e81782 = origin/main and update_pr passed (figure blocks 0 refused). No overlay used.

## P-R11-46 remerge_main.sh accepts a detached worktree but app_push refuses one
Onset 2026-11-16T18:23Z (#3670). remerge_main.sh header says "The worktree may be detached: it is reset to origin/<branch>", but it pushes with app_push.sh --recarry, which requires refs/heads/<branch> to exist AND equal the worktree HEAD (app_push.sh lines 579-581). Measured: a detached worktree with a stale local branch c2e20819 refused "worktree HEAD (577a89da) is not the committed tip"; with the local branch deleted it refused "no local branch fix/r11-outside-honest-metered-floor in .../rm"; both after a clean local merge, so the head never moved. Worked: git worktree add -B <branch> <wt> origin/<branch>, then remerge_main.sh, then detach the worktree before update_pr.sh (which refuses a branch checked out elsewhere). Proposed fix: remerge_main.sh resets with git -C W checkout -q -f -B BR TIP (as update_pr.sh does) instead of reset --hard TIP, and detaches after the push; fix the header.

## P-R11-47 a box re-runs the start check and knows nothing of accepted gaps
Onset 2026-11-16T19:17Z. audit-find.js Prepare step 7 runs check_scopes.py --round N in every box and the box stops on rc 1. The orchestrator had run the same check at the pin and the owner accepted its 11 gaps, but nothing carried that to the boxes: B10 blocked 4 minutes after firing and the other ten would have. Cost: one wasted fire of 11 boxes and about 8 minutes. Workaround: finder_box_dispatch.py (prototype) takes --accepted-gaps N and renders a clause that continues past rc 1 only when the start evaluation is the only FAIL and names exactly N gaps. Proposed fix: the start evaluation is judged once, at the pin, and a recorded acceptance (ids and count, in the round state) is what Prepare reads; Prepare itself runs only the scopes proof.

## P-R11-48 core REST quota spent to zero (2026-11-16T19:5xZ)
Observed: core remaining 0 of 5000; gh-calls.log names 2503 local calls in 60 min, 1061 of them orchestrator_tick.py (28 open PRs, per-PR pr view and ruleset reads: 140 ruleset reads/h), the rest of the bucket spent off-host (cloud seats share the token). Effect: train add refused (HTTP 403), relay confirm and landings stall until reset. Proposal: tick caches the ruleset per pass and reads PR state from one listing; measure with gh_calls.py --top before/after. No overlay built: waited 4 min for the reset.
Second exhaustion 19:4xZ: 5000 spent in ~10 min after the 19:39Z reset; local log shows only a few hundred calls, so the bulk is off-host (cloud finder boxes and reviewers share the token). Reset 20:38Z.
Workaround built: r11/proto/app-token-reads/with_app_token.sh runs one command with GH_TOKEN = a minted hpo-author installation token (tools/pr/app_mint.sh, revoked on exit), so landings read on the App installation bucket (measured 5000/4998). Never for owner-identity steps. Permanent fix candidate: seat read tools fall back to the App token when the owner bucket is spent.

## P-R11-49 land_handoff.sh (overlay) merges main into the PR head before the handoff code
When the handoff already merged a newer main and resolved a conflict the old PR head has with main (#3633 roster_edit.py, #3679), the overlay stops LAND: CONFLICT. update_pr.sh, which merges the code sha first, lands it. Fix the overlay order (code, then main); measured on #3633 and #3679 2026-11-16.
Measured 20:38:50Z +300s after the stale loops were stopped: core used +236 (about 2800/h, under the 5000/h cap); 108 local logged calls in the same window, the rest unlogged (urllib callers or off-host). Before the stop, 5000 went in about 10 min; the stopped loops are the likely main cause.
P-R11-46 cause found 2026-11-16 20:58Z: update_pr.sh line 74 (git worktree remove --force $WT) fails when $S/pr/upd-<branch> is a worktree whose admin dir in the main clone was pruned (orphaned .git file). The relay retries forever. Workaround: move the orphan aside and re-run from a worktree of the owning repo. Countermeasure: update_pr removes an orphaned WT dir (rm after checking no unpushed work) instead of stopping.
- P-R11-50 (orchestrator, 2026-11-16T22:43:52Z): owed_unactioned.py cannot key ledger kind train-parked (OWED train-parked #3245) and prints UNACTIONED-UNREADABLE every sweep; add the kind or drop the row. Cost: one board row per sweep.
- P-R11-51 (orchestrator, 2026-11-16T23:02:01Z, instrument failure): update_pr.sh (upd_figures) renders the scope-line figure block against the PR recorded base.sha while prepr verifies it with figure_block.py verify --base origin/main; after a main merge the merge-bases differ, so every update of a PR whose handoff merged main is refused (3633 3663 3667 3679, and the P-R11-44 family: body_push on 3628 3641 3662 3667 3679). Overlay: r11/proto/update-pr-figure-base/update_pr.sh (renders against origin/main when main was merged). Fix: one base for render and verify, owned by figure_block.py. Cost: ~6 PR-landings blocked 1-3 h each this round.
- P-R11-52 (orchestrator, 2026-11-17T00:07:23Z, instrument deadlock): a merge verdict whose reviewed head had a concluded red gate cannot be used once the PR head moves by a clean main merge and goes green: bus.sh dispatch refuses a re-review (review_carry CARRY) and bus.sh post refuses the carried verdict (C8, red at the reviewed head); train add then refuses for the unposted tip. Hit on #3654, resolved by a mandate hand merge. Fix: C8 judges the carried verdict at the current head when review_carry says CARRY.
  - P-R11-51 addendum (2026-11-17T00:18:07Z): also fires when main was NOT merged (#3676): update_pr renders on the recorded base.sha, prepr verifies on origin/main, so the scope-line value differs (SCOPED vs FULL). Fix: render and verify on the same base always; workaround = figure_block.py refresh --base origin/main --head HEAD then app_push.sh --reuse.

## P-R11-53 relay handoff arm updates a merged PR branch (2026-11-17T00:40Z)
cloud_relay.sh handoff arm attempted update_pr on fix/r11-pre-plan-render (PR #3622, merged) instead of open #3676 on fix/r11-pre-plan-render-pr; the push was refused (figure block) and the handoff stood owed. Workaround: hand landing with the update-pr-figure-base overlay, branch named explicitly (cost ~5 min seat). Proposal: the handoff arm resolves the branch from the OPEN PR whose head topic matches (topic_grammar order), never a merged PR branch.

## P-R11-54 cloud_dispatch --part doubles the -p<k> suffix (2026-11-17T00:58Z)
With resume.branch already fix/<topic>-p<k>, --part <k> appends another -p<k> (r11-pre-toolchain-pin-p3-p3, r11-pre-handoff-bookkeeping-p2-p2), and a wrong --part silently dispatches carries an earlier part built (toolchain-pin p3 fired as Part 1, cost one Fable seat ~15 min). Proposal: derive the part from resume.branch and the merged parts body Brief-carries, refuse a --part whose carries a merged part already answered, and never double the suffix.

## P-R11-55 no-return arm blind to comms heartbeats (2026-11-17T01:03Z)
cloud_relay.sh SEAT ENDED NO RETURN fired for r10-gh-read-residue-p3 at 2h while the seat heartbeat at 00:53Z on handoff-wip/<topic>-comms (the cloud comms standard). Proposal: the no-return arm counts a handoff-wip/<topic>-comms commit newer than the dispatch as a return signal (alive), and reports the heartbeat age instead.

## P-R11-56 ci_predict self-test-reads false positive on tests/entities.py (2026-11-17T01:30Z)
prepr 6d predicts tests / closures SELF-TEST READS UNDER-SCOPED tests/entities.py (via owed_unactioned.py -> orchestrator_tick self-test) at #3682 and at its base d5ba8b8c, where CI closures is green; the --single re-record is a no-op. Cost: one opus fixer stop and re-fire (about 20 min). Proposal: the self-test-reads arm of ci_predict attributes a subprocess reads the way closure --single records them, or drops a prediction the CI base run contradicts.

## P-R11-57 cancel_superseded priority_pass reads the roster from tools/ (2026-11-17T01:40Z)
priority_pass sets root = SEAT.parents[1] (= <repo>/tools), so the roster read raises RosterNotFound, a broad except swallows it, and every cancel-sweep prints priority unreadable. Inert today (priority_cancel is false in ci_priority.json), but it hides that the priority arm never ran. Overlay: r11/proto/cancel-priority/cancel-priority.patch (parents[2]); not applied, no behaviour change while priority_cancel is off. Proposal: fix root, self-test the real layout, surface the swallowed error.

## P-R11-58 verify-overlay: concurrency arg, detached worktrees, planted verify trees (prototype r11/proto/verify-overlay, onset 2026-11-17T11:14:08Z)
- audit-find.js/audit-verify.js have no per-run concurrency cap; the runtime cap is min(16, CPUs-2), above the owner local seat cap when other local seats run. Add args.max_concurrent (semaphore around agent()).
- Parallel verifier/judge/runner/sweep seats each run git worktree add <dir> <branch>; a branch checks out once, so all but the first fail. Use --detach.
- CARRY-verify (finder-prep): export-seat findings were measured in a planted export; verify/judge/leads trees are unplanted, so recall reads ~0 by construction. Overlay points those seats at a private copy of the planted finder export (args.planted_export, args.planted_seats); runner rows stay unplanted, judge re-runs not-reproduced planted-seat rows by hand.
- Intake needs rotation/scopes passed as parsed JSON (~32 KB per launch); accept a path read inside the run instead.
Cost so far: 25 min build. Triage: round end.
- (P-R11-58 add, 2026-11-17T11:41Z) cloud_dispatch.py renders environment_id from the overlay (HPO_CLOUD_ENV_ID=env_01WRxrDV...), which no longer exists: every create returns 400 environment_not_found; the live environment is env_01MWCXY5ByfCeQwVGRLhMrGH. The pub-*.sh helpers export the dead id. Fix the overlay value; have the self-test refuse an id the API does not list.
- (P-R11-58 add, 2026-11-17T11:46:41Z) proto/update-pr-figure-base refreshes the figure block against the PR recorded base when main is not merged, while prepr verifies against origin/main: the push is refused. Seat workaround r11/seat-repairs5/s3700/update_pr_forcemain.sh (MAIN=1). Fix: refresh against the base the push gate will read.
- (P-R11-58 add) audit-find.js from:intake: the gatherer reads a failed fetch as an absent box and intake refuses the whole round; 3 of 13 boxes lost this way on 2026-11-17 (four parallel fetches in one checkout). Retry the fetch and tell absence (no ls-remote ref) from failure.
- (P-R11-58 add) worktree_gc.sh on-remote arm removes an orchestrator workflow checkout (clean, detached, head on origin) while a workflow uses it; intake lost 3 then 1 box to it. Overlay/workaround: untracked KEEP-ORCH.txt. Fix: a keep-marker or lease the collector honours, or name the orchestrator scratch roots in its skip list.
- (P-R11-58 add) audit-find.js gather: a single agent misread (truncated listing) refuses the whole round and costs a full leads re-run (~1.8M tokens each, 3 runs on 2026-11-17). Retry absent boxes in-script with an exact command, or read reports-<box>.json deterministically (no LLM transcription of 100-200 KB JSON).

- P-R11-59 verify-cloud (2026-11-17T14:52:09Z): cloud verifier and judge boxes beside the local audit-verify.js (owner request 2026-11-17). Prototype r11/proto/verify-cloud/{verify_box_dispatch.py,render_verify.mjs,make_findings.py,test_ingest.mjs} + verify-overlay/make4.py. Permanent fix: audit-verify.js gains cloud_units/cloud_judge ingest arms and cloud_dispatch.py gains --role verifier|judge rendering from the workflow own prompts. Measured effect: local pace 1 unit/h at cap 4; 11 units offloaded to 4 boxes.

- P-R11-60 figure-block-base (2026-11-17T15:30:48Z): body_push.sh renders the scope-line block against the open PR recorded base.sha, but prepr step 7 / pr-body lint verifies against git merge-base origin/main HEAD; every fixer whose head merged a newer main than its PR recorded base is refused BODY-LINT whatever the body says (5 instances 2026-11-17: #3667 #3670 #3688 #3679 #3663). Fix: one base rule shared by figure_block refresh and verify (the recorded base, as pr-contract reads it). Workaround: orchestrator update_pr.sh moves the recorded base.

- 2026-11-17T18:07:09Z ROUND-END BATCH: the 17 instrument carry groups the carry map created (r11/carry-map/NEWGROUPS.json, class instrument: R11-CARRY-MERGE-TRAIN, -ROSTER-WRITE, -FOLD-ARM, -RELAY-P12, -FIXER-CONTRACT, -PREDICT, -LOOP-LEDGER, -TICK-OWED, -BEAT-RECORD, -DISPATCH, -PLAN-PAGE, -ROUND-METRICS, -ROUND-START, -POLICY-BUDGETS, -LOOP-POLICY, -MACHINERY-CHECK, -TOOLCHAIN) join this file in the round-end triage (owner ruling 2026-11-17); survivors are built in R12.

## P-R11-62 relay updates run scoped prepr, never full (owner ruling 2026-11-17)
cloud_relay.sh's handoff arm runs update_pr.sh -> app_push.sh -> full prepr.sh when the handoff body carries no `Prepr:` receipt. Measured 2026-11-17: one full prepr on #3697 held the relay pass 65 min, blocking every relay and confirm (verdicts for #3684/#3701 relayed by hand). Owner: the relay runs at most a scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1), and none when the fixer's receipt is present. Workaround in force: tick_loop relaunched with both variables set (sweep line WORKAROUND relay-scoped-prepr). Permanent: the relay's update arm sets them itself.

## P-R11-61 update_pr.sh renders the scope-line figure block at the pre-push base (prototype r11/proto/figure-base-overlay, onset 2026-11-17T18:49:24Z)
Fault: update_pr.sh upd_figures refreshes the scope-line block against the PR's recorded base.sha read BEFORE the push, while prepr step 7a2 verifies against origin/main (mb = merge-base(origin/main, HEAD)); every update of a PR whose recorded base is behind is refused (#3667 #3670 #3688, board-repair2 18:44Z).
Measured which base CI verifies: pr-contract's figure step uses github.event.pull_request.base.sha, and GitHub re-records base.sha on every push to the head: #3667 cc2a14d02e -> b6e52b0598 and #3670 69053da4f9 -> b6e52b0598 after the overlay pushes, #3697 -> 8e76c192d2; in each case merge-base(base.sha, head) equals prepr's mb. So after a push prepr agrees with CI and update_pr does not; the recorded base is right only for a body-only PATCH (no push, base.sha unchanged).
Before: unpatched update_pr on #3667 (code 8fbbe09a) REFUSE figure blocks 1 refused (r11/proto/figure-base-overlay/before-3667.log).
Overlay v1 (tools/, overlay.diff: prepr verifies against the base update_pr rendered with): #3667 pushed c12695cf (after-3667.log), #3670 pushed d112c64e, but the pushed body named mb=pre-push base and pr-contract would have refused it; post_sync.sh re-rendered at the new base.sha and body_patch.sh'd both (verify 1 refused -> 0 refused). v1 also ran origin/main's prepr on a head lacking tools/audit/seat/shell_hazard.py (#3688 refused): retired.
Overlay v2 (tools2/, overlay-v2.diff, one line): upd_figures "at the head to push" renders against origin/main; body-only keeps the recorded base; prepr untouched. #3697 pushed 2d9aa137, post-push verify against the new base.sha 0 refused with no patch.
Fix: tracked update_pr.sh as v2 (and body_push.sh/open_pr.sh p2 by the same rule: recorded base only when no push follows); a self-test arm that pushes a head merging a newer main and verifies at the re-recorded base. Supersedes the direction of P-R11-60's fix text ("the recorded base, as pr-contract reads it" holds only for edits without a push). Triage: round end.
- (P-R11-61 add) v2 is not sufficient alone: #3688 (head c610244d, main not merged) kept base.sha b98c78e0f6 across the push; mb matched (b08346b222) but the block still refused, because figure_block runs the BASE tree's program (figure_block.py, closure.py) and v2 rendered with origin/main's. #3705 also kept its base across a push. So base.sha is not predictable before a push. Fix as measured: after every push, re-read base.sha, verify, and on refusal re-render against it and PATCH the body (r11/proto/figure-base-overlay/post_sync.sh: #3667 #3670 #3688 refused -> 0 refused; #3696 #3697 0 refused with no patch). Tracked fix: update_pr.sh/open_pr.sh run that step after the push.
- (P-R11-61 add, 2026-11-18) prepr.sh's figure_block verify also checks against origin/main while update_pr.sh and pr-contract render against the PR's recorded base: #3705 update refused (scope-line c19f09a9 vs merge ac62b027). Overlay: r11/seat-repairs7/tools-wt3 prepr.sh verifies at the recorded base. Same family: one base for render and verify.

## P-R11-63 seat checkouts survive worktree GC (2026-11-18)
Worktree GC removed s14/upd-3562 and relay-tools, which pub-group.sh, pub-reviewer2.sh and archive-wip.sh cd into; dispatch seats ran overlay copies (r11/seat-repairs7/tools-wt*). Proposal: those tools resolve their checkout through one pinned path the GC skips, or create it on demand.

## P-R11-64 RCA: PR instrument-self-tests runtime vs 30-min timeout (2026-11-18)
24-29.6 min runs against a 30 min cap; cancelled >=4 times (#3679 x1, #3696 x2, #3708 x1), each costing a rerun and a reviewer delay. Owed: root-cause seat (cause, cost test, countermeasure: shard, raise cap, or trim).
- (P-R11-61 add, 2026-11-18T02:23:26Z) recurrence count 4+ today (#3705, #3688 x2, earlier body_push cases): prepr.sh:264 verifies the figure block at origin/main while update_pr/body_push render at the recorded base. Class reaches root-cause threshold; RCA seat owed at round-end with P-R11-64. Workaround in use: overlay app_push --reuse with HPO_FIGURE_BASE=<recorded base>.
- (P-R11-61 add, 2026-11-18T03:13:58Z) a push that merges main moves the PR's recorded base.sha (#3688: b98c78e0 -> 99a4010e), so a figure block rendered at the pre-push base is stale immediately. Fix shape: render after the push against the new base.sha, or render+verify both at origin/main. One base for render and verify.

## P-R11-65 (bottleneck 2026-11-18T07:52:08Z): reviewer blocks of class `harness` are 50% of blocks (5/10, 24 h) vs 30% threshold
Recent instances: #3708 design-trace-missing x3 rounds (part-1 demonstration owed by the design note, gated on an owner D1/D2 ruling the brief did not carry). Owed: root-cause seat (defect-root-cause.md) — candidate cause: a fixer brief for a group whose approved design names a CI demonstration does not state where that job may live or whether the owner ruled it, so the fixer hands off without it. Countermeasure candidate: cloud_dispatch fixer brief lists every design.md "demonstration" line with its ruling status; refuse handoff while one is unruled. Rule at round-end triage (loop-study L-ruling: RCA once per family at round end).

## P-R11-66: cloud finder boxes must run their seat inline, not through the Agent tool
The cloud frugal plugin's guard_expensive refuses any Agent spawn above sonnet, so a box whose prompt spawns its opus seat via Agent stops at FINDERS (D3-top6 BLOCKED 2026-11-18T08:0xZ; same class as the 11-17 D3 cloud block). The box session is already the required model. Fix: finder_box_dispatch.py's prompt says "you are the seat; run it inline"; Agent only for haiku/sonnet locate/extract workers. Workaround in use: inbox line per box.

## P-R11-67 — seat cleanup deletes only its own worktree (2026-11-18T11:55:05Z)
A local seat removed the whole shared ~/hpo-orch/r10s6/scratch/ at the end of its run, destroying three other running seats

## P-R11-68 — cloud fixer briefs vs the frugal inline guard (2026-11-18T12:46:33Z)
Cloud boxes run the frugal plugin: guard_expensive refuses opus Agent spawns and the inline guard refuses a 6th inline discovery op per prompt. A brief saying "no subagents" therefore leaves a seat no legal way to read code (5 fixers stopped 12:4x). Proposal: cloud_dispatch briefs say "delegate discovery to haiku/sonnet workers, keep reasoning inline"; supersedes P-R11-66.

## P-R11-69 — hand-fired reviewers bypass the bus (2026-11-18T14:07:55Z)
Reviewers created directly with RemoteTrigger (no cloud_dispatch payload) have no bus nonce, so their verdict lands on refs/heads/verdict/<pr> without a posted comment and train.sh refuses the add (#3696). Proposal: the orchestrator fires reviewers only from a published dispatch (cloud_dispatch), never ad hoc; a guard in train.sh/owed_watch names the cause instead of the generic mismatch.

## P-R11-70 — machinery_ratchet: audit-round evidence is record, and record lines are not churn (2026-11-18)
#3723 (the round-11 register) failed policy-docs on churn_per_kilo_product_lines (36052 vs cap 14797 + band 3636). diff_stats charges every line outside PRODUCT_PREFIXES (custom_components/, blueprints/) as a nonproduct line, dev/programme/ included; RECORD_PREFIXES sets only a merge's kind. So the round's ~480k lines of finder/verifier/judge evidence under dev/audit/rounds/ drive churn, and adding the prefix to RECORD_PREFIXES alone would not move churn (fix review of #3723 at 7f2ba2d2a7 corrected this). The PR deduplicated 41 identical copies (36124 -> 34898) and raised the cap to 34898 under mandate 6893738184. Proposal: (1) add dev/audit/rounds/ to RECORD_PREFIXES; (2) leave record-path lines out of churn_per_kilo_product_lines, so evidence volume never prices as machinery; (3) re-measure and record the cap down in the same PR, restoring what this raise lifted. Optional: count identical-blob copies once (diff -C). Triage: round end.


## P-R11-70: the plan page phases go stale
The page draws phases only from the tracked dev/programme/round11/phases.json. Nothing in the beat updates that file, so it read all phases "not started" on 2026-11-18 while the plan was done and the fix waves were running.
Proposal: the plan-beat passes --phases from an overlay key, with the orchestrator updating phases at each phase move, and the tracked file is synced at the stamp.
Workaround in use: an overlay at r11/phases/phases.json, rendered by hand, plus a records PR.


## P-R11-71 RCA: an OWED-ACK on a blocked-stop is not an answer (root-cause seat, 2026-11-18; prototype r11/proto/blocked-stop-ack)
Cause, state (c): owed_unactioned.py was followed and did not produce its result. It keys `OWED blocked-stop <topic> <sha>` on the topic, so (1) an ack on any sha the key carries covers the stop: the DESIGN-BUILD ack af8f7048 (06:23Z) hid the r11-intake-r10-residue stop a12c4c2c (06:37Z) until 08:37Z; (2) any reason is accepted, with no inbox/<topic> answer, and a stopped cloud seat reads only its inbox, and only once re-fired; (3) beat_extras.sh emit_new writes an UNACTIONED line once, then dedupes it, so a stop left unacked after one emission is invisible: r11-pre-security-privacy-p2 (DX0) was emitted 08:37Z, answered in part at 06:24Z (grader first), grader #3721 merged 13:21Z, seat re-fired only 14:34Z after the owner ruling: 10.4 h stopped. A fourth cause feeds the habit: stale wip refs keep the line up after the seat handed off (23 of 48 stops in the replay), and the acks that stale lines need get reused on live ones.
Cost (replay, events + ledger + origin refs, 2026-11-16T15:40Z to 2026-11-18T15:45Z): 48 stops with a Question, 31 owed an orchestrator action; 19 answered on the inbox after a median 11.2 h (sum 258 h); 12 never answered there, median 26.3 h standing (upper bound: some were answered by a landed body or a fresh brief); 15 acked before any answer (22 acks), 6 acked twice or more. Named 11-18 cases: DX0 10.4 h, intake-r10-residue 8.1 h, #3708 2f074536 7.1 h, #3709 5.9 h and 5.7 h, #3711 1238eed1 9.5 h and still open, #3696 e38f82ae answered 04:17Z and not re-fired 10.6 h, #3715 0aedc9a9 3.2 h open: about 60 group-hours of stopped seats on one day. Rate about 15 stops a day. Countermeasure: built (one seat-hour), 8.8 s a pass, port est. 3-4 fixer hours plus one review; recurring cost is the inbox line already owed. Passes.
Prototype: r11/proto/blocked-stop-ack/blocked_stop_ack.py (--self-test, --replay, check). Per stop line: STALE-WIP (handoff/<topic> moved after the stop: archive the wip, an ack is no disposal), CROSS-COVER (an ack on another line's sha), ACK-NOT-ANSWER (a live ack with no inbox/<topic> commit after the stop), ESCALATE (a second ack on the same stop sha, no inbox commit between), UNANSWERED (past 30 min, no inbox commit), RESUME-OWED (answered over 1 h ago, no seat commit since). Re-prints every pass. Self-test 13/13 pass: fires on DX0 at 04:50Z UNANSWERED, 06:23:30Z ACK-NOT-ANSWER, 08:37Z and 13:30Z RESUME-OWED, quiet at 15:00Z after the re-fire; null controls quiet; an unknown stop sha is UNREADABLE, never quiet. Replay: fires at first emission on 44/48 stops. Live at 15:45Z: 6 findings on 8 stops (2 STALE-WIP, 1 UNANSWERED #3711, 1 RESUME-OWED #3696, the finder-r11-V3 ack pair). Shadow over 20 healthy boards is not possible (tick.txt is not archived); the replay stands in.
Fix, rungs in order: delete - the tick (or carry_fold) archives a handoff-wip ref once handoff/<topic> moves past its BLOCKED commit; self-repair - none possible for a question, which needs a ruling; narrow - owed_unactioned keys a blocked-stop on (topic, stop sha), so other lines' acks never cover it; refusal last - owed_unactioned refuses an OWED-ACK on a blocked-stop key unless an inbox/<topic> commit newer than the stop exists, and a second ack on an unchanged stop prints ESCALATE; and beat_extras.sh re-emits a standing UNACTIONED line at least hourly, not once. Mid-round the overlay runs beside the beat; the tracked change goes to round-end triage.

## P-R11-73 — budget_raise_gate --check-body measures the wrong head for a symbolic --head (2026-11-18)
measured_score() runs score.py --diff <mb> <head> inside a scratch worktree of the base, so `--head HEAD` resolves to the base's HEAD: on #3723 it reported dS -0.0012 WORSENS (main's own delta) against a head that scores +0.0000 NULL with a SHA. Fix: rev-parse --head in the caller's checkout before entering the worktree. Workaround: pass the full head SHA.
- P-R11-79 unowned-PR board line (prototype r11/proto/pr_owner_check.sh, wired in s9/wake.sh)
- P-R11-80 a self-caused non-required red leaves the merge with an owner (RCA of #3602's replay red; prototype r11/proto/nonreq-red-owner, report r11/local-reports/rca-replay-red.md)
- P-R11-82 a merge verdict at a red head never posts, so it cannot be carried (#3608)
