Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for GitHub CI, NARROW. The stand-in at 2200b5f6a45ea9f5b848003c0a8a43ac10adabd1 (ref ciproxy/4840-2200b5f6) failed; the new head adds a repair to tests/entities.py (and merges of main, if any). You re-check what that repair can reach and what failed; everything else carries. You change NOTHING in the pull request.

PR=4840
HEAD=7befffc4e142e6b591edacee09330d0a9929ff1e
REF=ciproxy/4840-7befffc4

1. `git fetch origin pull/4840/head main 2200b5f6a45ea9f5b848003c0a8a43ac10adabd1 refs/heads/ciproxy/4840-2200b5f6`. If the live head is not HEAD, report VERDICT: HEAD-MOVED. Read `git show FETCH_HEAD:RESULT.md` of the old stand-in and list every check that failed there.
2. Prove the delta: `git diff --name-only 2200b5f6a45ea9f5b848003c0a8a43ac10adabd1 HEAD` shows tests/entities.py (and the delivery row), apart from files that came in from main (name those). Anything else of the pull request's own: VERDICT: FAIL.
3. In a worktree at HEAD with origin/main merged (`python3 tests/env_drift.py --install-merge-driver`, `git merge --no-edit origin/main`; record MAIN): run `python3 tests/entities.py`, `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs`, `python3 tests/closure.py no-copies`, and EVERY check the old stand-in listed as failed, each with its rc.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/ciproxy/4840-7befffc4. First lines, in this order:
   head=7befffc4e142e6b591edacee09330d0a9929ff1e
   target=7befffc4e142e6b591edacee09330d0a9929ff1e
   main=<MAIN sha>
   merged-tree=<git rev-parse HEAD^{tree}>
   entities rc=<n>
   structure rc=<n>
   policy_lint rc=<n>
   closure-no-copies rc=<n>
   previously-failed: <name rc=n ...>
   VERDICT: PASS   (only if every rc above is 0, the delta proof holds and the old stand-in had no other failure)   | FAIL | CONFLICT | HEAD-MOVED | SETUP-REFUSED
   For each nonzero rc, the last 60 lines of its log (no host paths).
   METERING (owner 2026-12-12): as your FIRST command run `date -u +%FT%TZ > $HOME/ciproxy-start`; the LAST line of RESULT.md is `METER started=<that UTC> finished=<UTC just before the push> wall_s=<seconds between> logs_bytes=<sum of the byte sizes of every log you wrote in step 3> model=<your model id>` (the model id is not secret: write it, e.g. claude-haiku-5-5).
   TOKENS (owner 2026-12-12, the purpose of metering): directly before the METER line write the one line this prints, verbatim, run as your last command before writing RESULT.md (it sums every transcript of this session, subagents included, one count per message id; measured, never estimated; if it errors or finds nothing write `TOKENS unavailable <reason>`):
   `python3 -c 'import json,glob,os;M=[json.loads(l).get("message",dict()) for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"),recursive=True) for l in open(f,errors="ignore") if "usage" in l];U=list(dict((m.get("id"),m["usage"]) for m in M if isinstance(m,dict) and isinstance(m.get("usage"),dict)).values());K=["input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens"];print("TOKENS",*[k+"="+str(sum(u.get(k) or 0 for u in U)) for k in K],"turns="+str(len(U)))'`
Push the ref once and stop. Its existence is the signal the orchestrator reads.


Comms topic `ciproxy-4840-7befffc4`