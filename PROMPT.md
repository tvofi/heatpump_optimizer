CLOUD FIXER seat for PR #4132 of tvofi/heatpump_optimizer, at head 9ce0619f9e7e13c439eec018dfe37e37c2618e32. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-docs-supported-installs
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 9ce0619f9e7e13c439eec018dfe37e37c2618e32 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-docs-supported-installs before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-docs-supported-installs, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-docs-supported-installs, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-docs-supported-installs, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-docs-supported-installs <body.md>`, which pushes refs/heads/handoff-body/r11-docs-supported-installs; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-docs-supported-installs`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-docs-supported-installs names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-docs-supported-installs and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output. A diff under `custom_components/` is checked under every kernel CI draws, not only the pinned one: run its killing checks with `bash tools/audit/seat/cloud-setup.sh --kernels <command>` and read its `red on` list. Never end your turn on a wait handed to a background task or subagent: wait in the foreground, bounded, re-checking the condition, and push a ref (your return or your stop channel) before the session can end.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-docs-supported-installs and refs/heads/handoff-wip/r11-docs-supported-installs-body. Never work around a hook or a refusal; stop by your role's stop channel.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
REPAIR of open PR #4132 (fix/r11-docs-supported-installs, group R11-DOCS-SUPPORTED-INSTALLS, critical path), at head 9ce0619f9e7e13c439eec018dfe37e37c2618e32. Cut your worktree from that head, not from main. Your handoff to handoff/r11-docs-supported-installs must descend from it.

The dispatcher refuses this head: "REPAIR-OWED ... (cause: red-introduced): governance / instrument-self-tests=introduced". The red is this PR's own. Evidence, verbatim:

1. Job 145904348092 (governance / instrument-self-tests), step `python3 -I tools/audit/enumerate.py --self-test`:
```
Traceback (most recent call last):
  File "tools/audit/enumerate.py", line 1464, in <module>
    sys.exit(main())
  File "tools/audit/enumerate.py", line 1447, in main
    return self_test()
  File "tools/audit/enumerate.py", line 1191, in self_test
    ls = run(u, live, **opt)
  File "tools/audit/enumerate.py", line 868, in run
    lines = joined(name, sorted(_dedupe(UNIVERSES[name](Path(repo), **kw))), ledger)
  File "tools/audit/enumerate.py", line 835, in d12installs
    return [f"installs {r['id']}\t{c}={v}" for r, cells in si_cells(repo)[2] for c, v in cells.items()]
  File "tools/audit/enumerate.py", line 798, in si_cells
    reg, spec, rows = si_load(repo)
  File "tools/audit/enumerate.py", line 761, in si_load
    spec = {"base": keys(reg["base"]), "levels": {l: keys(v) for l, v in reg["control"]["levels"].items()},
  File "tools/audit/enumerate.py", line 760, in <lambda>
    keys = lambda d: {si_key(mod, k): v for k, v in d.items()}
  File "tools/audit/enumerate.py", line 669, in si_key
    v = getattr(mod("const"), name, None)
  File "tools/audit/enumerate.py", line 624, in <lambda>
    return lambda m: importlib.import_module(f"heatpump_optimizer.{m}")
  File "<python3.14 stdlib>/importlib/__init__.py", line 88, in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
  File "<frozen importlib._bootstrap>", line 1406, in _gcd_import
  File "<frozen importlib._bootstrap>", line 1371, in _find_and_load
  File "<frozen importlib._bootstrap>", line 1314, in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 491, in _call_with_frames_removed
  File "<frozen importlib._bootstrap>", line 1406, in _gcd_import
  File "<frozen importlib._bootstrap>", line 1371, in _find_and_load
  File "<frozen importlib._bootstrap>", line 1342, in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 938, in _load_unlocked
  File "<frozen importlib._bootstrap_external>", line 759, in exec_module
  File "<frozen importlib._bootstrap>", line 491, in _call_with_frames_removed
  File "custom_components/heatpump_optimizer/__init__.py", line 23, in <module>
    from homeassistant.config_entries import ConfigEntry
  File "tests/hastub/homeassistant/config_entries.py", line 47, in <module>
    import voluptuous as vol
ModuleNotFoundError: No module named 'voluptuous'
```
(The check_scopes "FAIL D1 / FAIL D2 mode=cells" lines in the same job are that step's deliberate perturbations. It ends "SELF-TEST passed (every perturbed scope refused)", so they are not the red.)

2. This PR's diff to tools/audit/enumerate.py (`git diff <merge-base>...41b76d6d -- tools/audit/enumerate.py`, diff lines +70 and +114):
```
+        if p not in sys.path:
+            sys.path.insert(0, p)
+    return lambda m: importlib.import_module(f"heatpump_optimizer.{m}")
+
+
+
+
+def si_key(mod, name):
+    v = getattr(mod("const"), name, None)
+    if not isinstance(v, str):
+        raise Refuse(f"{INSTALLS}: {name} is no const.py key")
+    return v
```

3. origin/main's tools/audit/enumerate.py has 0 `import_module(f"heatpump_optimizer` lines. The integration import is new in this PR. It loads custom_components/heatpump_optimizer/__init__.py, then the homeassistant hastub, then voluptuous, which the governance job does not install.

The fix: keep tools/audit/enumerate.py stdlib-only. Load const.py by file path (importlib.util.spec_from_file_location on custom_components/heatpump_optimizer/const.py, without importing the package __init__), or read the CONF_* names from const.py by AST. NEVER add voluptuous or any requirement to the job. Every other part of this PR stays as it is, and you do not pick up this group's pending carries.

Prove it: `python3 -I tools/audit/enumerate.py --self-test` in a bare python3 (no venv, no integration requirements installed) FAILS with the ModuleNotFoundError at 9ce0619f and PASSES at your head. `tools/audit/enumerate.py d12-installs` must still produce the same table as at 9ce0619f; show it byte-identical or name each difference.

Body: keep the live PR body (its carries are landed; do not re-route them). Add a `## Red checks` line for `governance / instrument-self-tests` (job 145904348092). Name the cause, a new integration import in an instrument the governance job runs stdlib-only. Name the cheaper detector: `python3 -I tools/audit/enumerate.py --self-test` in a bare python3 before handoff, which scoped prepr (PREPR_SKIP_CODE/CLOSURES) does not run. Add a `## Head` delta for re-review from 9ce0619f.

Do not merge main unless `git merge-tree --write-tree origin/main HEAD` shows a real conflict. Prepr is scoped only: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1, plus `python3 tests/doc_claims.py` and the bare self-test above. Pin the seat identity hpo-fixer, 70032254+tvofi@users.noreply.github.com, before any commit.
