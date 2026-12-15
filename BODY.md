Owner-requested Antigravity workspace adoptions under `.agents/` (`R11-ANTIGRAVITY-PORTS`). Generates `.agents/skills/steward/SKILL.md`, a prompt-cache-stable lazy `.agents/skills/policy-rules/SKILL.md` index (zero always-on `.agents/rules/*.md`, zero volatile SHAs or timestamps), and `.agents/hooks.json` mapped from `.claude/settings.json` (flat handler arrays for `SessionStart`/`Stop` and Antigravity edit/bash matchers for `PreToolUse`, backed by `tools/policy/agy_hook_bridge.py` with the `StopHookResult` schema `{"decision": "continue", "reason": ...}` on `rc == 2` only and `{}` on `rc != 2`), plus policy, layout, closure, CODEOWNERS, and hook guard wiring.

## Head

e85febc9440a7ad2c55cce7b28c68c73ea0ccf9e

Measured at `2026-12-15T08:45:30Z` after merging `origin/main` `9974b1aa4bf608c89dd190d6f73720096d066bcb` cleanly (`git merge-tree --write-tree` exited `0`) over `b9e1070bf9380f7bc7bfa0446d6520abe4185544` and `e6a85aa956a3efe379b85c9e3c01998204de8c3b`, resolving all Round-2 review blocks from `d2133d44a5829dd73565fd9230bab2d6170412ed`:
1. `tools/policy/agy_hook_bridge.py` `main(argv)`: dispatches `argv == ["--self-test"]` first (before any `len(argv)` check), rejects unrecognized `--*` flags (including `--self-test` with extra args) with exit code `2`, empty stdout, and option name on `stderr`, and removes the redundant `print("{}", flush=True)` / `sys.stdout.flush()` teardown lines while returning `0` explicitly (`558 RETURN_DEL` is now pinned by `_main_io` assertions).
2. `tools/policy/agy_hook_bridge.py` `_self_test()` (`76 passed, 0 failed`): exercises `main()` fail-open fallback (`{"decision": "allow"}` on `pre-bash`/`pre-edit`, `{}` on `stop`/`session-start`) when `handle_event` raises (`RuntimeError` on `~nonexistent_hpo_user_999` `expanduser()`, `ValueError` on NUL `"a\x00b"` `resolve()`) and via live CLI subprocesses on invalid UTF-8 `b"\xff\xfe"` stdin, pins empty `argv` returning `(0, "{}\n", "")`, pins `--bogus` and `["--self-test", "x"]` exiting `2` with stderr naming the flag, and runs a nested `--self-test` subprocess (`HPO_AGY_BRIDGE_NESTED_SELFTEST=1`) proving a failed case exits `1` and reports all executed cases.

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --cmd "python3 -I tools/policy/agy_hook_bridge.py --self-test" --mutant "tools/policy/agy_hook_bridge.py:27 GUARD_OFF" --mutant "tools/policy/agy_hook_bridge.py:170 CONST_SWAP" --mutant "tools/policy/agy_hook_bridge.py:547 GUARD_OFF" --mutant "tools/policy/agy_hook_bridge.py:549 GUARD_OFF" --mutant "tools/policy/agy_hook_bridge.py:556 STMT_DEL" --mutant "tools/policy/agy_hook_bridge.py:558 RETURN_DEL"`:
  - `PROOF tools/policy/agy_hook_bridge.py:27 GUARD_OFF: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:170 CONST_SWAP: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:547 GUARD_OFF: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:549 GUARD_OFF: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:556 STMT_DEL: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:558 RETURN_DEL: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
- All `15/15` mutants inside `main()` (`tools/policy/agy_hook_bridge.py` lines `547-558`) returned `PROOF` under `mutant_run.py --probe --cmd "python3 -I tools/policy/agy_hook_bridge.py --self-test"` (plus `101/101` mutants in lines `24-174` killed at Round 2, unchanged since `d2133d44a582`).
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --scope changed --base origin/main`: `PIN KILLED -- 0 new unpinned site(s) against 9974b1aa4bf608c89dd190d6f73720096d066bcb to drive`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 9974b1aa4bf6 (a data-file read is not seen)`.

## Null control

- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`; `node tools/policy/rules_sync.mjs --self-test`: `17 passed, 0 failed`.
- `python3 -I tools/policy/agy_hook_bridge.py --self-test`: `76 passed, 0 failed` (allows `kill 1234`, allows `README.md`, emits `{}` when `stop-selfcheck` exits `0`/`1`/`3`, fails open to `{"decision": "allow"}` / `{}` on malformed JSON, invalid UTF-8 `b"\xff\xfe"`, and unresolvable `cwd`, emits `{}` on empty `argv`, refuses `--*` flags with exit `2`).
- `bash .claude/hooks/pre-edit.sh --self-test`: `28 passed, 0 failed` (allows `.agents/notes.md` while refusing `.agents/skills/*` and `.agents/hooks.json`).
- `node tools/policy/policy_lint.mjs`, `--budgets`, and `--hooks`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 96 error(s) hold 280 pins across 12 check classes`, `HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`.
- `python3 -I tools/pr/outside.py --self-test`: `outside self-test: 266 checks, 0 failed`.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)`.
- `PYTHONPATH=tests/hastub python3 tests/layout.py --guard --base origin/main` (`layout: GUARD: 0 refusal(s) against 9974b1aa4bf6`) and `--self-test` (`layout self-test: ok`).
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: `ok coverage tracked=21019 in_universe=2002 excluded=19017 unclassified=0` (D5 `s5`/`s8` and D6 `s2` over `4500` `max_units` pre-existed on `origin/main`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1111 line(s) added since 9974b1aa4bf6 judged, 0 refused`.

## Figures

- `python3 -I tools/policy/agy_hook_bridge.py --self-test`: `76 passed, 0 failed`
- `node tools/policy/rules_sync.mjs --self-test`: `17 passed, 0 failed`
- `bash .claude/hooks/pre-edit.sh --self-test`: `28 passed, 0 failed`
- `python3 -I tools/pr/outside.py --self-test`: `266 checks, 0 failed`
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 metrics match `tests/structure_budgets.json`, zero budget raises)
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py --base origin/main`: `comment_ratchet: OK` (`long_units_base=2261`, `long_units_head=2261`)
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `174 self-testing, 174 wired, 0 unwired`
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: scoped body/contract pass (`agy_hook_bridge.py --self-test`, `mutant_run.py --probe`, `policy_lint.mjs`, `rules_sync.mjs`, `structure.py`, `typing_ruler.py`, `layout.py`, `outside.py` ran directly locally; full `instrument-self-tests` runs on GitHub Actions CI)

## Red checks

none (scoped `prepr.sh` ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; direct `agy_hook_bridge.py --self-test`, `mutant_run.py --probe`, `policy_lint.mjs`, and `rules_sync.mjs` passed locally, and GitHub Actions CI covers full `governance / instrument-self-tests`)

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on GitHub before merge (diff updates `AGENTS.md`, `tests/layout.json`, `tests/layout.py`, `.github/CODEOWNERS`, `.github/workflows/governance.yml`, `.agents/`, and `tools/policy/`).

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
