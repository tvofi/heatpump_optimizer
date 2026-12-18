# Proposal triage, round 11, round end, first pass (P801 to P816)

The once-a-round triage (`dev/governance/roles/proposal-triage.md`). ACCEPTs are built at round 12's
start; a final delta pass at round end rules only proposals added after this pass's inputs.

Sources:
- The 61 proposal files and the round-end list at 9c8b3a9c33 (`dispatch/r11-roundend-proposals`):
  59 single proposals, `PROPOSALS-tooling.txt` (one entry) and `R11-PROPOSALS.md` (the round's
  register, P-R11-01 to P-R11-82; P-R11-25 and P-R11-70 carry two texts each).
- Roster `handoff/audit-r11-roster` at 3b798d907a: R11-CLOSEOUT-CLEANUP carries 4 to 7 and 24
  (0-based), and every carry whose text names round-end or instrument triage.
- origin/main 88962284d8, read 2026-12-18T08:03Z. Every "on main" line below is a `git grep` or
  `git ls-files` at that commit.
- Earlier rulings: `r10-round-end.md` (P742 to P795), `r11-fold-in.md` (P796 to P800), the
  `s6-batch*.md` files. An id ruled there is not ruled again; one refused there is ruled again
  only on an instance dated after that ruling.

State of the bars at 88962284d8:
- Kill criterion (`defect-root-cause.md`): `python3 tools/audit/seat/loop_ledger.py` prints
  `k none (no countermeasure)` for weeks 2026-W48 to W51 and hotfix share 0 of 23, 1 of 105,
  5 of 61, 0 of 11 (at most 8%). Neither arm is met, so verdicts are not forced to LOG.
- `python3 tools/audit/machinery_ratchet.py --measure`: nonproduction_merges 412, target 406,
  merges_past_anchor 305. The count is over its target, so every ACCEPT below that adds a
  non-production merge is one this pass had to price; P809's fold of four sources into one group
  is that pricing.
- Changes this round per instrument, `git log --first-parent --since=2026-11-15 --format=%h
  origin/main -- <file> | wc -l`: merge_train.py 19, prepr.sh 19, orchestrator_tick.py 15,
  cloud_dispatch.py 13, bus.sh 12, body_push.sh 7, update_pr.sh 6, roster_edit.py 6, train.sh 5,
  beatd.py 5, open_pr.sh 4, app_push.sh 3. Each is past its third change, so card L5 allows
  only retire, simplify, redesign or leave for it, never a patch.
- `policy_lint.mjs --stats --since 2d1d24a48c` printed no friction histogram: the pull-request
  map could not be fetched (rate limit). L8's friction families are not an input to this pass;
  the delta pass reads them.

## P801: proposals main already answers

Verdict: REJECT

Source: P-R11-78, P-R11-ROSTER-EDIT-KIND, P-R11-CLOUD-ENV-ID, P-stale-cloud-env-id-20261119,
P-R11-84-env-matrix-timeout-margin, P-env-matrix-timeout-20261119, P-R11-REPLAY-TIMEOUT,
P-R11-replay-timeout-margin, P-R11-selftests-90min-main-job, P-R11-64, P-R11-codescan-wait-empty-steps,
P-R11-26, P-R11-75, P-R11-16, P-R11-36, P-R11-68, R11-CLOSEOUT-CLEANUP carry 5.

Instances (at 88962284d8):
- P-R11-78: `git grep -n roster_path -- tools/audit/seat/roster_queue.py` -> lines 98-102, the
  read-back resolves the roster through `roster_lib.roster_path`.
- ROSTER-EDIT-KIND: `git grep -n 'SET_FIELDS =' -- tools/audit/seat/roster_edit.py` -> line 490,
  `kind` in the tuple.
- CLOUD-ENV-ID, stale-cloud-env-id: `git grep -n environment_id -- tools/audit/seat/cloud_dispatch.py`
  -> the id comes from `--env-id`, the overlay or `HPO_CLOUD_ENV_ID` (line 1208); `git grep -n env_01
  -- tools/audit/seat/cloud_dispatch.py` -> nothing, so no constant id is rendered.
- P-R11-84, env-matrix-timeout: `.github/workflows/governance.yml` job `env-matrix:` (line 1858)
  has `timeout-minutes: 26` (line 1865), against the 10 both proposals measured at 9m46s to 10m17s.
- REPLAY-TIMEOUT, replay-timeout-margin: `.github/workflows/tests.yml` job `replay:` (line 1521)
  has `timeout-minutes: 104` (line 1530), against the 30 measured at 1157-1549 s; the proposed
  lane-wall check is `headroom_offenders` with `_REPLAY_CAP_LINE` in `tests/replay.py` (lines 764-778).
- selftests-90min, P-R11-64: `instrument-self-tests:` (governance.yml line 281) has
  `timeout-minutes: ${{ github.event_name == 'push' && 150 || 45 }}` (line 339), against the 90 and
  30 the two measured.
- codescan-wait-empty-steps: `carried_over` in `tools/ci/codescan_wait.py` (lines 108-120) counts a
  completed-success job carried over by `started_at < run_started`, which an earlier attempt's job
  with `steps: []` satisfies.
- P-R11-26, P-R11-75, P-R11-16: `git grep -n 'DESIGN-REVIEW OWED' -- tools/audit/seat/beat_jobs.py`
  -> line 224 lists `DESIGN-BUILD:`, `DESIGN OWED:` and `DESIGN-REVIEW OWED:`; the revise arm is not
  there and is P809.
- P-R11-36: the comms protocol is the owner-ruled addendum every cloud seat runs (`ADDENDUM.md` on
  `dispatch/comms-r11`, 2026-11-16).
- P-R11-68: every cloud fixer brief now routes discovery reads through subagents ("Discovery reads
  (search, list, read across files) go through Agent subagents"); this seat ran under it.
- Carry 5 (prepr receipt C1, C2): pull request 4035 merged 2026-12-03T07:56Z; `prepr_trailer` in
  `tools/audit/seat/body_push.sh` (line 197) reads the parent body tip (line 216) and writes
  `Prepr-absent: local=%s parent=%s` (line 219).
- Null control for the set: each line names the place the proposal's own text says the defect
  lives; a `git grep` for the proposed name that returned nothing is reported as open in P805 to
  P816, not here (base_fresh, nonreq, premint, carry_base_recheck, host-only, ciproxy in bus.sh).

Cost: nothing built.

Binding: the overlays these proposals name retire once the orchestrator's registry check reads
landed; re-filed only on an instance dated after 88962284d8.

## P802: the review-verdict carry deadlock, landed

Verdict: REJECT

Source: P-R11-03, P-R11-37, P-R11-52, P-R11-82, P-R11-C8-CARRY-HEAD.

Instances: five filings of one defect, `bus.sh confirm` grading card C8 at the verdict head where
`review_carry` answers CARRY: #3618 (2026-11-15), #3654, #3608 (2026-11-19, about 8 min), #3925
(about 8 min). C8-CARRY-HEAD names pull request 3936 as the fix; `gh api
repos/tvofi/heatpump_optimizer/pulls/3936` -> merged 2026-11-27T12:29Z, "Auto-carry of review
verdicts". No instance in the inputs is dated after that merge.

Cost: nothing built.

Binding: a re-filing needs an instance after 2026-11-27T12:29Z.

## P803: the figure-block base mismatch, already ruled

Verdict: REJECT

Source: P-R11-18, P-R11-25 (first text), P-R11-44, P-R11-61, P-R11-BODY-BASE-MISMATCH,
P-R11-figure-block-refusal, update-pr-recorded-base. P-R11-51 and P-R11-60 are P800's.

Instances: one defect in seven filings, dated 2026-11-16 to 2026-11-21 (#3638, #3651, #3654, #3657,
#3667, #3709, #3812; seat conflicts-3708-3739). P800 refused P-R11-51, P-R11-60 and
P-R11-UPDPR-FIGBASE as ruled fixed on 2026-12-02 under P-R11-98; no filing here is dated after
2026-12-02. `git log --since=2026-12-09 origin/main -- tools/audit/seat/update_pr.sh
tools/audit/seat/body_push.sh` prints nothing, so no later change reopened the seam.

Cost: nothing built.

Binding: P800's binding.

## P804: the prepr ancestry TTL on BSD find, already ruled

Verdict: REJECT

Source: prepr-find-mmin0, prepr-selftest-ancestry.

Instances: both from 2026-11-21 (566 or 567 passed, 4 failed). P800 refused
P-R11-PREPR-ANCESTRY-TTL0 and P-R11-PREPR-TTL0-FIND: `git grep -n 'file_age_s' -- tools/pr/prepr.sh`
-> line 1506 defines it and line 1538 compares the TTL in seconds; `-mmin` survives only in the
comment at line 1504.

Cost: nothing built.

Binding: P800's binding.

## P805: ref_privacy attribution reads any tool's trailer and session link

Verdict: ACCEPT, as a new round-12 group R12-INSTR-REF-PRIVACY-ATTRIB, size S, or a carry on the
round's live owner of `tools/audit/seat/ref_privacy.py` where one exists.

Source: P-R11-ATTRIB-ANY-TOOL.

Instances:
- `ATTRIBUTION` in `tools/audit/seat/ref_privacy.py` (lines 303-307) has four classes, each
  anchored on Claude: `claude\.ai/code/session_`, `Claude-Session:`, `Co-Authored-By: Claude`,
  `Generated (with|by) [Claude Code`.
- Run at 88962284d8 through the module's classifier: `Co-authored-by: Cursor
  <cursoragent@cursor.com>` -> no class; `cursor.com/agents/abc123` -> no class. Null control in
  the proposal: commit c4d5951818 is refused rc 3 `unnumbered-email`, so the guard runs and reads
  trailers.
- Uses: 6 commits and 2 pull-request bodies (#4146, #4170) scrubbed by hand, about 25 min.

Cost: one S group; one non-production merge; the classifier and its pair in `agreement.mjs`. The
standing cost is one regex class per guard call. The rule it enforces is the owner's "What the
repository may carry"; a miss puts a tool attribution on origin, which a scrub after the fact
does not remove from a fetched clone.

Binding: the classes widen to any `Co-authored-by:` trailer naming a tool account and any agent
session link, with both readers held to one answer by `agreement.mjs`; control: a human
co-author trailer with a numbered noreply address stays accepted.

## P806: openers and updaters run the prepr the owner ruled

Verdict: ACCEPT, under the owner's ruling (restated 2026-12-05) that prepr runs scoped only; as
the round-12 group R12-INSTR-PREPR-SIMPLIFY, size M, the simplify P797 ruled for `tools/pr/prepr.sh`.

Source: P-R11-01, P-R11-04, P-R11-43, P-R11-62, P-R11-opener-no-receipt,
P-R11-prepr-instrument-reds-3743, prepr-check-scopes-live.

Instances:
- `git grep -n PREPR_SKIP_CODE -- tools/audit/seat/open_pr.sh tools/audit/seat/update_pr.sh
  tools/audit/seat/cloud_relay.sh` -> nothing; the only hits are in `tools/pr/app_push.sh`
  (line 641 passes it through if set, line 1313 a test). The opener and the updater default to the
  code-step prepr the ruling forbids, and each seat sets the two variables by hand.
- About 1 h per opening at load 100-150 (P-R11-01); 38+ min on one opening (opener-no-receipt);
  65 min on one relay update (P-R11-62); three scoped runs of 2.5 to 3 h each refused on reds the
  branch did not cause (#3743).
- 192 of 329 opener logs ran no prepr when the fixer had (P-R11-43, its own count).
- check_scopes: `git grep -n check_scopes -- tools/pr/prepr.sh tools/pr/ci_predict.py tests/run.sh`
  -> nothing; one CI red (#3897, a seat at 4512 units over 4500) no local path could predict.

Cost: one M group, one non-production merge; files open_pr.sh, update_pr.sh, cloud_relay.sh and
prepr.sh's step list, each past its third change, so the group is a simplification and adds no
step but the check_scopes arm, which runs only when the diff touches a D5 or D6 ledger file.

Binding: the scoped run is the default; a full run takes an explicit opt-in naming its reason.
Control: an opener with no variables set runs exactly what `PREPR_SKIP_CODE=1
PREPR_SKIP_CLOSURES=1` runs today. The check_scopes arm is shown red on #3897's head f532e6f0e8 and
green on 6ec1a7e485.

## P807: a stress row is judged on the scoped gate that touches it, and no record sits in the noise

Verdict: ACCEPT, as the round-12 group R12-CI-STRESS-SCOPE, size S. A red on main skips the
machinery bar.

Source: P-R11-STRESS-SCOPE-AND-NOISE.

Instances:
- `tests/run.sh` lines 816-824 skip `tests/stress.py` when `HPO_CI_EVENT` is `pull_request` and
  `GATE_SCOPE` is not `full`, whatever the diff touches.
- `summer/1z/space/valve rss_attrib_mb` read 0.1, 0.0 and 0.4 on three CI jobs (139068952639,
  139717939394, 139744456641) against a 0.2 record and 0.3 threshold; main went red on the third and
  the hotfix `handoff/hotfix-main-fast314` (37ddb0181d) re-recorded it.

Cost: (a) the stress lane on a pull request only when its diff touches `tests/stress.py` or
`tests/stress_budgets.json`; (b) a static check over the budget rows, milliseconds, no probe.
One S group, one non-production merge. Capped files: `git grep -l -F tests/stress.py --
'*_budgets.json'` -> `tests/mutation_budgets.json`; the fixer prints its row before and after.

Binding: (a) as stated; (b) refuses a memory record under 1.0 MiB; control: a planted 0.2 MiB row
is refused, the current rows pass.

## P808: a pull-request-local ratchet row is judged by the pull request's own delta

Verdict: ACCEPT, as the round-12 group R12-RATCHET-LOCAL-ROWS, size M. It changes what CLAUDE.md
rule 2's ratchet reads for a row absent from the merge base, so it merges only on the owner's
approving review.

Source: P-R11-99 (RCA R11-RCA-MODEX).

Instances:
- #3735 (`module_excess_loc`): 6 carries of main's movement under the pull request's absolute
  record between 2026-11-19T05:51Z and 2026-11-21T23:03Z; 7 re-record commits, about 84 s each;
  7.2 pull-request hours red; 12 CI code runs at a mean 212 runner-minutes, about 42 runner-hours.
- 14 row introductions since 2026-10-01 across six tables (the RCA's count).
- `git grep -n -i 'own_delta\|pr.local' -- tests/structure.py` -> nothing.

Cost: one M group, one non-production merge; no extra measurement on a pull request with no
local row, at most two `measure()` runs per new merge base on one with a row. Capped files:
`git grep -l -F tests/structure.py -- '*_budgets.json'` -> `dev/governance/config/policy_budgets.json`;
the fixer prints its `policy_lint.mjs --budgets` row before and after. No other file a P805 to
P810 build names (ref_privacy.py, postmerge.py, beat_jobs.py, tests/run.sh, open_pr.sh,
update_pr.sh, cloud_relay.sh, bus.sh, merge_train.py) is named in a `*_budgets.json`.

Binding: for a row absent from the merge base, pass iff measure(HEAD) - measure(merge base) is
within the allowed delta. Control: #3735's run pair reads red under the absolute rule and green
under the delta; a planted growth in the pull request's own code stays red.

## P809: owed lines for a revised design, a non-required red and an unowned pull request

Verdict: ACCEPT, as one round-12 group R12-INSTR-OWED-LINES, size M: beat rows and one postmerge
step, no change to `orchestrator_tick.py` (15 changes this round).

Source: P-R11-DESIGN-REVISE-REFIRE, P-R11-DESIGN-VERDICT-CASE, P-R11-80-nonreq-red-owner,
P-R11-79-unowned-pr-line.

Instances:
- Revise with no re-fired designer, 2026-12-16: R11-OWNER-TWO-TANK-COUPLING-COP 2.5 h,
  R11-REPLAY-COST-CLASS-RULE 55 min, then its revise 2 80 min; 4.4 h of design lead time on three
  rounds in one day, found by an owner question. `beat_jobs.py` line 224 has no revise arm.
- Verdict file name: `bus.sh` line 13 pushes a design verdict as `verdict.md`, line 6 a review
  verdict as `VERDICT.md`; one design verdict missed (R11-OWNER-FEATURES-SPLIT a56172a4).
- Non-required red: #3602 merged with `tests / replay` red on six heads; main's slow job stayed
  red 43.0 h until #3725 merged at 2026-11-18T21:08Z. The prototype on 85 merged pull requests
  read OWED on #3602 and 0 false OWED, 0 UNREAD on the other 84; 2.3-4.4 s and about 4 core API
  calls a pull request. `git grep -n -i 'nonreq\|INHERITED' -- tools/audit/seat/postmerge.py` ->
  nothing.
- Unowned pull request: 7 open pull requests idle 2 to 8 h on 2026-11-18 (#3728, #3708, #3729,
  #3731, #3737, #3732, #3736); about 2 list calls an hour. `git grep -n PR-UNOWNED -- tools` ->
  nothing.

Cost: one M group, one non-production merge for four sources; standing about 4 API calls per merge
and 2 an hour. Every instance delayed a production group or left main red.

Binding: the design reader reads the verdict file case-insensitively and raises `DESIGNER OWED`
when no `dispatch/designer-<topic>` is newer than a revise verdict; the postmerge step marks each
non-required red OWNED, INHERITED or OWED and never greens by skipping; an open pull request with
no live holder is a board line. Each arm has a self-test row and an unreadable arm.

## P810: pre-review readiness and the cloud CI flow, one design

Verdict: ACCEPT, as the round-12 design group R12-DESIGN-REVIEW-READINESS (`designer.md`), size L,
never a patch: `bus.sh` (12 changes) and `merge_train.py` (19) are past their third change. The
owner approved flow cards FG-2 and FG-5 on 2026-11-26 and named the cloud CI and admin-merge flow
as the remedy for CI starvation on 2026-12-16.

Source: P-R11-FG2-PREMINT, P-R11-FG5-TRAINADD, P-R11-BUS-CIPROXY-MINT, P-R11-REVIEW-MINT-AT-PENDING,
P-R11-CIPROXY-BOT-PIN-MOVE, P-R11-CIPROXY-SELFTEST-DRIVER.

Instances:
- 9 of 22 review blocks in 24 h named a CI red or a conflict with main (2026-11-25/26); 4 delta
  reviews went to unchanged code.
- Train skip share 3 of 6 (batches 20261125-164932, 20261126-015821), each `recarry: main does not
  merge without a resolution`; the merge read takes 3.4-4.3 s.
- Review gate rc 3 held #4295, #4298, #4308, #4314 30 to 60 min on PENDING with a ciproxy PASS at
  the head (2026-12-16); #4295 and #4298 about 2 h head to reviewer (2026-12-17). Null control:
  #4301's ciproxy FAIL stays PENDING.
- Two ciproxy runs lost to a mutation-pin bot commit, about 1 h each (#4321, #4325, 2026-12-17);
  one ciproxy self-test leg ran by a hand driver, 57 of 83 steps red on environment causes.
- On main: `git grep -l -i premint -- tools` -> nothing; `git grep -n -i ciproxy --
  tools/audit/seat/bus.sh` -> nothing.

Cost: one design note, a design review, then one M or L fixer group; the design prices its own
merges. Its inputs are re-measured at round 12's start: the block share and the head-to-reviewer
median, since the four December instances fall under one starvation episode.

Binding: the design states one readiness verdict read by the review gate and the train, the CI
sources it accepts (GitHub checks, a ciproxy result at the exact head) and the bot commits a
result survives. P-R11-CIPROXY-SELFTEST-DRIVER's interim rule stays: only the gate leg of a
ciproxy result is read.

## P811: the update path's author check

Verdict: DEFER, to R12-INSTR-PREPR-SIMPLIFY (P806), which owns `update_pr.sh` next round.

Source: P-R11-update-pr-ff-author-20261209, dispatch-h-20261213 lesson 1.

Instances: `tools/audit/seat/update_pr.sh` line 147 still refuses a tip not authored by tvofi
(`author wrong`); `git log --since=2026-12-09 origin/main -- tools/audit/seat/update_pr.sh` prints
nothing. Two refusals on 2026-12-09 (#4190, #4189) and one shift note on 2026-12-13. The overlay
sets `merge.ff=false`; its uses are not counted.

Cost: unmeasured; the overlay carries it today.

Binding: what changes it: the count of update runs whose no-fast-forward path the overlay took
since 2026-12-09. Any count at or above one a week makes it an item of P806's group.

## P812: the Darwin self-test lane owes its gain

Verdict: DEFER

Source: P-R11-DARWIN-SELFTEST-REDS, P-R11-PREPR-SELFTEST-FLAKY, P-R11-TRAIN-SELFTEST-SPAWN-WAIT,
P-R11-OVERLAYS-ENV-CHECK, P-R11-11, P-R11-39.

Instances: twelve self-tests red only on the local Darwin run since 2026-12-08T17:10Z, re-raised
every 3 h; each named one ran green on Linux CI (#4296 123/123, #4298, #4295). `git grep -n -i
'host-only' -- tools/audit/seat` -> nothing. The other four are Darwin-only (BSD `date -d`,
`ps -E`, a 10 s spawn wait under load, a self-test arm differing on each of 3 runs).

Cost: a non-production lane stays only on a measured gain of at least 10% (card P2); no input
measures what the lane caught that Linux CI did not.

Binding: what changes it: the count, since P761 made the lane a beat row, of Darwin reds that
named a defect Linux CI then also read. Zero retires the lane at round 12's start and its four
patches with it; any other count rules host-only classification against that gain.

## P813: carry base re-check, and the merge-train bench run

Verdict: DEFER

Source: P-R11-CARRY-BASE-RECHECK; R11-CLOSEOUT-CLEANUP carry 24 (P-R11-CARRY24-TRAIN-BENCH).

Instances:
- One event, 2026-12-09: four groups cut whose only carry was closed at base, about 22 min each,
  and five closed carries moved into live groups; 36 live groups hold 148 pending carries; the
  prototype's shadow run read zero false candidates. `git grep -l -i carry_base_recheck -- tools`
  -> nothing.
- Carry 24: `merge_train.py green-at` (line 735) and `merge_throughput.py --bench-green` (line
  1665) are on main; the run reads only where the train log lives (ruling C9), which this seat
  is not.

Cost: unmeasured recurrence for the first; no result yet for the second.

Binding: the first is ACCEPTed by the delta pass if the prototype reads one CLOSED-CANDIDATE or
more a week over round 11's last week. Carry 24's output is pasted on the closeout pull request,
and the delta pass rules it.

## P814: single instances on instruments past their third change, left as they are

Verdict: REJECT, as "leave" by card L5.

Source and instances, each one event, none dated after its instrument's later merges:
- `merge_train.py`: P-R11-76 (#3723, 2026-11-18), P-R11-83 (2026-11-19; `READMIT_SAME_VERDICT`
  at line 1423 holds HOLDER, BRANCH_POLICY, PREFLIGHT_PARK and READMIT_ON_GREEN, and the
  rate-limited class re-runs as INFRA-RED at line 5288), P-R11-train-ci-wait (#3801, 2026-11-19),
  P-R11-05, P-R11-45. The train's carries merged as #4029 (2026-12-03) and #4073 (2026-12-04).
- `cloud_dispatch.py`: P-R11-81 (about 3 min a use), P-R11-09, P-R11-12, P-R11-35, P-R11-42,
  P-R11-54.
- `open_pr.sh`: P-R11-open-pr-reopen-diverged (about 25 min, #3813), P-R11-38.
- `body_push.sh`, `cloud_relay.sh`: P-R11-06, P-R11-08, P-R11-28, P-R11-30, P-R11-34, P-R11-53,
  P-R11-55; `bus.sh`: P-R11-69.
- `remerge_main.sh`: P-R11-25 (second text), P-R11-46, remerge-main-detached-worktree; and the
  priority sweep: P-R11-ci-priority-roster-path, P-R11-32, P-R11-57. `git ls-files` at
  88962284d8 finds only `tools/audit/seat/instruments/remerge_main.sh.md` and
  `cancel_superseded.py.md`, no script of either name; P-R11-57 records `priority_cancel` false.
- `tests/derive_closures.sh`: P-R11-DERIVE-CLOSURES-OUTDIR (#3902); the EXIT trap removes only a
  directory it made itself (`OUTDIR_MADE`, line 152), so `--out-dir` keeps a failing run's output.
- `ci_predict.py`: P-R11-PREDICTOR-LEDGERMERGE (one handoff, 2026-11-26).
- R11-CLOSEOUT-CLEANUP carry 4 (merge-train residue) is homed on R11-CARRY-MERGE-TRAIN-P3, and
  carries 6 and 7 were split by item on 2026-12-02 to R11-CARRY-PREDICT, R11-CARRY-TICK-OWED,
  R11-CARRY-BEAT-RECORD, R11-CARRY-MERGE-TRAIN, R11-RECUT-policy-budgets and R11-CARRY-LOOP-LEDGER,
  with carry 7 items 5 and 6 kept as a closeout carry; none is ruled here.

Cost: nothing built.

Binding: a re-filing needs an instance after 88962284d8, on the instrument's next redesign.

## P815: logged, not built

Verdict: LOG

Source and evidence:
- P-R11-77 (token cost): measurement only; the owner ruled its levers on 2026-11-18.
- P-R11-FREEZE-UNLISTED-MODULES: `MOD2SEAM.get(m, "surface")` at
  `dev/audit/harnesses/features_freeze.py` line 168; one instance (#3907), which the coordinator's
  ruling avoided.
- P-R11-SESSION-WAKE (71 min unreached), P-R11-CAPACITY-ACTIVE-PICK (overlay applied with a
  self-test), P-R11-D3-EMPTY-BOX-HARVEST (about 90 min once): out-of-tree orchestrator and audit
  hosting, no production merge blocked.
- P-R11-STAMP-HOLD-ABSORB: one stamp rerun, 30-60 min (#4269, 2026-12-13); `git grep -n
  stamp-hold -- tools/audit/seat/selftest_absorb.py .github/workflows` -> nothing.
- P-R11-ROSTER-ENQUEUE-COMMENT: 4 of 5 ops refused once, 6 min (2026-12-17); for R11-INSTR-ROSTER-GATE
  (P796) to read.
- dispatch-h-20261213 lessons 2 to 4 (a reused topic's stale body, `claims-for` after a stamp, a
  pacer exit 0): one instance each.
- P-R11-70 (first text, audit evidence counted as machinery; `RECORD_PREFIXES` at
  `tools/audit/machinery_ratchet.py` line 82 is `dev/programme/` only) and P-R11-70 (second text,
  stale plan phases).
- P-R11-21, P-R11-24 (reviewer model): model routing is the owner's.
- Audit-round instruments, for round 12's phase 12b (`dev/audit/README.md`): P-R11-22, P-R11-23,
  P-R11-31, P-R11-33, P-R11-47, P-R11-58, P-R11-59, P-R11-66.
- Every other id of `R11-PROPOSALS.md` not named in P801 to P816 (P-R11-02, -07, -10, -13 to -15,
  -17, -19, -27 retracted, -29, -40, -41, -48, -49, -50, -56, -63, -67, -73): dated 2026-11-15 to
  2026-11-18, before the 2026-12-02 recut; P800 already refused P-R11-GH-BUDGET, the landed half of
  P-R11-48.

Cost: nothing built.

Binding: a LOG is re-read by the next round-end triage with any new instance.

## P816: countermeasures on their own route

Verdict: LOG, not triaged: a required countermeasure keeps its route (decision 0015).

Source: P-R11-72 and P-R11-74 (RCA R11-RCA-PLAN-OBJECTIVE-MISSING), P-R11-CLASS-OPEN-RECUR,
P-R11-20, P-R11-65, P-R11-71.

Instances:
- P-R11-74 was ordered for immediate build by the owner on 2026-11-18 as `fix/r11-base-fresh`;
  `git ls-files | grep -i base_fresh` and `git log origin/main -i --grep=base-fresh` print nothing
  at 88962284d8. Null control: `git ls-files | grep -i loop_ledger` prints its two files.
- Class-open: 5 of 7 review blocks (71%) against a 30% bar at 2026-12-18T06:12Z, after the
  countermeasure merged as #4255 on 2026-12-13; earlier 6 of 19 (32%, P-R11-20).

Cost: nothing here.

Binding: the orchestrator confirms where the base-freshness check landed or re-issues it on the
root-cause route; the class-open recurrence and the harness-class share go to the round-end
family RCA (L8), which names the state (a) to (d) and strengthens the check or records a refusal
with numbers.
