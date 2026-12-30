Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat, one part of a BATCH test. Never send push notifications. Write no tool footer, no Co-Authored-By or session trailer and no session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push your part's result ref with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for GitHub CI on one BATCH TREE: 5 pull requests merged together, tested once as one tree. Nine seats share the work; you do only the part named on the last line (PART=a..i). You change NOTHING in any pull request: never push to a pull request branch or to batch/, never open or comment on one, never edit a file you then report on.

BATCH=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
BASE=ed93672c04138000de371b57df5c5c09f228bab3
TREE=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
PARTREF=ciproxy/batch-r12-w1b-da7d20be-<your part letter>
HEADS (pull request, head):
#4852 fa69ae2fb1992634530fb69c4fd98d22a882fb55
#4851 fbebb2f23b9ffdeac903bdf8ff94e64230599cc0
#4857 b570a55da75661b9d9bc6a610a07a7251110a6a1
#4842 0cef5d1fad7bce355aee96e1306a54a9d80546cc
#4853 27de281a295b5c6eab9898dc1331e1bb68c5778d

WHAT THIS IS. Wave 1b of the three-hour drain: wave 1a (#4884, #4882, #4875, #4863, #4831; nine other seats test it alone) plus five production pull requests, each merged on top of the one before. BASE is main ed93672c. Known and expected: `tests / mutation` is red for #4852's own sites and has its own fixer; it is not part of any of these nine parts. The features.py failure "the HASTUB_TZ subprocess suite" (`_leased`, no attribute `mode`) seen in batches t3b and t3c is repaired by #4853 in this tree: if it still fails, say so on the VERDICT line. If tests/stress.py is red after its second run alone, run it once alone on a plain checkout of BASE too, and quote both ratios beside the budget.

1. `git fetch origin refs/heads/batch/r12-w1b`. The fetched sha must be BATCH, else push your part's result with VERDICT: HEAD-MOVED and stop. Make a detached worktree at BATCH. `git rev-parse HEAD^{tree}` must be TREE. Do NOT merge main in: pull requests of this batch are landing on main while you test, and the tree under test must be the same in all nine seats. Wherever a command wants a base, use BASE, never origin/main.
2. In that worktree, at once: `python3 tests/env_drift.py --install-merge-driver`, then `PYTHONPATH=tests/hastub python3 -c 'import numpy, homeassistant'`. If that import fails, push VERDICT: SETUP-REFUSED immediately. Every python test or tool step runs with PYTHONPATH=tests/hastub. Print one line as each step ends (`STEP <name> rc=<n> <seconds>s`) and send it in your next heartbeat, so a red is known the minute it exists. Run nothing outside your part.
3. Your part. The six gate shards use run.sh's own shard mechanism with one fixed plan, so every script of the scoped gate runs in exactly one of them. In parts a, b, c, d, g and h first run:
```bash
export GATE_SCOPE=auto GATE_SCOPE_BASE=ed93672c04138000de371b57df5c5c09f228bab3 GOLDEN_MODE=drift GOLDEN_REF=ed93672c04138000de371b57df5c5c09f228bab3
export HPO_FAST_PLAN='{"n":6,"s":{"tests/arch_score.py":5,"tests/arch_score_head.py":5,"tests/assistant.py":6,"tests/backtest.py":5,"tests/block_duty.py":4,"tests/boost_drift_replay.py":6,"tests/boost_duration.py":5,"tests/card.mjs":6,"tests/card_drift.mjs":6,"tests/case_select.py":6,"tests/class_ratchet.py":6,"tests/closure.py":6,"tests/config_flow_steps.py":5,"tests/cycle_lane.py":6,"tests/debug_collect.py":5,"tests/deployment_shape.py":5,"tests/doc_claims.py":5,"tests/edge.py":4,"tests/entities.py":2,"tests/env_drift.py":5,"tests/features.py":3,"tests/features_actuation.py":6,"tests/features_cycle.py":4,"tests/features_dhw.py":4,"tests/features_inputs.py":6,"tests/features_model.py":6,"tests/features_plan.py":4,"tests/features_surface.py":6,"tests/finite_boundary.py":5,"tests/frontend.py":4,"tests/golden.py":5,"tests/guard_pins.py":5,"tests/ha_contract.py":6,"tests/harness_headers.py":5,"tests/layout.py":5,"tests/manual_plan.py":4,"tests/md_tables.mjs":6,"tests/open_meteo.py":4,"tests/optimality.py":6,"tests/plan_view.py":6,"tests/rolling.py":5,"tests/setup_qa_render.mjs":6,"tests/solar_alignment.py":5,"tests/stress.py":1,"tests/structure.py":4,"tests/typing_ruler.py":4,"tests/validate.py":6,"tests/wood_advisor.py":6}}'
unset HPO_CI_EVENT RUN_PART SLOW    # with HPO_CI_EVENT=pull_request run.sh would skip stress.py and sample cases
```
   - PART a: `HPO_FAST_SHARD=1/6 ./tests/run.sh` (stress.py and the lines that always run). Nothing else may run on the box meanwhile. If stress.py fails, run it once more ALONE under `python3 tests/gate_lock.py take --label ciproxy` and report both rcs; the second one counts. After run.sh has ended: `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs`, `node tools/policy/brief_lint.mjs`, `python3 tests/closure.py no-copies`.
   - PART b: `HPO_FAST_SHARD=2/6 ./tests/run.sh` (tests/entities.py alone)
   - PART c: `HPO_FAST_SHARD=3/6 ./tests/run.sh` (tests/features.py alone)
   - PART d: `HPO_FAST_SHARD=4/6 ./tests/run.sh`
   - PART g: `HPO_FAST_SHARD=5/6 ./tests/run.sh`
   - PART h: `HPO_FAST_SHARD=6/6 ./tests/run.sh`
   - PARTS e and i: the instrument self-tests that `tools/ci/selftest_scope.py` selects for the diff BASE..BATCH (read its --help), the way CI's instrument-self-tests job runs them: each selected step from the worktree's root, exactly as its `run:` block in .github/workflows/governance.yml reads, with one `export RUNNER_TEMP=$(mktemp -d)` for the whole replay. Run the job's own `scope` step first (it writes $RUNNER_TEMP/selftest-scope.txt; without it `prepr` and `beatd` fail for no reason of the tree's), then the step with id `launch`, then the rest. `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES` first. Run app-approval and verdict-bus last, with nothing beside them. A step that fails only because your replay left something out is your replay's fault: fix the replay and run it again. The two parts split the selected steps: number them 1, 2, 3 ... in the order governance.yml lists them, `scope` and `launch` not counted; part e runs the odd numbers, part i the even ones, and BOTH run `scope` and `launch` first. List in RESULT.md the number and name of every step you ran and the total count selected, so that the two lists can be joined.
   - PART f: the `closures` job of .github/workflows/tests.yml. Derive the case and script list the way `closure-scope` does, between BASE and BATCH; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; install strace; `./tests/derive_closures.sh --record-only` (scoped or full exactly as the job selects), then `python3 -u tests/closure.py check --in-dir <dir>` (`--partial` when scoped). Never edit tests/closures.json. It may take hours; never cut it off.
   HARNESS-TIME-BOUND (coordinator 2026-12-23): when the ONLY failing check of tests/harness_headers.py is dev/audit/rounds/round4/D7/sysid_estimator_frontier.py's 240 s cpu bound, run that harness (through harness_headers' own path) on plain BASE and on the merged tree, alternating, three runs each, alone on this box, and list all six cpu times in RESULT.md. That failure then counts as passed, with the bound named on the VERDICT line, when no file the batch changes is in the harness's reach (the files it imports or reads; tests/closures.json), or when the merged runs lie inside main's range plus 10%; otherwise VERDICT: FAIL. Any second failing check makes it an ordinary FAIL.
   The minute a script or step is red, push RESULT.md to PARTREF with `VERDICT: RUNNING red=<script>` and its FAIL lines, then go on; the final RESULT.md replaces it as a child commit. If a script fails, run that script again alone in the same worktree, and once on a plain checkout of BASE, and report all three rcs. If it is red only on the batch, name the pull request in HEADS whose files it points at, and say how you know: that is what lets the batch drop one pull request instead of all. A script that is red on BASE as well counts as failed all the same, with that said beside it.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/PARTREF. Its first lines, in this order:
   batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
   tree=<the tree you tested>
   base=ed93672c04138000de371b57df5c5c09f228bab3
   part=<letter>
   <one line per command: name rc=<n> seconds=<n>; for run.sh also its MODE line and its SHARD line>
   VERDICT: PASS   (only if every rc is 0, or a re-run rule above says it counts as passed: then name the rule on this line)   | FAIL | HEAD-MOVED | SETUP-REFUSED
   Then, for each nonzero rc, its FAIL lines and the last 60 lines of its log (no host paths).
   As your FIRST command run `date -u +%FT%TZ > $HOME/ciproxy-start`; the LAST line of RESULT.md is `METER started=<that UTC> finished=<UTC just before the push> wall_s=<seconds between> logs_bytes=<sum of your logs> model=<your model id>`.
   TOKENS (owner 2026-12-12, the purpose of metering): directly before the METER line write the one line this prints, verbatim, run as your last command before writing RESULT.md (it sums every transcript of this session, subagents included, one count per message id; measured, never estimated; if it errors or finds nothing write `TOKENS unavailable <reason>`):
   `python3 -c 'import json,glob,os;M=[json.loads(l).get("message",dict()) for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"),recursive=True) for l in open(f,errors="ignore") if "usage" in l];U=list(dict((m.get("id"),m["usage"]) for m in M if isinstance(m,dict) and isinstance(m.get("usage"),dict)).values());K=["input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens"];print("TOKENS",*[k+"="+str(sum(u.get(k) or 0 for u in U)) for k in K],"turns="+str(len(U)))'`
5. Every part but f: after your part ref is pushed, save this as a file and run it with bash. The seat that finishes last publishes one result per head; the others print WAIT, and that is right.
```bash
set -u; R=ciproxy/batch-r12-w1b-da7d20be; OUT=$(mktemp -d); ok=1; lines=""
for p in a b c d e g h i; do
  git fetch -q origin "+refs/heads/${R}-${p}:refs/batchres/$p" 2>/dev/null || { echo "WAIT part $p"; ok=0; continue; }
  git show "refs/batchres/${p}:RESULT.md" > $OUT/$p
  grep -qx 'batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22' $OUT/$p && grep -qx 'tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa' $OUT/$p && grep -q '^VERDICT: PASS' $OUT/$p || { echo "NOT PASS part $p"; ok=0; }
  lines="$lines$(printf 'part %s: %s %s' $p "$(git rev-parse refs/batchres/$p)" "$(grep -m1 '^VERDICT' $OUT/$p)")
"
done
[ $ok = 1 ] || exit 0
HEADS='4852 fa69ae2fb1992634530fb69c4fd98d22a882fb55
4851 fbebb2f23b9ffdeac903bdf8ff94e64230599cc0
4857 b570a55da75661b9d9bc6a610a07a7251110a6a1
4842 0cef5d1fad7bce355aee96e1306a54a9d80546cc
4853 27de281a295b5c6eab9898dc1331e1bb68c5778d'
while read -r n h; do
  { echo "head=$h"; echo "target=$h"; echo "main=ed93672c04138000de371b57df5c5c09f228bab3"; echo "merged-tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa"
    echo "batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22 ref=batch/r12-w1b"; echo "VERDICT: PASS"; echo
    echo "Tested once as one tree with these heads:"; echo "$HEADS" | sed 's/^/#/'; echo; echo "$lines"
    echo "Not part of this verdict: the closures job (part f, $R-f)."; } > $OUT/RESULT.md
  b=$(git hash-object -w $OUT/RESULT.md); t=$(printf '100644 blob %s\tRESULT.md\n' $b | git mktree)
  c=$(git commit-tree $t -m "ciproxy result #$n"); f="refs/heads/ciproxy/$n-$(echo $h | cut -c1-8)-r3h"
  git push -q origin "--force-with-lease=${f}:" "${c}:${f}" && echo "PUBLISHED $f"
done <<< "$HEADS"
```
Then stop. A part that is not PASS publishes no per-head result: its own part ref is the signal the orchestrator reads.

PART=i


THIS JOB IS PART i2: A RERUN OF ONE STEP, nothing else. Part i ran and failed app-push (self-test #26) in BATCH and in BASE because the replay kept the two skip
variables set. Do the setup and steps 1 and 2 above, then:
unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES   # before every self-test replay: the owner's skip ruling concerns our own prepr runs, never a self-test; `env | grep PREPR_` must print nothing, and RESULT.md says so
Run only the self-test steps `scope` and `launch` first (as CI orders them), then app-push, in the BATCH worktree; then the same on a plain worktree of BASE.
Publish RESULT.md (same first lines as a part, VERDICT: PASS only if app-push returned 0 in the BATCH worktree, else FAIL with the FAIL text) to
refs/heads/ciproxy/batch-r12-w1b-da7d20be-i2. Do not publish per-head results. Then post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `batch-w1b-i2`