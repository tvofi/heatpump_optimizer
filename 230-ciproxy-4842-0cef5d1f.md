Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for GitHub CI (owner ruling 2026-12-10: the CI queue is starved). You run checks and report; you change NOTHING in the pull request. Never push to the PR branch, never open or comment on a PR, never edit any file you then report on.

The target is named at the END of this prompt: PR (the pull-request number), HEAD (the 40-char head sha), REF (the result ref name, ciproxy/<PR>-<first 8 of HEAD>). Read them there first.
1. `git fetch origin pull/<PR>/head main`. Let LIVE be `git rev-parse FETCH_HEAD` for pull/<PR>/head. If LIVE is HEAD, TESTED=HEAD. Otherwise, if HEAD is an ancestor of LIVE (`git merge-base --is-ancestor HEAD LIVE`) and EVERY commit in `git log --format='%an|%s' HEAD..LIVE --first-parent` reads exactly `github-actions[bot]|ci: merge main` (the merge-main bot; its merges carry main only), then TESTED=LIVE: run every step below at LIVE, not HEAD, and name the result ref ciproxy/<PR>-<first 8 of LIVE> (not REF). In any other case (a non-bot commit, a rewrite, LIVE not descending from HEAD), report VERDICT: HEAD-MOVED with the sha you saw, and stop. Below, HEAD means TESTED.
2. `python3 tests/env_drift.py --install-merge-driver`. Make a worktree at HEAD, then `git merge --no-edit origin/main` (record origin/main's sha as MAIN). On a conflict that the drivers cannot resolve, report VERDICT: CONFLICT with `git diff --name-only --diff-filter=U` and stop.
3. In that merged worktree run, each in the background with its own log and exit code:
   a. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` (with PYTHON set as gate-scoping.md says if needed). Record the `MODE:` line, and every FAIL line.
   b. The instrument self-tests that `tools/ci/selftest_scope.py` selects for this diff (read its --help; run exactly what it selects, the way CI's instrument-self-tests job does).
      Run each selected step from the merged worktree's root, exactly as its `run:` block in .github/workflows/governance.yml reads, with `export RUNNER_TEMP=$(mktemp -d)` set first and no copy of the step into another directory: a step that sources a sibling file (lib.sh, pr_args.sh) must find it at its tracked path. Use ONE RUNNER_TEMP for the whole replay and run the step `Start the five slowest self-tests beside the rest of the job` (id `launch`) FIRST, unconditionally: it writes $RUNNER_TEMP/bg/lib.sh and starts the five slow self-tests (beatd, open-pr, pr-args, prepr, update-pr) whose waiter steps later source that file and read their status. A step that fails only because such a path is missing in your copy is your replay's fault: fix the replay and re-run, never report it.
      Before any self-test step, `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES` in that shell: exported, they make the app-push self-test fail an arm it passes unset.
   c. `python3 tests/structure.py`
   d. `node tools/policy/policy_lint.mjs` and `node tools/policy/brief_lint.mjs`
   e. `python3 tools/audit/seat/merge_train.py owed-reds` (print only, for the record).
   f. `python3 tests/closure.py no-copies` (owner order 2026-12-13).
   A failure caused by the environment, such as a missing tool, is reported as an env failure with its text. `tests/stress.py` measures the machine and is unsound while anything else runs on the box: if it fails, re-run it ALONE once every other check has finished (nothing else running, under `python3 tests/gate_lock.py take --label ciproxy`), and report that alone-run's rc as its result, with both runs' FAIL lines. Never bend a check to make it pass.
   HARNESS-TIME-BOUND (coordinator 2026-12-23): when the ONLY failing check of tests/harness_headers.py is dev/audit/rounds/round4/D7/sysid_estimator_frontier.py's 240 s cpu bound, run that harness (through harness_headers' own path) on plain main and on the merged tree, alternating, three runs each, alone on this box, and list all six cpu times in RESULT.md. That failure then counts as passed, with the bound named on the VERDICT line, when no file the pull request changes is in the harness's reach (the files it imports or reads; tests/closures.json), or when the merged runs lie inside main's range plus 10%; otherwise VERDICT: FAIL. Any second failing check makes it an ordinary FAIL.
   AFTER-THE-GATE (coordinator 2026-12-23): run the app_approve.sh self-test (app-approval) and the verdict bus's self-test (verdict-bus) only AFTER run.sh has finished, never beside it: a child of each has been SIGTERMed (rc 143) in a parallel replay.
   DRAIN-EARLY-LINES (coordinator 2026-12-23): every python test or tool step runs with PYTHONPATH=tests/hastub, as tests/run.sh does. Before run.sh, check the venv in one command (`PYTHONPATH=tests/hastub python3 -c 'import numpy, homeassistant'`; on failure report SETUP-REFUSED at once). Print one early result line as each step ends (`STEP <name> rc=<n> <seconds>s`), and stop on a setup fault instead of running on.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/REF (`git push origin <commit>:refs/heads/REF`). RESULT.md has these lines first, in this order:
   head=<TESTED>
   target=HEAD
   main=<MAIN sha>
   merged-tree=<git rev-parse HEAD^{tree} of the merged worktree>
   run.sh rc=<n> <the MODE line>
   selftests rc=<n> <the scripts run>
   structure rc=<n>
   policy_lint rc=<n> brief_lint rc=<n>
   closure-no-copies rc=<n>
   VERDICT: PASS   (only if every rc above is 0)   | FAIL | CONFLICT | HEAD-MOVED | SETUP-REFUSED
   After those lines: for each nonzero rc, the last 60 lines of its log.
   METERING (owner 2026-12-12): as your FIRST command run `date -u +%FT%TZ > $HOME/ciproxy-start`; the LAST line of RESULT.md is `METER started=<that UTC> finished=<UTC just before the push> wall_s=<seconds between> logs_bytes=<sum of the byte sizes of every log you wrote in step 3> model=<your model id>` (the model id is not secret: write it, e.g. claude-haiku-5-5).
   TOKENS (owner 2026-12-12, the purpose of metering): directly before the METER line write the one line this prints, verbatim, run as your last command before writing RESULT.md (it sums every transcript of this session, subagents included, one count per message id; measured, never estimated; if it errors or finds nothing write `TOKENS unavailable <reason>`):
   `python3 -c 'import json,glob,os;M=[json.loads(l).get("message",dict()) for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"),recursive=True) for l in open(f,errors="ignore") if "usage" in l];U=list(dict((m.get("id"),m["usage"]) for m in M if isinstance(m,dict) and isinstance(m.get("usage"),dict)).values());K=["input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens"];print("TOKENS",*[k+"="+str(sum(u.get(k) or 0 for u in U)) for k in K],"turns="+str(len(U)))'`
Push the ref once and stop. Its existence is the signal the orchestrator reads.

TARGET (this seat's own text; everything above is the same for every ci-proxy seat, R11-PROMPT-CACHE order):
PR=4842
HEAD=0cef5d1fad7bce355aee96e1306a54a9d80546cc
REF=ciproxy/4842-0cef5d1f
PR #4842 of tvofi/heatpump_optimizer at head 0cef5d1fad7bce355aee96e1306a54a9d80546cc.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-4842-0cef5d1f`

UNPUSHED HEAD (this overrides step 1): 0cef5d1fad7bce355aee96e1306a54a9d80546cc is deliberately ahead of the pull request's live head. Skip the live-head check, never report HEAD-MOVED, and test exactly 0cef5d1fad7bce355aee96e1306a54a9d80546cc merged with current origin/main (TESTED=0cef5d1fad7bce355aee96e1306a54a9d80546cc); fetch it with `git fetch origin batch/r12-t3b`. Write the full result. The head that is later pushed to the pull request must be this exact sha.