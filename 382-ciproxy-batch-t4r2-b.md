Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat, one part of a BATCH test. Never send push notifications. Write no tool footer, no Co-Authored-By or session trailer and no session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push your part's result ref with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for GitHub CI on one BATCH TREE: 10 pull requests merged together, tested once as one tree. Six seats share the work; you do only the part named on the last line (PART=a..f). You change NOTHING in any pull request: never push to a pull request branch or to batch/, never open or comment on one, never edit a file you then report on.

BATCH=217e3f6631356193cc6ac92c78fe913921c320fa
BASE=3938f8d7d18771a3200b4f18f1765b1f9e280caf
TREE=4dc75788c910e859a862b399deafe151bcb149c7
PARTREF=ciproxy/batch-r12-t4-217e3f66-<your part letter>
HEADS (pull request, head):
#4874 0279b5fcaf6012156a0341496c060f871e64d582
#4831 be04001e97984e912d519e97ac780aefd1b265ef
#4870 ceeb7b06f12f903e134e3c4715a27f022918cd9e
#4782 7ab681e1b1648a812919694762091d2d5f2e66c7
#4875 20caafb04d3163c9d53a366e31736fb579e62306
#4840 7befffc4e142e6b591edacee09330d0a9929ff1e
#4862 9f36712654179a20f8358f2a483fca6d030d121d
#4863 1cd150a9b167dc00f9f3209c9f2031834d5a283d
#4868 1b20c91bcd978a9eee929cf208cd6443942482a3
#4869 3622752e77969772d3a72e20a5174f9040053948

WHAT THESE HEADS ARE. This is the tooling batch. #4874, #4875, #4840, #4862, #4863, #4868 and #4869 are pull request heads as they are. #4831, #4870 and #4782 are the pull request's own head with main or the heads below it merged in and the conflicts resolved; some are NOT yet pushed to the pull request branches. Some reviews are still running, and that is intended: this test runs beside them.

NO KNOWN RED. #4874 repairs the class ratchet, so tests/class_ratchet.py must pass here with N-swallowed-failure at 54. Any failing class is news: name it on the VERDICT line.

VERSION CHECKS. PART a adds, after run.sh: `python3 tests/env_drift.py --claims-only <BASE>`. The part whose shard holds tests/entities.py must quote that script's first and last line in RESULT.md; if it was scoped out there, run `python3 tests/entities.py` on its own.

PINS. #4782 changes tests/requirements-ci.txt and tests/requirements-typing.txt, and no shard installs either. PART e adds two steps at the very end, both from the worktree's root, with the Python versions the jobs use:
1. The `typing` job of .github/workflows/tests.yml (python 3.14): its "Install the pinned toolchain" step and its "Run the ruler" step, exactly as written. Report both rcs and the ruler's three numbers. The lock raises habluetooth to 9.0.0 and hass-nabucasa to 2.10.0, so if the ruler fails, say which package the message points at.
2. In a fresh virtual environment, the job's own install command for tests/requirements-ci.txt, then `pip check`. Report both; `pip check` alone does not make the part red if BASE's file gives the same lines.

CLOSURES. #4870's closures job was red on GitHub because `inert_reads` for tests/class_ratchet.py missed files its new enumerators open. 35 entries are added here. PART f: if any read is still unrecorded, list every file it prints.

1. `git fetch origin refs/heads/batch/r12-t4`. The fetched sha must be BATCH, else push your part's result with VERDICT: HEAD-MOVED and stop. Make a detached worktree at BATCH. `git rev-parse HEAD^{tree}` must be TREE. Do NOT merge main in: pull requests of this batch are landing on main while you test, and the tree under test must be the same in all six seats. Wherever a command wants a base, use BASE, never origin/main.
2. In that worktree, at once: `python3 tests/env_drift.py --install-merge-driver`, then `PYTHONPATH=tests/hastub python3 -c 'import numpy, homeassistant'`. If that import fails, push VERDICT: SETUP-REFUSED immediately. Every python test or tool step runs with PYTHONPATH=tests/hastub. Print one line as each step ends (`STEP <name> rc=<n> <seconds>s`) and send it in your next heartbeat, so a red is known the minute it exists. Run nothing outside your part.
3. Your part. The four gate shards use run.sh's own shard mechanism with one fixed plan, so every script of the scoped gate runs in exactly one of them. In parts a, b, c and d first run:
```bash
export GATE_SCOPE=auto GATE_SCOPE_BASE=3938f8d7d18771a3200b4f18f1765b1f9e280caf GOLDEN_MODE=drift GOLDEN_REF=3938f8d7d18771a3200b4f18f1765b1f9e280caf
export HPO_FAST_PLAN='{"n":4,"s":{"tests/arch_score.py":4,"tests/arch_score_head.py":4,"tests/assistant.py":2,"tests/backtest.py":3,"tests/block_duty.py":2,"tests/boost_drift_replay.py":4,"tests/boost_duration.py":4,"tests/card.mjs":4,"tests/card_drift.mjs":4,"tests/case_select.py":4,"tests/class_ratchet.py":4,"tests/closure.py":4,"tests/config_flow_steps.py":4,"tests/cycle_lane.py":4,"tests/debug_collect.py":2,"tests/deployment_shape.py":3,"tests/doc_claims.py":3,"tests/edge.py":2,"tests/entities.py":2,"tests/env_drift.py":3,"tests/features.py":3,"tests/features_actuation.py":3,"tests/features_cycle.py":3,"tests/features_dhw.py":2,"tests/features_inputs.py":4,"tests/features_model.py":3,"tests/features_plan.py":4,"tests/features_surface.py":4,"tests/finite_boundary.py":3,"tests/frontend.py":2,"tests/golden.py":4,"tests/guard_pins.py":3,"tests/ha_contract.py":3,"tests/harness_headers.py":3,"tests/layout.py":2,"tests/manual_plan.py":3,"tests/md_tables.mjs":4,"tests/open_meteo.py":2,"tests/optimality.py":4,"tests/plan_view.py":4,"tests/rolling.py":4,"tests/setup_qa_render.mjs":4,"tests/solar_alignment.py":2,"tests/stress.py":1,"tests/structure.py":4,"tests/typing_ruler.py":4,"tests/validate.py":2,"tests/wood_advisor.py":3}}'
unset HPO_CI_EVENT RUN_PART SLOW    # with HPO_CI_EVENT=pull_request run.sh would skip stress.py and sample cases
```
   - PART a: `HPO_FAST_SHARD=1/4 ./tests/run.sh` (stress.py and the lines that always run). Nothing else may run on the box meanwhile. If stress.py fails, run it once more ALONE under `python3 tests/gate_lock.py take --label ciproxy` and report both rcs; the second one counts. After run.sh has ended: `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs`, `node tools/policy/brief_lint.mjs`, `python3 tests/closure.py no-copies`.
   - PART b: `HPO_FAST_SHARD=2/4 ./tests/run.sh`
   - PART c: `HPO_FAST_SHARD=3/4 ./tests/run.sh`
   - PART d: `HPO_FAST_SHARD=4/4 ./tests/run.sh`
   - PART e: the instrument self-tests that `tools/ci/selftest_scope.py` selects for the diff BASE..BATCH (read its --help), the way CI's instrument-self-tests job runs them: each selected step from the worktree's root, exactly as its `run:` block in .github/workflows/governance.yml reads, with one `export RUNNER_TEMP=$(mktemp -d)` for the whole replay. Run the job's own `scope` step first (it writes $RUNNER_TEMP/selftest-scope.txt; without it `prepr` and `beatd` fail for no reason of the tree's), then the step with id `launch`, then the rest. `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES` first. Run app-approval and verdict-bus last, with nothing beside them. A step that fails only because your replay left something out is your replay's fault: fix the replay and run it again.
   - PART f: the `closures` job of .github/workflows/tests.yml. Derive the case and script list the way `closure-scope` does, between BASE and BATCH; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; install strace; `./tests/derive_closures.sh --record-only` (scoped or full exactly as the job selects), then `python3 -u tests/closure.py check --in-dir <dir>` (`--partial` when scoped). Never edit tests/closures.json. It may take hours; never cut it off.
   HARNESS-TIME-BOUND (coordinator 2026-12-23): when the ONLY failing check of tests/harness_headers.py is dev/audit/rounds/round4/D7/sysid_estimator_frontier.py's 240 s cpu bound, run that harness (through harness_headers' own path) on plain BASE and on the merged tree, alternating, three runs each, alone on this box, and list all six cpu times in RESULT.md. That failure then counts as passed, with the bound named on the VERDICT line, when no file the batch changes is in the harness's reach (the files it imports or reads; tests/closures.json), or when the merged runs lie inside main's range plus 10%; otherwise VERDICT: FAIL. Any second failing check makes it an ordinary FAIL.
   If a script fails, run that script again alone in the same worktree, and once on a plain checkout of BASE, and report all three rcs. If it is red only on the batch, name the pull request in HEADS whose files it points at, and say how you know: that is what lets the batch drop one pull request instead of all. A script that is red on BASE as well counts as failed all the same, with that said beside it.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/PARTREF. Its first lines, in this order:
   batch=217e3f6631356193cc6ac92c78fe913921c320fa
   tree=<the tree you tested>
   base=3938f8d7d18771a3200b4f18f1765b1f9e280caf
   part=<letter>
   <one line per command: name rc=<n> seconds=<n>; for run.sh also its MODE line and its SHARD line>
   VERDICT: PASS   (only if every rc is 0, or a re-run rule above says it counts as passed: then name the rule on this line)   | FAIL | HEAD-MOVED | SETUP-REFUSED
   Then, for each nonzero rc, its FAIL lines and the last 60 lines of its log (no host paths).
   As your FIRST command run `date -u +%FT%TZ > $HOME/ciproxy-start`; the LAST line of RESULT.md is `METER started=<that UTC> finished=<UTC just before the push> wall_s=<seconds between> logs_bytes=<sum of your logs> model=<your model id>`.
   TOKENS (owner 2026-12-12, the purpose of metering): directly before the METER line write the one line this prints, verbatim, run as your last command before writing RESULT.md (it sums every transcript of this session, subagents included, one count per message id; measured, never estimated; if it errors or finds nothing write `TOKENS unavailable <reason>`):
   `python3 -c 'import json,glob,os;M=[json.loads(l).get("message",dict()) for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"),recursive=True) for l in open(f,errors="ignore") if "usage" in l];U=list(dict((m.get("id"),m["usage"]) for m in M if isinstance(m,dict) and isinstance(m.get("usage"),dict)).values());K=["input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens"];print("TOKENS",*[k+"="+str(sum(u.get(k) or 0 for u in U)) for k in K],"turns="+str(len(U)))'`
5. Parts a, b, c, d and e: after your part ref is pushed, save this as a file and run it with bash. The seat that finishes last publishes one result per head; the others print WAIT, and that is right.
```bash
set -u; R=ciproxy/batch-r12-t4-217e3f66; OUT=$(mktemp -d); ok=1; lines=""
for p in a b c d e; do
  git fetch -q origin "+refs/heads/${R}-${p}:refs/batchres/$p" 2>/dev/null || { echo "WAIT part $p"; ok=0; continue; }
  git show "refs/batchres/${p}:RESULT.md" > $OUT/$p
  grep -qx 'batch=217e3f6631356193cc6ac92c78fe913921c320fa' $OUT/$p && grep -qx 'tree=4dc75788c910e859a862b399deafe151bcb149c7' $OUT/$p && grep -q '^VERDICT: PASS' $OUT/$p || { echo "NOT PASS part $p"; ok=0; }
  lines="$lines$(printf 'part %s: %s %s' $p "$(git rev-parse refs/batchres/$p)" "$(grep -m1 '^VERDICT' $OUT/$p)")
"
done
[ $ok = 1 ] || exit 0
HEADS='4874 0279b5fcaf6012156a0341496c060f871e64d582
4831 be04001e97984e912d519e97ac780aefd1b265ef
4870 ceeb7b06f12f903e134e3c4715a27f022918cd9e
4782 7ab681e1b1648a812919694762091d2d5f2e66c7
4875 20caafb04d3163c9d53a366e31736fb579e62306
4840 7befffc4e142e6b591edacee09330d0a9929ff1e
4862 9f36712654179a20f8358f2a483fca6d030d121d
4863 1cd150a9b167dc00f9f3209c9f2031834d5a283d
4868 1b20c91bcd978a9eee929cf208cd6443942482a3
4869 3622752e77969772d3a72e20a5174f9040053948'
while read -r n h; do
  { echo "head=$h"; echo "target=$h"; echo "main=3938f8d7d18771a3200b4f18f1765b1f9e280caf"; echo "merged-tree=4dc75788c910e859a862b399deafe151bcb149c7"
    echo "batch=217e3f6631356193cc6ac92c78fe913921c320fa ref=batch/r12-t4"; echo "VERDICT: PASS"; echo
    echo "Tested once as one tree with these heads:"; echo "$HEADS" | sed 's/^/#/'; echo; echo "$lines"
    echo "Not part of this verdict: the closures job (part f, $R-f)."; } > $OUT/RESULT.md
  b=$(git hash-object -w $OUT/RESULT.md); t=$(printf '100644 blob %s\tRESULT.md\n' $b | git mktree)
  c=$(git commit-tree $t -m "ciproxy result #$n"); f="refs/heads/ciproxy/$n-$(echo $h | cut -c1-8)-r9"
  git push -q origin "--force-with-lease=${f}:" "${c}:${f}" && echo "PUBLISHED $f"
done <<< "$HEADS"
```
Then stop. A part that is not PASS publishes no per-head result: its own part ref is the signal the orchestrator reads.

PART=b


End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-batch-t4r2-b`