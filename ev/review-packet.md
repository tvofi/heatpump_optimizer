# Review packet #4344
head: 53f92a2280653d393d994bda81f21808ef3d0fd1
base: 82fd691f54742ebb498b9e79363e1ec14a6a2eda

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=155851060482 success
arch-score / arch-score id=155859227156 success
budget-raise-gate / budget-raise-gate id=155859227278 success
cancel-superseded id=155859263440 success
codeql id=155859227159 skipped
codeql / Analyze (actions) id=155850956623 success
codeql / Analyze (javascript-typescript) id=155850956618 success
codeql / Analyze (python) id=155850956546 success
gate id=155859226597 success
governance id=155859267259 skipped
governance / env-matrix id=155850956702 success
governance / instrument-self-tests id=155850956693 success
governance / policy-docs id=155850956695 success
governance / record id=155850958562 skipped
governance / wave-script id=155850956719 success
hassfest id=155859276189 skipped
hassfest / hassfest id=155850956564 success
kernel-points id=155859227191 skipped
pr-contract id=155859228309 skipped
pr-contract / pr-contract id=155857953067 success
prelude id=155859226578 success
sweep-self id=155859722992 skipped
tests id=155859227053 skipped
tests / arch-instrument id=155851571754 success
tests / briefs id=155850956723 success
tests / browser id=155851571760 success
tests / ci-ratchet id=155853691682 skipped
tests / claims-autofix id=155853691001 skipped
tests / closure-scope id=155850956653 success
tests / closures id=155851571813 success
tests / closures-autofix id=155853320154 skipped
tests / coverage id=155851571794 success
tests / coverage-ratchet id=155852067989 success
tests / fast (3.14, 1/2) id=155851571776 success
tests / fast (3.14, 2/2) id=155851571797 success
tests / graders-head-copy id=155852068042 success
tests / lane-proofs id=155853689308 success
tests / mutation id=155850956642 success
tests / mutation-autofix id=155851544511 skipped
tests / mutation-pins id=155851544380 skipped
tests / nightly-ha id=155851573778 skipped
tests / nightly-status id=155850956662 failure
tests / replay id=155851572979 skipped
tests / typing id=155851571783 success
validate id=155859227161 skipped
validate / validate-hacs id=155850956576 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4344's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 59352a8d: dismissed:both DEFERs name what changes them
NOTE body item 8201502e: dismissed:logged as P824's instance for the next round-end triage
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/machinery_ratchet.py --measure
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  ok         python3 tools/audit/seat/loop_ledger.py
             `tools/audit/seat/loop_ledger.py` is in the tree at this head
  unverified git log --first-parent --since=2026-11-15 --format=%h origin/main -- <file> | wc -l
             `git log` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs
             gh api: every long flag accepted
  unverified git show --stat bc53152a0b
             `git show` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         gh pr list --state merged --search "merged:>=2026-12-18T12:13:00Z"
             gh pr list: every long flag accepted
  ok         python3 tools/audit/machinery_ratchet.py --check --base 860a9d61df78701ebde772114c5f5c7422fe9d86 --head 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2 --pr 4344
             `tools/audit/machinery_ratchet.py` is in the tree at this head

FIGURES: 5 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (no verdict on verdict/<pr> or a probe/rev-<pr>-* ref names the reviewed head 8bbcf1534368b937e77f6fddb27e7c8e2f2755dc, so there is no finding to confirm resolved)

## Three-dot diff
diff --git a/dev/programme/delivery/4344.md b/dev/programme/delivery/4344.md
new file mode 100644
index 0000000000..4dab5a0091
--- /dev/null
+++ b/dev/programme/delivery/4344.md
@@ -0,0 +1 @@
+- [#4344](https://github.com/tvofi/heatpump_optimizer/pull/4344) — **open**, triage: round 11 round-end proposal triage, first pass (P801 to P816) and delta pass (P817 to P834) (R11-ROUNDEND-PROPOSAL-TRIAGE)
diff --git a/dev/programme/triage/r11-roundend.md b/dev/programme/triage/r11-roundend.md
new file mode 100644
index 0000000000..e2a2bde659
--- /dev/null
+++ b/dev/programme/triage/r11-roundend.md
@@ -0,0 +1,1190 @@
+# Proposal triage, round 11, round end, first pass (P801 to P816)
+
+The once-a-round triage (`dev/governance/roles/proposal-triage.md`). ACCEPTs are built at round 12's
+start; the delta pass (P817 to P834) and the final delta pass (P835 to P848) rule only proposals added
+after the inputs before them.
+
+Sources:
+- The 61 proposal files and the round-end list at 9c8b3a9c33 (`dispatch/r11-roundend-proposals`):
+  59 single proposals, `PROPOSALS-tooling.txt` (one entry) and `R11-PROPOSALS.md` (the round's
+  register, P-R11-01 to P-R11-82; P-R11-25 and P-R11-70 carry two texts each).
+- Roster `handoff/audit-r11-roster` at 3b798d907a: R11-CLOSEOUT-CLEANUP carries 4 to 7 and 24
+  (0-based), and every carry whose text names round-end or instrument triage.
+- origin/main 88962284d8, read 2026-12-18T08:03Z. Every "on main" line below is a `git grep` or
+  `git ls-files` at that commit.
+- Earlier rulings: `r10-round-end.md` (P742 to P795), `r11-fold-in.md` (P796 to P800), the
+  `s6-batch*.md` files. An id ruled there is not ruled again; one refused there is ruled again
+  only on an instance dated after that ruling.
+
+State of the bars at 88962284d8:
+- Kill criterion (`defect-root-cause.md`): `python3 tools/audit/seat/loop_ledger.py` prints
+  `k none (no countermeasure)` for weeks 2026-W48 to W51 and hotfix share 0 of 23, 1 of 105,
+  5 of 61, 0 of 11 (at most 8%). Neither arm is met, so verdicts are not forced to LOG.
+- `python3 tools/audit/machinery_ratchet.py --measure`: nonproduction_merges 412, target 406,
+  merges_past_anchor 305. The count is over its target, so every ACCEPT below that adds a
+  non-production merge is one this pass had to price; P809's fold of four sources into one group
+  is that pricing.
+- Changes this round per instrument, `git log --first-parent --since=2026-11-15 --format=%h
+  origin/main -- <file> | wc -l`: merge_train.py 19, prepr.sh 19, orchestrator_tick.py 15,
+  cloud_dispatch.py 13, bus.sh 12, body_push.sh 7, update_pr.sh 6, roster_edit.py 6, train.sh 5,
+  beatd.py 5, open_pr.sh 4, app_push.sh 3. Each is past its third change, so card L5 allows
+  only retire, simplify, redesign or leave for it, never a patch.
+- `policy_lint.mjs --stats --since 2d1d24a48c` printed no friction histogram: the pull-request
+  map could not be fetched (rate limit). L8's friction families are not an input to this pass;
+  the delta pass reads them.
+
+## P801: proposals main already answers
+
+Verdict: REJECT
+
+Source: P-R11-78, P-R11-ROSTER-EDIT-KIND, P-R11-CLOUD-ENV-ID, P-stale-cloud-env-id-20261119,
+P-R11-84-env-matrix-timeout-margin, P-env-matrix-timeout-20261119, P-R11-REPLAY-TIMEOUT,
+P-R11-replay-timeout-margin, P-R11-selftests-90min-main-job, P-R11-64, P-R11-codescan-wait-empty-steps,
+P-R11-26, P-R11-75, P-R11-16, P-R11-36, P-R11-68, R11-CLOSEOUT-CLEANUP carry 5.
+
+Instances (at 88962284d8):
+- P-R11-78: `git grep -n roster_path -- tools/audit/seat/roster_queue.py` -> lines 98-102, the
+  read-back resolves the roster through `roster_lib.roster_path`.
+- ROSTER-EDIT-KIND: `git grep -n 'SET_FIELDS =' -- tools/audit/seat/roster_edit.py` -> line 490,
+  `kind` in the tuple.
+- CLOUD-ENV-ID, stale-cloud-env-id: `git grep -n environment_id -- tools/audit/seat/cloud_dispatch.py`
+  -> the id comes from `--env-id`, the overlay or `HPO_CLOUD_ENV_ID` (line 1208); `git grep -n env_01
+  -- tools/audit/seat/cloud_dispatch.py` -> nothing, so no constant id is rendered.
+- P-R11-84, env-matrix-timeout: `.github/workflows/governance.yml` job `env-matrix:` (line 1858)
+  has `timeout-minutes: 26` (line 1865), against the 10 both proposals measured at 9m46s to 10m17s.
+- REPLAY-TIMEOUT, replay-timeout-margin: `.github/workflows/tests.yml` job `replay:` (line 1521)
+  has `timeout-minutes: 104` (line 1530), against the 30 measured at 1157-1549 s; the proposed
+  lane-wall check is `headroom_offenders` with `_REPLAY_CAP_LINE` in `tests/replay.py` (lines 764-778).
+- selftests-90min, P-R11-64: `instrument-self-tests:` (governance.yml line 281) has
+  `timeout-minutes: ${{ github.event_name == 'push' && 150 || 45 }}` (line 339), against the 90 and
+  30 the two measured.
+- codescan-wait-empty-steps: `carried_over` in `tools/ci/codescan_wait.py` (lines 108-120) counts a
+  completed-success job carried over by `started_at < run_started`, which an earlier attempt's job
+  with `steps: []` satisfies.
+- P-R11-26, P-R11-75, P-R11-16: `git grep -n 'DESIGN-REVIEW OWED' -- tools/audit/seat/beat_jobs.py`
+  -> line 224 lists `DESIGN-BUILD:`, `DESIGN OWED:` and `DESIGN-REVIEW OWED:`; the revise arm is not
+  there and is P809.
+- P-R11-36: the comms protocol is the owner-ruled addendum every cloud seat runs (`ADDENDUM.md` on
+  `dispatch/comms-r11`, 2026-11-16).
+- P-R11-68: every cloud fixer brief now routes discovery reads through subagents ("Discovery reads
+  (search, list, read across files) go through Agent subagents"); this seat ran under it.
+- Carry 5 (prepr receipt C1, C2): pull request 4035 merged 2026-12-03T07:56Z; `prepr_trailer` in
+  `tools/audit/seat/body_push.sh` (line 197) reads the parent body tip (line 216) and writes
+  `Prepr-absent: local=%s parent=%s` (line 219).
+- Null control for the set: each line names the place the proposal's own text says the defect
+  lives; a `git grep` for the proposed name that returned nothing is reported as open in P805 to
+  P816, not here (base_fresh, nonreq, premint, carry_base_recheck, host-only, ciproxy in bus.sh).
+
+Cost: nothing built.
+
+Binding: the overlays these proposals name retire once the orchestrator's registry check reads
+landed; re-filed only on an instance dated after 88962284d8.
+
+## P802: the review-verdict carry deadlock, landed
+
+Verdict: REJECT
+
+Source: P-R11-03, P-R11-37, P-R11-52, P-R11-82, P-R11-C8-CARRY-HEAD.
+
+Instances: five filings of one defect, `bus.sh confirm` grading card C8 at the verdict head where
+`review_carry` answers CARRY: #3618 (2026-11-15), #3654, #3608 (2026-11-19, about 8 min), #3925
+(about 8 min). C8-CARRY-HEAD names pull request 3936 as the fix; `gh api
+repos/tvofi/heatpump_optimizer/pulls/3936` -> merged 2026-11-27T12:29Z, "Auto-carry of review
+verdicts". No instance in the inputs is dated after that merge.
+
+Cost: nothing built.
+
+Binding: a re-filing needs an instance after 2026-11-27T12:29Z.
+
+## P803: the figure-block base mismatch, already ruled
+
+Verdict: REJECT
+
+Source: P-R11-18, P-R11-25 (first text), P-R11-44, P-R11-61, P-R11-BODY-BASE-MISMATCH,
+P-R11-figure-block-refusal, update-pr-recorded-base. P-R11-51 and P-R11-60 are P800's.
+
+Instances: one defect in seven filings, dated 2026-11-16 to 2026-11-21 (#3638, #3651, #3654, #3657,
+#3667, #3709, #3812; seat conflicts-3708-3739). P800 refused P-R11-51, P-R11-60 and
+P-R11-UPDPR-FIGBASE as ruled fixed on 2026-12-02 under P-R11-98; no filing here is dated after
+2026-12-02. `git log --since=2026-12-09 origin/main -- tools/audit/seat/update_pr.sh
+tools/audit/seat/body_push.sh` prints nothing, so no later change reopened the seam.
+
+Cost: nothing built.
+
+Binding: P800's binding.
+
+## P804: the prepr ancestry TTL on BSD find, already ruled
+
+Verdict: REJECT
+
+Source: prepr-find-mmin0, prepr-selftest-ancestry.
+
+Instances: both from 2026-11-21 (566 or 567 passed, 4 failed). P800 refused
+P-R11-PREPR-ANCESTRY-TTL0 and P-R11-PREPR-TTL0-FIND: `git grep -n 'file_age_s' -- tools/pr/prepr.sh`
+-> line 1506 defines it and line 1538 compares the TTL in seconds; `-mmin` survives only in the
+comment at line 1504.
+
+Cost: nothing built.
+
+Binding: P800's binding.
+
+## P805: ref_privacy attribution reads any tool's trailer and session link
+
+Verdict: ACCEPT, as a new round-12 group R12-INSTR-REF-PRIVACY-ATTRIB, size S, or a carry on the
+round's live owner of `tools/audit/seat/ref_privacy.py` where one exists.
+
+Source: P-R11-ATTRIB-ANY-TOOL.
+
+Instances:
+- `ATTRIBUTION` in `tools/audit/seat/ref_privacy.py` (lines 303-307) has four classes, each
+  anchored on Claude: `claude\.ai/code/session_`, `Claude-Session:`, `Co-Authored-By: Claude`,
+  `Generated (with|by) [Claude Code`.
+- Run at 88962284d8 through the module's classifier: `Co-authored-by: Cursor
+  <cursoragent@cursor.com>` -> no class; `cursor.com/agents/abc123` -> no class. Null control in
+  the proposal: commit c4d5951818 is refused rc 3 `unnumbered-email`, so the guard runs and reads
+  trailers.
+- Uses: 6 commits and 2 pull-request bodies (#4146, #4170) scrubbed by hand, about 25 min.
+
+Cost: one S group; one non-production merge; the classifier and its pair in `agreement.mjs`. The
+standing cost is one regex class per guard call. The rule it enforces is the owner's "What the
+repository may carry"; a miss puts a tool attribution on origin, which a scrub after the fact
+does not remove from a fetched clone.
+
+Binding: the classes widen to any `Co-authored-by:` trailer naming a tool account and any agent
+session link, with both readers held to one answer by `agreement.mjs`; control: a human
+co-author trailer with a numbered noreply address stays accepted.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P806: openers and updaters run the prepr the owner ruled
+
+Verdict: ACCEPT, under the owner's ruling (restated 2026-12-05) that prepr runs scoped only; as
+the round-12 group R12-INSTR-PREPR-SIMPLIFY, size M, the simplify P797 ruled for `tools/pr/prepr.sh`.
+
+Source: P-R11-01, P-R11-04, P-R11-43, P-R11-62, P-R11-opener-no-receipt,
+P-R11-prepr-instrument-reds-3743, prepr-check-scopes-live.
+
+Instances:
+- `git grep -n PREPR_SKIP_CODE -- tools/audit/seat/open_pr.sh tools/audit/seat/update_pr.sh
+  tools/audit/seat/cloud_relay.sh` -> nothing; the only hits are in `tools/pr/app_push.sh`
+  (line 641 passes it through if set, line 1313 a test). The opener and the updater default to the
+  code-step prepr the ruling forbids, and each seat sets the two variables by hand.
+- About 1 h per opening at load 100-150 (P-R11-01); 38+ min on one opening (opener-no-receipt);
+  65 min on one relay update (P-R11-62); three scoped runs of 2.5 to 3 h each refused on reds the
+  branch did not cause (#3743).
+- 192 of 329 opener logs ran no prepr when the fixer had (P-R11-43, its own count).
+- check_scopes: `git grep -n check_scopes -- tools/pr/prepr.sh tools/pr/ci_predict.py tests/run.sh`
+  -> nothing; one CI red (#3897, a seat at 4512 units over 4500) no local path could predict.
+
+Cost: one M group, one non-production merge; files open_pr.sh, update_pr.sh, cloud_relay.sh and
+prepr.sh's step list, each past its third change, so the group is a simplification and adds no
+step but the check_scopes arm, which runs only when the diff touches a D5 or D6 ledger file.
+
+Binding: the scoped run is the default; a full run takes an explicit opt-in naming its reason.
+Control: an opener with no variables set runs exactly what `PREPR_SKIP_CODE=1
+PREPR_SKIP_CLOSURES=1` runs today. The check_scopes arm is shown red on #3897's head f532e6f0e8 and
+green on 6ec1a7e485.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P807: a stress row is judged on the scoped gate that touches it, and no record sits in the noise
+
+Verdict: ACCEPT, as the round-12 group R12-CI-STRESS-SCOPE, size S. A red on main skips the
+machinery bar.
+
+Source: P-R11-STRESS-SCOPE-AND-NOISE.
+
+Instances:
+- `tests/run.sh` lines 816-824 skip `tests/stress.py` when `HPO_CI_EVENT` is `pull_request` and
+  `GATE_SCOPE` is not `full`, whatever the diff touches.
+- `summer/1z/space/valve rss_attrib_mb` read 0.1, 0.0 and 0.4 on three CI jobs (139068952639,
+  139717939394, 139744456641) against a 0.2 record and 0.3 threshold; main went red on the third and
+  the hotfix `handoff/hotfix-main-fast314` (37ddb0181d) re-recorded it.
+
+Cost: (a) the stress lane on a pull request only when its diff touches `tests/stress.py` or
+`tests/stress_budgets.json`; (b) a static check over the budget rows, milliseconds, no probe.
+One S group, one non-production merge. Capped files: `git grep -l -F tests/stress.py --
+'*_budgets.json'` -> `tests/mutation_budgets.json`; the fixer prints its row before and after.
+
+Binding: (a) as stated; (b) refuses a memory record under 1.0 MiB; control: a planted 0.2 MiB row
+is refused, the current rows pass.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P808: a pull-request-local ratchet row is judged by the pull request's own delta
+
+Verdict: ACCEPT, as the round-12 group R12-RATCHET-LOCAL-ROWS, size M. It changes what CLAUDE.md
+rule 2's ratchet reads for a row absent from the merge base, so it merges only on the owner's
+approving review.
+
+Source: P-R11-99 (RCA R11-RCA-MODEX).
+
+Instances:
+- #3735 (`module_excess_loc`): 6 carries of main's movement under the pull request's absolute
+  record between 2026-11-19T05:51Z and 2026-11-21T23:03Z; 7 re-record commits, about 84 s each;
+  7.2 pull-request hours red; 12 CI code runs at a mean 212 runner-minutes, about 42 runner-hours.
+- 14 row introductions since 2026-10-01 across six tables (the RCA's count).
+- `git grep -n -i 'own_delta\|pr.local' -- tests/structure.py` -> nothing.
+
+Cost: one M group, one non-production merge; no extra measurement on a pull request with no
+local row, at most two `measure()` runs per new merge base on one with a row. Capped files:
+`git grep -l -F tests/structure.py -- '*_budgets.json'` -> `dev/governance/config/policy_budgets.json`;
+the fixer prints its `policy_lint.mjs --budgets` row before and after. No other file a P805 to
+P810 build names (ref_privacy.py, postmerge.py, beat_jobs.py, tests/run.sh, open_pr.sh,
+update_pr.sh, cloud_relay.sh, bus.sh, merge_train.py) is named in a `*_budgets.json`.
+
+Binding: for a row absent from the merge base, pass iff measure(HEAD) - measure(merge base) is
+within the allowed delta. Control: #3735's run pair reads red under the absolute rule and green
+under the delta; a planted growth in the pull request's own code stays red.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P809: owed lines for a revised design, a non-required red and an unowned pull request
+
+Verdict: ACCEPT, as one round-12 group R12-INSTR-OWED-LINES, size M: beat rows and one postmerge
+step, no change to `orchestrator_tick.py` (15 changes this round).
+
+Source: P-R11-DESIGN-REVISE-REFIRE, P-R11-DESIGN-VERDICT-CASE, P-R11-80-nonreq-red-owner,
+P-R11-79-unowned-pr-line.
+
+Instances:
+- Revise with no re-fired designer, 2026-12-16: R11-OWNER-TWO-TANK-COUPLING-COP 2.5 h,
+  R11-REPLAY-COST-CLASS-RULE 55 min, then its revise 2 80 min; 4.4 h of design lead time on three
+  rounds in one day, found by an owner question. `beat_jobs.py` line 224 has no revise arm.
+- Verdict file name: `bus.sh` line 13 pushes a design verdict as `verdict.md`, line 6 a review
+  verdict as `VERDICT.md`; one design verdict missed (R11-OWNER-FEATURES-SPLIT a56172a4).
+- Non-required red: #3602 merged with `tests / replay` red on six heads; main's slow job stayed
+  red 43.0 h until #3725 merged at 2026-11-18T21:08Z. The prototype on 85 merged pull requests
+  read OWED on #3602 and 0 false OWED, 0 UNREAD on the other 84; 2.3-4.4 s and about 4 core API
+  calls a pull request. `git grep -n -i 'nonreq\|INHERITED' -- tools/audit/seat/postmerge.py` ->
+  nothing.
+- Unowned pull request: 7 open pull requests idle 2 to 8 h on 2026-11-18 (#3728, #3708, #3729,
+  #3731, #3737, #3732, #3736); about 2 list calls an hour. `git grep -n PR-UNOWNED -- tools` ->
+  nothing.
+
+Cost: one M group, one non-production merge for four sources; standing about 4 API calls per merge
+and 2 an hour. Every instance delayed a production group or left main red.
+
+Binding: the design reader reads the verdict file case-insensitively and raises `DESIGNER OWED`
+when no `dispatch/designer-<topic>` is newer than a revise verdict; the postmerge step marks each
+non-required red OWNED, INHERITED or OWED and never greens by skipping; an open pull request with
+no live holder is a board line. Each arm has a self-test row and an unreadable arm.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P810: pre-review readiness and the cloud CI flow, one design
+
+Verdict: ACCEPT, as the round-12 design group R12-DESIGN-REVIEW-READINESS (`designer.md`), size L,
+never a patch: `bus.sh` (12 changes) and `merge_train.py` (19) are past their third change. The
+owner approved flow cards FG-2 and FG-5 on 2026-11-26 and named the cloud CI and admin-merge flow
+as the remedy for CI starvation on 2026-12-16.
+
+Source: P-R11-FG2-PREMINT, P-R11-FG5-TRAINADD, P-R11-BUS-CIPROXY-MINT, P-R11-REVIEW-MINT-AT-PENDING,
+P-R11-CIPROXY-BOT-PIN-MOVE, P-R11-CIPROXY-SELFTEST-DRIVER.
+
+Instances:
+- 9 of 22 review blocks in 24 h named a CI red or a conflict with main (2026-11-25/26); 4 delta
+  reviews went to unchanged code.
+- Train skip share 3 of 6 (batches 20261125-164932, 20261126-015821), each `recarry: main does not
+  merge without a resolution`; the merge read takes 3.4-4.3 s.
+- Review gate rc 3 held #4295, #4298, #4308, #4314 30 to 60 min on PENDING with a ciproxy PASS at
+  the head (2026-12-16); #4295 and #4298 about 2 h head to reviewer (2026-12-17). Null control:
+  #4301's ciproxy FAIL stays PENDING.
+- Two ciproxy runs lost to a mutation-pin bot commit, about 1 h each (#4321, #4325, 2026-12-17);
+  one ciproxy self-test leg ran by a hand driver, 57 of 83 steps red on environment causes.
+- On main: `git grep -l -i premint -- tools` -> nothing; `git grep -n -i ciproxy --
+  tools/audit/seat/bus.sh` -> nothing.
+
+Cost: one design note, a design review, then one M or L fixer group; the design prices its own
+merges. Its inputs are re-measured at round 12's start: the block share and the head-to-reviewer
+median, since the four December instances fall under one starvation episode.
+
+Binding: the design states one readiness verdict read by the review gate and the train, the CI
+sources it accepts (GitHub checks, a ciproxy result at the exact head) and the bot commits a
+result survives. P-R11-CIPROXY-SELFTEST-DRIVER's interim rule stays: only the gate leg of a
+ciproxy result is read.
+
+Finder gate: `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders do
+not wait for this group; ROSTER-EDITS sets it when the group is appended.
+
+## P811: the update path's author check
+
+Verdict: DEFER, to R12-INSTR-PREPR-SIMPLIFY (P806), which owns `update_pr.sh` next round.
+
+Source: P-R11-update-pr-ff-author-20261209, dispatch-h-20261213 lesson 1.
+
+Instances: `tools/audit/seat/update_pr.sh` line 147 still refuses a tip not authored by tvofi
+(`author wrong`); `git log --since=2026-12-09 origin/main -- tools/audit/seat/update_pr.sh` prints
+nothing. Two refusals on 2026-12-09 (#4190, #4189) and one shift note on 2026-12-13. The overlay
+sets `merge.ff=false`; its uses are not counted.
+
+Cost: unmeasured; the overlay carries it today.
+
+Binding: what changes it: the count of update runs whose no-fast-forward path the overlay took
+since 2026-12-09. Any count at or above one a week makes it an item of P806's group.
+
+## P812: the Darwin self-test lane owes its gain
+
+Verdict: DEFER
+
+Source: P-R11-DARWIN-SELFTEST-REDS, P-R11-PREPR-SELFTEST-FLAKY, P-R11-TRAIN-SELFTEST-SPAWN-WAIT,
+P-R11-OVERLAYS-ENV-CHECK, P-R11-11, P-R11-39.
+
+Instances: twelve self-tests red only on the local Darwin run since 2026-12-08T17:10Z, re-raised
+every 3 h; each named one ran green on Linux CI (#4296 123/123, #4298, #4295). `git grep -n -i
+'host-only' -- tools/audit/seat` -> nothing. The other four are Darwin-only (BSD `date -d`,
+`ps -E`, a 10 s spawn wait under load, a self-test arm differing on each of 3 runs).
+
+Cost: a non-production lane stays only on a measured gain of at least 10% (card P2); no input
+measures what the lane caught that Linux CI did not.
+
+Binding: what changes it: the count, since P761 made the lane a beat row, of Darwin reds that
+named a defect Linux CI then also read. Zero retires the lane at round 12's start and its four
+patches with it; any other count rules host-only classification against that gain.
+
+## P813: carry base re-check, and the merge-train bench run
+
+Verdict: DEFER
+
+Source: P-R11-CARRY-BASE-RECHECK; R11-CLOSEOUT-CLEANUP carry 24 (P-R11-CARRY24-TRAIN-BENCH).
+
+Instances:
+- One event, 2026-12-09: four groups cut whose only carry was closed at base, about 22 min each,
+  and five closed carries moved into live groups; 36 live groups hold 148 pending carries; the
+  prototype's shadow run read zero false candidates. `git grep -l -i carry_base_recheck -- tools`
+  -> nothing.
+- Carry 24: `merge_train.py green-at` (line 735) and `merge_throughput.py --bench-green` (line
+  1665) are on main; the run reads only where the train log lives (ruling C9), which this seat
+  is not.
+
+Cost: unmeasured recurrence for the first; no result yet for the second.
+
+Binding: the first is ACCEPTed by the delta pass if the prototype reads one CLOSED-CANDIDATE or
+more a week over round 11's last week. Carry 24's output is pasted on the closeout pull request,
+and the delta pass rules it.
+
+## P814: single instances on instruments past their third change, left as they are
+
+Verdict: REJECT, as "leave" by card L5.
+
+Source and instances, each one event, none dated after its instrument's later merges:
+- `merge_train.py`: P-R11-76 (#3723, 2026-11-18), P-R11-83 (2026-11-19; `READMIT_SAME_VERDICT`
+  at line 1423 holds HOLDER, BRANCH_POLICY, PREFLIGHT_PARK and READMIT_ON_GREEN, and the
+  rate-limited class re-runs as INFRA-RED at line 5288), P-R11-train-ci-wait (#3801, 2026-11-19),
+  P-R11-05, P-R11-45. The train's carries merged as #4029 (2026-12-03) and #4073 (2026-12-04).
+- `cloud_dispatch.py`: P-R11-81 (about 3 min a use), P-R11-09, P-R11-12, P-R11-35, P-R11-42,
+  P-R11-54.
+- `open_pr.sh`: P-R11-open-pr-reopen-diverged (about 25 min, #3813), P-R11-38.
+- `body_push.sh`, `cloud_relay.sh`: P-R11-06, P-R11-08, P-R11-28, P-R11-30, P-R11-34, P-R11-53,
+  P-R11-55; `bus.sh`: P-R11-69.
+- `remerge_main.sh`: P-R11-25 (second text), P-R11-46, remerge-main-detached-worktree; and the
+  priority sweep: P-R11-ci-priority-roster-path, P-R11-32, P-R11-57. `git ls-files` at
+  88962284d8 finds only `tools/audit/seat/instruments/remerge_main.sh.md` and
+  `cancel_superseded.py.md`, no script of either name; P-R11-57 records `priority_cancel` false.
+- `tests/derive_closures.sh`: P-R11-DERIVE-CLOSURES-OUTDIR (#3902); the EXIT trap removes only a
+  directory it made itself (`OUTDIR_MADE`, line 152), so `--out-dir` keeps a failing run's output.
+- `ci_predict.py`: P-R11-PREDICTOR-LEDGERMERGE (one handoff, 2026-11-26).
+- R11-CLOSEOUT-CLEANUP carry 4 (merge-train residue) is homed on R11-CARRY-MERGE-TRAIN-P3, and
+  carries 6 and 7 were split by item on 2026-12-02 to R11-CARRY-PREDICT, R11-CARRY-TICK-OWED,
+  R11-CARRY-BEAT-RECORD, R11-CARRY-MERGE-TRAIN, R11-RECUT-policy-budgets and R11-CARRY-LOOP-LEDGER,
+  with carry 7 items 5 and 6 kept as a closeout carry; none is ruled here.
+
+Cost: nothing built.
+
+Binding: a re-filing needs an instance after 88962284d8, on the instrument's next redesign.
+
+## P815: logged, not built
+
+Verdict: LOG
+
+Source and evidence:
+- P-R11-77 (token cost): measurement only; the owner ruled its levers on 2026-11-18.
+- P-R11-FREEZE-UNLISTED-MODULES: `MOD2SEAM.get(m, "surface")` at
+  `dev/audit/harnesses/features_freeze.py` line 168; one instance (#3907), which the coordinator's
+  ruling avoided.
+- P-R11-SESSION-WAKE (71 min unreached), P-R11-CAPACITY-ACTIVE-PICK (overlay applied with a
+  self-test), P-R11-D3-EMPTY-BOX-HARVEST (about 90 min once): out-of-tree orchestrator and audit
+  hosting, no production merge blocked.
+- P-R11-STAMP-HOLD-ABSORB: one stamp rerun, 30-60 min (#4269, 2026-12-13); `git grep -n
+  stamp-hold -- tools/audit/seat/selftest_absorb.py .github/workflows` -> nothing.
+- P-R11-ROSTER-ENQUEUE-COMMENT: 4 of 5 ops refused once, 6 min (2026-12-17); for R11-INSTR-ROSTER-GATE
+  (P796) to read.
+- dispatch-h-20261213 lessons 2 to 4 (a reused topic's stale body, `claims-for` after a stamp, a
+  pacer exit 0): one instance each.
+- P-R11-70 (first text, audit evidence counted as machinery; `RECORD_PREFIXES` at
+  `tools/audit/machinery_ratchet.py` line 82 is `dev/programme/` only) and P-R11-70 (second text,
+  stale plan phases).
+- P-R11-21, P-R11-24 (reviewer model): model routing is the owner's.
+- Audit-round instruments, for round 12's phase 12b (`dev/audit/README.md`): P-R11-22, P-R11-23,
+  P-R11-31, P-R11-33, P-R11-47, P-R11-58, P-R11-59, P-R11-66.
+- Every other id of `R11-PROPOSALS.md` not named in P801 to P816 (P-R11-02, -07, -10, -13 to -15,
+  -17, -19, -27 retracted, -29, -40, -41, -48, -49, -50, -56, -63, -67, -73): dated 2026-11-15 to
+  2026-11-18, before the 2026-12-02 recut; P800 already refused P-R11-GH-BUDGET, the landed half of
+  P-R11-48.
+
+Cost: nothing built.
+
+Binding: a LOG is re-read by the next round-end triage with any new instance.
+
+## P816: countermeasures on their own route
+
+Verdict: LOG, not triaged: a required countermeasure keeps its route (decision 0015).
+
+Source: P-R11-72 and P-R11-74 (RCA R11-RCA-PLAN-OBJECTIVE-MISSING), P-R11-CLASS-OPEN-RECUR,
+P-R11-20, P-R11-65, P-R11-71.
+
+Instances:
+- P-R11-74 was ordered for immediate build by the owner on 2026-11-18 as `fix/r11-base-fresh`;
+  `git ls-files | grep -i base_fresh` and `git log origin/main -i --grep=base-fresh` print nothing
+  at 88962284d8. Null control: `git ls-files | grep -i loop_ledger` prints its two files.
+- Class-open: 5 of 7 review blocks (71%) against a 30% bar at 2026-12-18T06:12Z, after #4255
+  merged its analysis on 2026-12-13 (its countermeasures stayed proposals: the final delta pass's
+  correction, P841, P842); earlier 6 of 19 (32%, P-R11-20).
+
+Cost: nothing here.
+
+Binding: the orchestrator confirms where the base-freshness check landed or re-issues it on the
+root-cause route; the class-open recurrence and the harness-class share go to the round-end
+family RCA (L8), which names the state (a) to (d) and strengthens the check or records a refusal
+with numbers.
+
+## Delta pass (2026-12-18)
+
+Inputs: the 13 groups at `resume.stage: deferred` on `handoff/audit-r11-roster` at 8d28d48e18
+(`jq '.groups[] | select(.resume.stage=="deferred")'` on `dev/programme/rosters/wave-r11-groups.json`
+prints exactly these 13), and five proposals filed after 9c8b3a9c33. `dispatch/r11-roundend-proposals`
+still points at 9c8b3a9c33 (`git ls-remote`), so the texts of P-R11-PRUNE-LIVE-REF-FILTER and
+P-R11-STRESS-SWEEP-MARGIN were not on it; P830 and P831 rule them from their dispatch summaries and
+the tree. Every "on main" line below is a `git grep`, `git ls-files` or `git log` at origin/main
+3f85f410e7 (past 860a9d61), read 2026-12-18T12:13Z.
+
+State of the bars at 3f85f410e7:
+- Kill criterion: `python3 tools/audit/seat/loop_ledger.py` prints `k none (no countermeasure)` and
+  hotfix share 0 of 23, 1 of 105, 5 of 61, 0 of 12 for W48 to W51. Neither arm is met.
+- `python3 tools/audit/machinery_ratchet.py --measure`: nonproduction_merges 412, target 406,
+  merges_past_anchor 308. Still over target, so no verdict here adds a non-production merge: every
+  build below is an item of a round-12 group P805 to P810 already priced.
+- Card L5, `git log --first-parent --since=2026-11-15 --format=%h origin/main -- <file> | wc -l`:
+  prepr.sh 19, merge_train.py 18, roster_lib.py 16, cloud_dispatch.py 13, beat_jobs.py 13, bus.sh 11,
+  policy_lint.mjs 10, ci_predict.py 8, check_scopes.py 8, mutation_table.py 7, stress.py 6, beatd.py 5,
+  round_metrics.py 5, review_packet.py 5, prune_refs.py 4, brief_lint.mjs 4; under four: structure.py 3,
+  mutant_run.py 3, carry_audit.py 2, record_row.py 1, failure_logs.sh 0, tmp_paths.py 0,
+  gh_read_run.py 0. A file at four or more takes retire, simplify, redesign or leave.
+- `policy_lint.mjs --stats --since 2d1d24a48c` printed `could not fetch pull-request bodies and
+  comments ... Printing no histogram` again, so L8's friction families are still unread; P827
+  carries that.
+
+## P817: the git-transport classifier half of the GitHub-read retry
+
+Verdict: REJECT, as "leave" by card L5.
+
+Source: roster group R11-GH-READ-PRCONTRACT-WIRE (resume.next_step: "14 merge_train seams plus
+app_approve").
+
+Instances:
+- Half 1 is on main: `.github/workflows/pr-contract.yml` line 170 runs `gh_read_run.py gh api`
+  (merged as #4021, 82fac11706); `merge_train.py` `_reads_retried` (line 2516) returns
+  `gh_read.run_git_retry` (line 2524).
+- Issue #2731, the group's only issue, closed 2026-12-14T00:20Z (`gh api .../issues/2731`).
+- `git ls-files tools/audit/seat/app_approve.sh` prints nothing, so one of the named seams is gone.
+- The rest lands in `merge_train.py`, 18 changes this round.
+
+Cost: nothing built.
+
+Binding: re-filed only on a merge_train git-transport failure dated after 3f85f410e7, as input to
+that instrument's next redesign.
+
+Roster: R11-GH-READ-PRCONTRACT-WIRE -> refused
+
+## P818: the held toolchain carries
+
+Verdict: LOG.
+
+Source: roster group R11-CARRY-TOOLCHAIN-HELD, its three carries (R11-DISPATCH-STOP-TEXT carries 4,
+5 and 6 at roster c7f250bd5b).
+
+Instances:
+- Carry 4 (PC-1113-06, the fix pipeline and sweeps as workflow scripts): design input waiting on
+  the owner's decision; P772 already DEFERred it to a token-ledger pricing that no input here holds.
+  It blocks no production merge.
+- Carries 5 and 6 (D (vi), a per-carry weight as a roster `kind: text` mark): the change is a roster
+  schema field read by `roster_lib.py` (16 changes) and `brief_lint.mjs`; no orchestrator ruling
+  was recorded for it between 2026-12-05 and 8d28d48e18.
+
+Cost: nothing built.
+
+Binding: carry 4 is re-read by round 12's round-end triage once the owner decides on workflow
+scripts; carries 5 and 6 are dismissed: a roster schema change on `roster_lib.py` waits for that
+file's redesign.
+
+Roster: R11-CARRY-TOOLCHAIN-HELD -> refused
+Carries: 4 dismissed (LOG by P818: owner decision on workflow scripts pending); 5 and 6 dismissed
+(REJECT by P818: roster_lib.py past its third change, no ruling).
+
+## P819: beat residue
+
+Verdict: LOG.
+
+Source: roster group R11-BEAT-RESIDUE-P2, carries 0, 1 and 2.
+
+Instances:
+- Carry 1 (class lock) is on main: `tools/audit/seat/beatd.jobs.json` line 3 reads
+  `"class_wait_s": 900`.
+- Carry 0 (record_beat posts nothing when issue 201 already carries the sha): one instance, a record
+  path; blocks no production merge.
+- Carry 2 (record-autofix automerge against the 2026-11-15 hold-delivery-rows ruling):
+  `record_row.py` line 825 defines `automerge_check` and `.github/workflows/nightly.yml` line 1317
+  calls `--automerge-check`; `RECORD-OWED` is at `beat_jobs.py` line 187 (13 changes). Record
+  pull requests carry no production code.
+
+Cost: nothing built.
+
+Binding: carry 2 is the owner's ruling against two instruments, so its next instance goes to the
+orchestrator as a ruling question, not a patch; the next round-end triage re-reads the three.
+
+Roster: R11-BEAT-RESIDUE-P2 -> refused
+
+## P820: round-metrics records and the pickup refusal
+
+Verdict: LOG.
+
+Source: roster group R11-ROUND-METRICS-RECORDS (decision 0018 records; escapes_hand.tsv reader;
+round-start pickup refusal).
+
+Instances: `git grep -n -i -e escapes_hand -e denominator -- tools/audit/seat/round_metrics.py` and
+`git grep -n -i pickup -- tools/audit/check_scopes.py` print nothing, so both are still open. Both
+are audit-round instruments (round_metrics.py 5 changes, check_scopes.py 8) and block no production
+merge.
+
+Cost: nothing built.
+
+Binding: round 12's phase 12b (`dev/audit/README.md`) reads them as instrument input, with the null
+control the brief states (an off-cadence dimension reads 0).
+
+Roster: R11-ROUND-METRICS-RECORDS -> refused
+
+## P821: the Friction vocabulary carries
+
+Verdict: REJECT, answered by 860a9d61 (#4345).
+
+Source: roster group R11-POLICY-FRICTION-VOCABULARY, carries 0 (f41e005c) and 1 (d560cae7).
+
+Instances (the diff of 860a9d61 against its first parent):
+- f41e005c: `policy_lint.mjs` adds `frictionResolves` and the error "`## Friction` id ... names no
+  policy file", so `checkPrBody` refuses an id `frictionKey` resolves to no file.
+- d560cae7: `FRICTION_NONE_RE` (`^\W*(?:none|n\/a)\W*$|^\W*n\/a\s*:`) is now the Friction reader's
+  `none`, the same pattern as `NONE_ITEM` in `tools/audit/carry_audit.py` line 126; `isNone` stays
+  for Forward-carry only.
+
+Cost: nothing built.
+
+Binding: none.
+
+Roster: R11-POLICY-FRICTION-VOCABULARY -> refused
+
+## P822: predictor and bus.sh residue
+
+Verdict: REJECT, as "leave" by card L5.
+
+Source: roster group R11-CARRY-PREDICT-P3, carries 0 to 3.
+
+Instances:
+- Carry 1 (c11bee85) is on main: `bus.sh` line 2635 checks the sentinel with
+  `re.fullmatch(r.GROUP_NAME, ...)`.
+- Carry 2 (9bcd3cc2): `bus.sh` line 2633 still sets the literal `sentinel_tok=R10-LIVE_x`.
+- Carry 3 (a1da47c6): `prepr.sh` line 1528 defaults the settle window to 3600 s, under the 4637 s
+  gap measured on fc11b95d8a.
+- Carry 0 item 5: `ci_predict.py` line 11 still names the `INERT READS` label; the import case was
+  not re-driven in this pass.
+- Each lands in an instrument past its third change: bus.sh 11, prepr.sh 19, ci_predict.py 8.
+
+Cost: nothing built.
+
+Binding: carry 3 is input to R12-INSTR-PREPR-SIMPLIFY (P806), which owns prepr.sh's step list next
+round; the others need an instance after 3f85f410e7.
+
+Roster: R11-CARRY-PREDICT-P3 -> refused
+
+## P823: dispatch stop-text residue
+
+Verdict: REJECT, ruled by P818.
+
+Source: roster group R11-DISPATCH-STOP-TEXT-P2, carries 0 to 2: verbatim copies of
+R11-CARRY-TOOLCHAIN-HELD carries 4, 5 and 6 (the same items PC-1113-06, d1174520, 71e596d4).
+
+Cost: nothing built.
+
+Binding: P818's.
+
+Roster: R11-DISPATCH-STOP-TEXT-P2 -> refused
+
+## P824: failure_logs pagination and tmp_paths in a required job
+
+Verdict: LOG.
+
+Source: roster group R11-INSTR-RESIDUE-P2 (fba77d2f; 7bef7da0).
+
+Instances:
+- `tools/audit/seat/failure_logs.sh` line 125 reads one `check-runs?per_page=100` page. At
+  0aceafdc the check-run listing holds 53 runs (`gh api .../check-runs?per_page=100`), so no red is
+  hidden there; the carry's two-page case has no instance in the inputs.
+- `governance.yml` lines 841 and 842 run `tmp_paths.py --self-test` and `--check`;
+  `git grep -n tmp_paths -- tools/policy/field_coverage.mjs` prints nothing, so it is not yet a
+  pinned grader. Neither blocks a production merge.
+- A new instance in this pass: `failure_logs.sh 4344` exited 2 at its `gh pr view` read (line 118)
+  in a cloud seat where only `gh api` works.
+
+Cost: nothing built.
+
+Binding: the next round-end triage re-reads them with any instance of a hidden red or a temp path
+on main.
+
+Roster: R11-INSTR-RESIDUE-P2 -> refused
+
+## P825: tracked-file listing growth
+
+Verdict: LOG.
+
+Source: roster group R11-REPO-LISTING-GROWTH (R11-RCA-ENOBUFS forward-carry).
+
+Instances: `git ls-files | wc -c` at 3f85f410e7 prints 1496935 (21672 files), against 1033586 in
+the carry; the record's reopen trigger is 16 MiB or a second ENOBUFS, and neither holds.
+
+Cost: nothing built.
+
+Binding: the RCA's trigger stands.
+
+Roster: R11-REPO-LISTING-GROWTH -> refused
+
+## P826: a new ratchet row in its own pull request
+
+Verdict: ACCEPT, as an item of R12-RATCHET-LOCAL-ROWS (P808), no new group or merge.
+
+Source: roster group R11-RATCHET-NEW-ROW-OWN-PR (2252fa00, P-R11-99).
+
+Instances: the same RCA and figures as P808; `git grep -n -i own_delta -- tests/structure.py`
+prints nothing at 3f85f410e7, so the delta rule is not on main.
+
+Cost: inside P808's.
+
+Binding: P808's group also answers the record's open question, whether the other budget-table
+checkers compare absolutely, with the count.
+
+Roster: R11-RATCHET-NEW-ROW-OWN-PR -> refused (accepted for round 12 by P826)
+
+## P827: governance-cron friction issues after #4081
+
+Verdict: LOG.
+
+Source: roster group R11-GOV-CRON-FRICTION-REPAIRS (carry 37 of R11-CLOSEOUT-CLEANUP).
+
+Instances: #3313, #3314, #3369, #3637, #3656, #3706, #3922 and #3961 are all open
+(`gh api .../issues/<n>`). The per-key figure the carry asks for comes from the friction histogram,
+which `policy_lint.mjs --stats` did not print (rate limit, above), so no key is measured.
+
+Cost: nothing built.
+
+Binding: each issue stays open; the next round-end triage measures each key against #4081's
+repair and closes or routes it with the figure.
+
+Roster: R11-GOV-CRON-FRICTION-REPAIRS -> refused
+
+## P828: orchestrator live checks on a test fork
+
+Verdict: LOG.
+
+Source: roster group R11-ORCH-LIVE-CHECKS (cf83cdac, 06edb152, cc644803).
+
+Instances: cc644803 is moot: #3529 closed 2026-11-18T11:32Z. The three live checks (update-branch
+identity, `app_approve` end to end, class-O `commit_id`) need an App key and a fork pull request,
+an orchestrator act that blocks no production merge; `app_approve.sh` is no longer tracked.
+
+Cost: nothing built.
+
+Binding: an orchestrator act, run when it next holds the key; not a group.
+
+Roster: R11-ORCH-LIVE-CHECKS -> refused
+
+## P829: mutation instrument fidelity
+
+Verdict: LOG; carry 13 (mutation-vacuous) keeps its root-cause route, as P816.
+
+Source: roster group R11-MUTATION-INSTRUMENT-FIDELITY, carries 0, 1, 2, 6, 8, 9, 11, 12, 13, 14.
+
+Instances:
+- Carry 11: `_NUM` at `tests/mutation_table.py` line 109 is unchanged; 3 of 310 CONST mutants do not
+  compile (the carry's count).
+- Carry 0: `git grep -n max_unpinned_sites -- .github/workflows` prints nothing.
+- Carry 1: `git grep -n tree_refusals -- tools/pr tools/audit/seat` prints nothing.
+- Carry 14: `source_swapped` is on main (`tests/closure.py` line 668), so a re-drive is possible.
+- Carry 13: the round note of 2026-12-05 measures mutation-vacuous at 31% of review blocks; an
+  audit class owes a barrier on the root-cause route.
+- Carries 2, 8, 9 and 12 record one-off costs (a 35-minute `--single` recording, a repair done twice).
+- mutation_table.py has 7 changes and ci_predict.py 8, so a patch is refused; mutant_run.py has 3.
+
+Cost: nothing built.
+
+Binding: carry 13 goes to the round-end family RCA with P816's class-open share; the rest are
+re-read by the next round-end triage, or by mutation_table.py's redesign.
+
+Roster: R11-MUTATION-INSTRUMENT-FIDELITY -> refused
+
+## P830: prune_refs needs a live-ref filter
+
+Verdict: DEFER.
+
+Source: P-R11-PRUNE-LIVE-REF-FILTER (2026-12-18T10:13Z).
+
+Instances: the text is not on `dispatch/r11-roundend-proposals`; its summary reads 4512 of 4530
+refs archive-deleted in a dry run. `tools/audit/seat/prune_refs.py` lines 64 to 69 hold keep guards
+(a live `claude/*` session, a tip younger than 6 h); prune_refs.py has 4 changes.
+
+Cost: unmeasured.
+
+Binding: what changes it: the dry-run command and its ref list, read against those keep guards. A
+dry run naming any `handoff*/` or `dispatch/` ref of a live roster group makes it a red on the
+programme's own refs, which skips the machinery bar.
+
+## P831: stress sweep margin on a host-relative budget
+
+Verdict: DEFER, to R12-CI-STRESS-SCOPE (P807), which owns `tests/stress.py` next round.
+
+Source: P-R11-STRESS-SWEEP-MARGIN (2026-12-18T10:34Z).
+
+Instances: `tests/stress.py` line 296 sets `SWEEP_BUDGET_RATIO` to 68.54 (env `STRESS_SWEEP_RATIO`);
+one ciproxy run read 71.98x while the summary's interleaved A/B read solver CPU B/A 1.003. The text
+is not on the dispatch branch.
+
+Cost: unmeasured; one instance.
+
+Binding: what changes it: a second over-budget read on a head whose A/B reads noise; P807's group
+then takes the margin as an item.
+
+## P832: mint loop refuses a short reviewed-head at start
+
+Verdict: LOG.
+
+Source: proposal of 2026-12-18T10:18Z.
+
+Instances: `git ls-files | grep -i mint_loop` prints nothing: the loop is out-of-tree orchestrator
+hosting; one instance.
+
+Cost: nothing built.
+
+Binding: P815's.
+
+## P833: a silent mint-loop exit on a review_packet REFUSE
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: proposal of 2026-12-18 (#4332 unminted 06:21Z to 10:22Z).
+
+Instances: about 4 h from head to reviewer on one pull request, the measure P810's design is
+re-scored on (head-to-reviewer median).
+
+Cost: inside P810's.
+
+Binding: the design states what the reviewer-mint path raises on a refusal (a board line), with a
+self-test arm.
+
+## P834: a green gate does not mint while a ciproxy reads FAIL
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: proposal of 2026-12-18 (#4301 at 05c53c4a).
+
+Instances: `gate` success 09:13Z, ciproxy FAIL 09:23Z on `tests/stress.py` only; P810 already lists
+#4301's ciproxy FAIL as its null control, and P831 is the host-relative budget behind it.
+
+Cost: inside P810's.
+
+Binding: the design's one readiness verdict says which source wins when a required GitHub check and
+a ciproxy result at the same head disagree.
+
+## Final delta pass (2026-12-19)
+
+Inputs, each filed after the delta pass's read at 2026-12-18T12:13Z:
+- `r11/proposals-roundend.txt` (orchestrator, out of tree): P-CIPROXY-MUTATION and
+  P-CIPROXY-STAMP-BASE, both 2026-12-19. Its third line, P-R11-CARRY24-TRAIN-BENCH (07:34Z), is P813's.
+- `r11/proposals/P-R11-CLASS-OPEN-RECUR.md`, the addendum of 2026-12-18 by the class-open root-cause
+  seat (`r11/rca/class-open-20261218.md`).
+- The six records of the friction RCA, `dev/audit/rca/R11-FRICTION-*.md` at 5610ca0c97
+  (`fix/r11-friction-rca-1219`, #4357, open), whose section 6 files five P-R11-FRICTION-* proposals
+  and carries P-R11-DISPATCH-UNIT-REDS and the three D12 proposals of `R11-RCA-CLASS-OPEN-AXIS-D12.md`
+  to this triage. Roster `handoff/audit-r11-roster` at 974f8079f7 holds both as carries of
+  R11-ROUNDEND-PROPOSAL-TRIAGE (body items 01f9fbfa and 5647209b).
+- `seat-ledger.md` (out of tree), `grep -n -E 'WORKAROUND|PROPOSAL-NOTE|round-end proposal'` over
+  lines dated 2026-12-18 and 2026-12-19, each cited by its line number below. Two of them
+  (70367, 71679) predate 12:13Z and were not ruled by the delta pass; they are ruled here.
+- Merged pull requests since 12:13Z (`gh pr list --state merged --search "merged:>=2026-12-18T12:13:00Z"`,
+  13 pull requests, #4301 to #4354): no body names a proposal id.
+- `r11/proposals-inbox.txt`, `r11/proposals-pending.txt`, `r11/R11-PROPOSALS.md` and `r11/PROPOSAL-*.md`
+  are unchanged since 2026-12-11 (`ls -lT`); the first pass read them.
+
+Every "on main" line below is a `git grep`, `git ls-files` or `git log` at origin/main 20d2f3a9e5,
+read 2026-12-19T15:00Z.
+
+State of the bars at 20d2f3a9e5:
+- `python3 tools/audit/machinery_ratchet.py --measure`: nonproduction_merges 404, target 406,
+  merges_past_anchor 321. Two under target, so a new non-production merge still spends the headroom;
+  every ACCEPT below is an item of a round-12 group P805 to P810 already priced, or an out-of-tree
+  template change with no merge.
+- Kill criterion: `python3 tools/audit/seat/loop_ledger.py` prints `k none (no countermeasure)` and
+  hotfix share 5 of 64 for W50 and 0 of 17 for W51 (its last two weeks). Neither arm is met.
+- Card L5, `git log --first-parent --since=2026-11-15 --format=%h origin/main -- <file> | wc -l`:
+  prepr.sh 19, bus.sh 10, mutation_table.py 7, stress.py 6, review_packet.py 5; under four:
+  review_strength.py 3, mutant_run.py 3, review_carry.py 1, `dev/governance/rules/ci-autofix.md` 1.
+- The friction RCA's records are root-cause countermeasures; card P2 lets a root-cause countermeasure
+  skip the 10% and 20% machinery bars, so each entry below states its share of its family's measured
+  cost and is ruled on whether its benefit clearly outweighs its cost.
+
+Correction to P816 (from the 2026-12-18 addendum, checked): #4255 (bc53152a0b) adds
+`dev/audit/rca/R11-RCA-CLASS-OPEN-AXIS-D12.md`, its four analysis scripts, a `bugclasses.json` entry and
+its delivery row, and no file under `tools/` or `dev/governance/` (`git show --stat bc53152a0b`). It
+landed the analysis; its three countermeasures stayed proposals, ruled here at P841 and P842.
+
+## P835: the review returns early when an owed unit concludes red
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: P-R11-FRICTION-REVIEW-EARLY-RED (`R11-FRICTION-RED-AT-REVIEW.md` sections 5 and 6, CM-1).
+
+Instances:
+- The red-at-review family: 114 blocked verdicts over the round (`red_timing.py`, `ITEMS 114`), 2.11 a
+  release cycle, at a 51.0-min median reviewer turn: 108 min a cycle.
+- 65 of the 114 were in flight when the owed unit concluded red (`red-timing.txt`); returning at the
+  red's conclusion saves 51.0 - 22.8 min each, 34 min a cycle: 31% of the family's cost.
+
+Cost: about 10 check-run reads a review, 287 a cycle at 28.7 dispatches; one read measured 1.08 s and
+8.1 s on two hosts. The API side is unmeasured at load, so the record makes a shadow run of 20
+dispatches its first step.
+
+Binding: P810's readiness design states the reviewer's early return: on an owed unit's red
+conclusion it posts the taught mechanical `ci-red` block naming the unit and stops. Its shadow log is
+read before it posts; it fires on an in-flight red head from `red-timing.txt` and stays silent on a
+head that goes green. It never changes the merge decision.
+
+## P836: the dispatch read judges the gating set
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: P-R11-DISPATCH-UNIT-REDS (`dev/audit/rca/r11-tests-red-at-review.md`, on main; CM-2 of
+`R11-FRICTION-RED-AT-REVIEW.md`).
+
+Instances: 18 of the round's red-at-review blocks went to a head whose owed unit was already red at
+dispatch (`R11-FRICTION-RED-AT-REVIEW.md` section 5), 0.33 a cycle x 51.0 min = 17 min a cycle, 16% of
+the family's 108. The prototype is the overlay `unit_reds.py` (out of tree, `r11/proto/P-R11-DISPATCH-UNIT-REDS/`).
+
+Cost: 1.08 s a dispatch, 31 s a cycle (the RCA's measure). `bus.sh` has 10 changes this round, so the
+read lands in P810's redesign, never as a patch.
+
+Binding: the readiness verdict reads `gating_names(required)` at the head before a dispatch; rc 1 sends
+the head back to its fixer with the named unit. Control: a head whose only red is a non-required unit
+dispatches.
+
+## P837: record the carry's answer at every reviewer dispatch, shadow only
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: P-R11-FRICTION-CARRY-SHADOW (`R11-FRICTION-HEAD-MOVED.md` sections 5 and 6).
+
+Instances: 147 re-verifications of a moved head over the round (`stats-A.txt`), 2.72 a cycle, 139 min a
+cycle at 51.0 min a turn. 78 of the 107 main-only moves returned `merge`; if all would have carried,
+74 min a cycle (53%) is the upper bound the shadow measures.
+
+Cost: 147 replays of `review_carry.py --verdict-only` took 77 s at 6 in parallel, about 3 s each, 86 s a
+cycle; no routing change.
+
+Binding: the design appends `review_carry.py`'s answer to the dispatch ledger at each reviewer dispatch.
+After a week of shadow rows, round 12's round-end triage rules whether a CARRY answer routes the head
+to the mechanical turn. The file-disjointness carry stays refused (it would pass 6 heads the review
+blocked, 4 of them red).
+
+## P838: verdict classes read one taught vocabulary
+
+Verdict: ACCEPT, as a design input of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: P-R11-FRICTION-VERDICT-VOCAB (`R11-FRICTION-UNTAUGHT.md` sections 5 and 6).
+
+Instances: the untaught family reads 37 PRs / 46 entries in window A and 3 / 5 in window B; 58 entries
+are red spellings with a taught sibling `ci-red`, 17 conflict spellings with `conflict`. 27 dispatches
+needed a re-cut or a `--past-three` decision, about 5 min each (estimated), 2.5 min a cycle as a lower
+bound; the fold removes all 27, the whole measured cost.
+
+Cost: one alias literal beside `VERDICT_CLASSES`, read by `parseVerdict`, `mechanical_block` and
+`review_strength.py`; about 0 s a parse. `bus.sh` (10 changes) is past its third change; the literal
+lands with P810's verdict reader.
+
+Binding: `introduced-red` is taught; the red spellings fold to `ci-red`, the conflict spellings to
+`conflict`; every writer of a class word, `review_packet.py`'s prefixes included, writes a taught or
+aliased word, with a self-test that scans them. Demonstration: `mechanical_block` on #3907's
+2026-11-29 block reads rc 1 today and rc 0 under the change. Control: `class-open` still refuses at round
+3 or later.
+
+## P839: a mutation-proof rule for a 1:1-modified line
+
+Verdict: ACCEPT, as an item of R12-INSTR-PREPR-SIMPLIFY (P806); no new group or merge.
+
+Source: P-R11-FRICTION-MUTATION-RULE-C (`R11-FRICTION-MUTATION.md` sections 5 and 6).
+
+Instances: 82 `mutation-vacuous` blocks over the round, 1.52 a cycle, 78 min a cycle; the per-verdict
+rate did not move after rules A and B landed (12.6 to 12.2 per 100 `merge` verdicts). Rule C reaches 5
+blocks in the 16.5 days since, 7.5 min a cycle: 9.6% of the family's cost, which clears the bar only by
+card P2's root-cause skip.
+
+Cost: about 1.6 s a run (rules A and B's measure, same inputs), 42 s a cycle. `unpinned_line` is in
+`tools/pr/prepr.sh` (line 686), 19 changes this round: the rule joins the simplified step 7d, not a
+patch.
+
+Binding: a body that names no result for a 1:1-modified line LINE_REVERT draws prints the line,
+advisory. It fires on #4159 at the head its 2026-12-10 block names (`coordinator.py:4661`, `:8995`) and
+is silent at the repaired head; null control, silence on the last 20 merged PRs with a mutation proof.
+
+## P840: the pin-killed handoff clause
+
+Verdict: ACCEPT, as a policy item of R12-INSTR-PREPR-SIMPLIFY (P806), which removes local runs the
+CI already does; it merges only on the owner's approving review (policy). Conditional on P843.
+
+Source: P-R11-FRICTION-PIN-KILLED-CLAUSE (`R11-FRICTION-FIXER-MD.md` sections 5 and 6).
+
+Instances:
+- `dev/governance/rules/ci-autofix.md` line 79 at 20d2f3a9e5: "The handoff runs `--pin-killed` on its
+  own head", against `fixer.md` step 2's assignment.
+- 15 PRs / 19 `## Friction` entries name a stopped or skipped local `--pin-killed` run, 0.28 a cycle; at
+  about 1 h each (estimated) 17 min a cycle.
+- The clause's invariant, "a site the diff adds merges only pinned or triaged", holds through
+  `tests / mutation` only where that job runs before the merge: #4349 merged at e531741484 on a
+  ciproxy PASS, and `tests / mutation` failed on main at 08:57:53Z (634 against 584 unpinned, 50 added in
+  `room_source.py`) until 82fd691f54 at 10:52:53Z, 1.9 h (`gh api .../commits/<sha>/check-runs`).
+
+Cost: negative standing cost (it removes runs); one policy line and its two generated mirrors.
+
+Binding: the clause is deleted once every merge path runs `tests/mutation_table.py` before the merge
+(GitHub's required checks, or the ciproxy lane under P843); until then it stands. The brief-template
+half (pin `hpo-fixer` in the standing terms) is the orchestrator's, out of tree (P848).
+
+## P841: a language-subset line in prepr
+
+Verdict: ACCEPT, as an item of R12-INSTR-PREPR-SIMPLIFY (P806): an advisory step in its redesigned
+step list; no new group or merge.
+
+Source: P-R11-LANG-SUBSET-LINE (`dev/audit/rca/R11-RCA-CLASS-OPEN-AXIS-D12.md`, candidate 1, on main).
+
+Instances: at 2e068d4f and 89f1a265 `lang_subsets.py --diff` prints `SUBSET tests/features_surface.py:3220
+missing=da,en,fi,nb`; 0 at the repaired 61505848. Shadow over 18 merge-verdict heads: 1 line, #4219's
+legitimate superset precondition. Benefit, #4222's two blocks, 4.1 h of lead time a day over the RCA's
+window, against a class cost of 26.4 h a day (16%); `R11-FRICTION-CLASS-OPEN.md` reads 3 language
+blocks of the round's 32 axis blocks.
+
+Cost: 0.34 s a run plus about 5 min per line at 1 in 18 heads, 0.19 h a day: 20-fold under the benefit.
+The script is `dev/audit/rca/r11-class-open-axis/lang_subsets.py`; the group moves it under `tools/`.
+P806's cost line, "adds no step but the check_scopes arm", now reads "and this line".
+
+Binding: each `SUBSET` line is answered in the body as a precondition or widened; it never gates.
+
+## P842: the D12 cell ledger, the caller line and writer-reader tracing
+
+Verdict: DEFER, each on its own condition.
+
+Source: P-R11-D12-CELL-LEDGER and P-R11-WRITER-READERS (`R11-RCA-CLASS-OPEN-AXIS-D12.md`), the caller
+line and the widening of the 2026-12-18 addendum (`r11/rca/class-open-20261218.md`), carried here by
+`R11-FRICTION-CLASS-OPEN.md` section 6.
+
+Instances:
+- The class: 78 `class-open` blocks over the round, 1.44 a cycle, 73 min a cycle; 32 axis blocks in
+  14.5 days from 2026-12-05, 22 of them `axis d12`. Since 2026-12-12, 1.81 class-open blocks a day,
+  about 10.8 h of lead time a day.
+- Cell ledger as proposed: 1 of 3 caught in the 12-12 window, 0 of 5 fully in the 12-18 window (#4331
+  partly; #4330's pair and #4324's pages are not cells). The widened form (boolean and numeric options,
+  combi `custom`, a join on a test that asserts the value) has no catch measured.
+- Caller line: catches #4327 at e2a25025 in under 1 s (`closeout.py:257`); 1 to 2 of 11 since 12-12,
+  1.0 to 2.0 h a day. Its false-positive rate is unmeasured; the addendum owes a 20-head shadow.
+- Writer-reader clause: #4252 (12-12) and #4330's callee read-set (12-18), 1 of 3 and 1 of 11; its class's
+  shadow (`R11-RCA-3729-OPEN-AXIS`) has not reported.
+
+Cost: unmeasured for the widened ledger; the caller line's induced work turns on its false-positive
+rate.
+
+Binding, what changes each: the widened ledger is ACCEPTed by the next triage that reads it catching
+one or more of #4331, #4324 and #4330 at their blocked heads; the caller line, by its 20-head shadow
+reading one false line or fewer, then as a step of R12-INSTR-PREPR-SIMPLIFY's list; the writer-reader
+clause, by the 3729 shadow's report. `R11-FRICTION-CLASS-OPEN.md`'s withdrawal test binds any of them
+built: if round 12's axis rate does not fall below 2.2 a day, it is withdrawn under L6.
+
+## P843: the ciproxy lane runs the mutation table
+
+Verdict: ACCEPT, for the orchestrator's ciproxy template (out of tree, no group, no merge), applied now:
+a red required check on main skips the machinery bars, and CI tooling is not under the freeze.
+
+Source: P-CIPROXY-MUTATION (`r11/proposals-roundend.txt`, 2026-12-19); `seat-ledger.md` lines 83264 and
+84583.
+
+Instances: #4349 passed its ciproxy and review and merged at e531741484; `tests / mutation` failed on
+main at 08:57:53Z and passed at 82fd691f54 (10:52:53Z), 1.9 h red; one opus hotfix seat was fired
+(`fixer-hotfix-mutpins-4349`, 09:27Z). The beat's 10:32Z BOTTLENECK names the same family. The template's
+steps 3a to 3f (`r11/proto/ciproxy/mkfire.py`) run the scoped gate, the selected self-tests,
+`structure.py`, the two linters, `owed-reds` and `no-copies`; none runs `tests/mutation_table.py`.
+
+Cost: 1 to 3 min a ciproxy run on diffs under `custom_components/` (the proposal's estimate), run beside
+the gate step. 125 ciproxy fires are logged 2026-12-16 to 19 (`grep 'FIRED ciproxy' seat-ledger.md`),
+about 31 a day across all diffs.
+
+Binding: on a diff under `custom_components/`, the ciproxy runs `python3 tests/mutation_table.py --base
+origin/main` and its PASS requires it green. Control: #4349's head reads red, a diff with no added site
+reads green. It is the precondition P840 names.
+
+## P844: the ciproxy grades the head merged into main's tip
+
+Verdict: ACCEPT, for the orchestrator's ciproxy template (out of tree, no group, no merge).
+
+Source: P-CIPROXY-STAMP-BASE (`r11/proposals-roundend.txt`, 2026-12-19); `seat-ledger.md` line 83879.
+
+Instances: after the v10.4.22 stamp f7c25200, the ciproxy graded #4333 against its merge base e5317414
+and read a false `STAMPED WITH CLAIMS`; one run of about 100 min was spent, then re-fired against
+f7c25200 (`ciproxy-4333-b6ef3c1a-r2`). The template (`r11/proto/ciproxy/mkfire.py` step 3a) already merges
+origin/main into the head (step 2) but writes `GOLDEN_REF=$(git merge-base origin/main HEAD)`, where the
+prompt also names the pull request's head sha HEAD; read as that sha, the reference is the stale merge
+base.
+
+Cost: one line of the template; no added run time.
+
+Binding: step 3a writes `GOLDEN_REF=<MAIN>`, the origin/main sha step 2 records, so the reference is
+the main the head was merged into, as on GitHub's `pull_request` run. Control: #4333 at b6ef3c1a reads no stamp refusal; a
+branch claiming at a superseded `claims-for` still reads it.
+
+## P845: stress sweep margin, second instance
+
+Verdict: ACCEPT, as an item of R12-CI-STRESS-SCOPE (P807): P831's condition is met.
+
+Source: P-R11-STRESS-SWEEP-MARGIN (P831); `seat-ledger.md` line 80798.
+
+Instances: first, #4301's ciproxy read 71.98x against `SWEEP_BUDGET_RATIO` 68.54 with solver CPU B/A 1.003
+(P831). Second, 2026-12-19T03:42Z, #4349's A/B read BASE 68.98/69.69x and HEAD 68.89/69.93x (delta +0.11%),
+the base itself over budget on that box: a host-relative miss on a head whose A/B reads noise. Each
+cost a stress A/B seat and a ciproxy re-run.
+
+Cost: inside P807's; the item changes one constant's derivation in `tests/stress.py` (6 changes, so it
+is part of P807's simplification, not a patch).
+
+Binding: the sweep budget is judged against the same host's base read in one run, or carries a margin
+the round's recorded noise clears; control: both instances read pass, a planted 10% solver slowdown
+reads fail.
+
+## P846: carries already closed at base
+
+Verdict: ACCEPT, by P813's binding, as an item of R12-INSTR-OWED-LINES (P809): one beat row.
+
+Source: P-R11-CARRY-BASE-RECHECK (P813). Carry 24 (P-R11-CARRY24-TRAIN-BENCH) stays DEFER under P813:
+no closeout pull request carries its output yet.
+
+Instances: P813 ACCEPTs on one CLOSED-CANDIDATE or more a week over round 11's last week. The
+prototype (`r11/proto/carry-base-recheck`, out of tree) wrote 551 state files since 2026-12-12; they
+name 18 distinct closed-at-base carries (`grep -h CLOSED-CANDIDATE` over them, unique group and carry),
+among them R11-NIGHTLY-COLD-RANK c0 and c1, re-read 28 and 27 times. The 2026-12-09 event cost about
+22 min for each of four groups cut on closed carries.
+
+Cost: inside P809's; one beat row, read-only against roster and git.
+
+Binding: the row prints each closed-at-base carry once until it is disposed (the 28 re-reads of one
+key are the duplication this removes); control: a carry whose key is absent from main's log prints
+nothing.
+
+## P847: reviewer-mint and admin-merge reads at the live head
+
+Verdict: ACCEPT, as design inputs of R12-DESIGN-REVIEW-READINESS (P810); no new group or merge.
+
+Source: the review_packet carry audit at the PR's tree (`seat-ledger.md` lines 70367, 71679),
+P-R11-ADMIN-MERGE-CARRY and its mint extension (lines 77485, 77540, 77557, 78170),
+P-R11-MINT-FIRES-REVIEWER (line 76230).
+
+Instances, 2026-12-18:
+- `review_packet.py` (5 changes) audits carries in the mint worktree at main, where #4330's new
+  `dev/programme/carries/carry-4001.json` is absent: a false `no owner` refusal; 5 and 15 min.
+- A ciproxy PASS read only at the exact head: a mutation-pin bot commit moved #4339 1b55d6c2 to e1be8680
+  (4 min), and main-only merges moved two heads past their PASS (about 40 and 60 min); the overlay
+  `carried_pass.sh` (out of tree) accepts a PASS at an ancestor whose `review_carry` to the live head is
+  CARRY (control: #4347 rc 0, #4352 rc 1).
+- A mint that succeeds fires no reviewer: #4348 80 min, #4332 over 3 h.
+- Together at least 6.4 h in one day, the head-to-reviewer measure P810 is re-scored on.
+
+Cost: inside P810's.
+
+Binding: the design states the tree the carry audit reads (the PR head's), the CARRY rule by which a
+result survives a bot or main-only move (P810 already names bot commits), and that a successful mint
+fires the reviewer or raises a board line, as P833.
+
+## P848: logged, not built
+
+Verdict: LOG.
+
+Source and evidence:
+- P-R11-UPDATE-ON-DONE (line 76201): `upd/run.sh` is out of tree; one wrong-head update, one ciproxy
+  and one update cycle.
+- The verdict-bus self-test load flake (line 81448): `#4333`'s ciproxy failed 1 of 261 under concurrent
+  load and passed 261 of 261 alone; one re-run. P810's interim rule reads only the gate leg; `bus.sh`
+  is past its third change.
+- The ciproxy self-test waiter replay (line 80802) and the artifact 403 (lines 74916, 74918, 2 min): one
+  instance each, no text filed.
+- The stacked-parts review chain (line 74210, decision O1): an orchestrator decision with an exit rule;
+  no outcome measured.
+- The friction RCA's brief-template line (pin `hpo-fixer` in the standing terms): 13 contradiction
+  lines over the round, out of tree, the orchestrator's templates.
+- The Darwin self-test re-emits of 2026-12-19 (lines 84605 to 84615): no open PR touches the files;
+  P812's DEFER stands.
+- R11-CARRY-MERGE-TRAIN-P3's board key (line 83873): the group is `done`, #4103 merged
+  2026-12-05T15:04Z at 96ddd13eff; its carries are implemented, dismissed or moved to
+  R11-TOOLCHAIN-FRESHNESS, so nothing is left to rule.
+
+Cost: nothing built.
+
+Binding: P815's.
+
+## Round-12 build list
+
+R12-INSTR-REF-PRIVACY-ATTRIB (P805), R12-INSTR-PREPR-SIMPLIFY (P806, with P811, P822 carry 3, P839,
+P840 and P841), R12-CI-STRESS-SCOPE (P807, with P845; P831 deferred to it), R12-RATCHET-LOCAL-ROWS (P808,
+with R11-RATCHET-NEW-ROW-OWN-PR by P826), R12-INSTR-OWED-LINES (P809, with P846), R12-DESIGN-REVIEW-READINESS
+(P810, with P833 to P838 and P847). The final delta pass adds no group. Out of tree, for the
+orchestrator's ciproxy template now: P843 and P844.
+
+Each of the six has `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat): round 12's finders
+start without waiting for any of them; they are still built at round 12's start
+(`proposal-triage.md`).
+
+```ROSTER-EDITS
+python3 tools/audit/seat/roster_edit.py set-stage R11-GH-READ-PRCONTRACT-WIRE refused
+python3 tools/audit/seat/roster_edit.py mark-carry R11-CARRY-TOOLCHAIN-HELD --match "carry 4 (0-based at roster c7f250bd5b)" dismissed "LOG by P818: owner decision on workflow scripts pending"
+python3 tools/audit/seat/roster_edit.py mark-carry R11-CARRY-TOOLCHAIN-HELD --match "carry 5 (0-based at roster c7f250bd5b)" dismissed "REJECT by P818: roster_lib.py past its third change, no ruling"
+python3 tools/audit/seat/roster_edit.py mark-carry R11-CARRY-TOOLCHAIN-HELD --match "carry 6 (0-based at roster c7f250bd5b)" dismissed "REJECT by P818: roster_lib.py past its third change, no ruling"
+python3 tools/audit/seat/roster_edit.py set-stage R11-CARRY-TOOLCHAIN-HELD refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-BEAT-RESIDUE-P2 refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-ROUND-METRICS-RECORDS refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-POLICY-FRICTION-VOCABULARY refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-CARRY-PREDICT-P3 refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-DISPATCH-STOP-TEXT-P2 refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-INSTR-RESIDUE-P2 refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-REPO-LISTING-GROWTH refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-RATCHET-NEW-ROW-OWN-PR refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-GOV-CRON-FRICTION-REPAIRS refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-ORCH-LIVE-CHECKS refused
+python3 tools/audit/seat/roster_edit.py set-stage R11-MUTATION-INSTRUMENT-FIDELITY refused
+```
+
+After the orchestrator appends each round-12 group above (owner ruling 2026-12-19 ~14:45Z, chat):
+
+```ROSTER-EDITS
+python3 tools/audit/seat/roster_edit.py set-field R12-INSTR-REF-PRIVACY-ATTRIB gates_finders false
+python3 tools/audit/seat/roster_edit.py set-field R12-INSTR-PREPR-SIMPLIFY gates_finders false
+python3 tools/audit/seat/roster_edit.py set-field R12-CI-STRESS-SCOPE gates_finders false
+python3 tools/audit/seat/roster_edit.py set-field R12-RATCHET-LOCAL-ROWS gates_finders false
+python3 tools/audit/seat/roster_edit.py set-field R12-INSTR-OWED-LINES gates_finders false
+python3 tools/audit/seat/roster_edit.py set-field R12-DESIGN-REVIEW-READINESS gates_finders false
+```
+
+proposals filed after 2026-12-18T12:13Z: ruled by the final delta pass, P835 to P848.
+proposals filed after 2026-12-19T15:00Z: none

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
