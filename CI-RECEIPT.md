PR: #0
Head: 627b671c1ad295a22e584397fd510b0ee17b2988
Status: FAIL
Checks: install_replay_selftest,structure,closure_no_copies,mutation,run_sh_auto,selftest_wiring,policy_lint,rules_sync,brief_lint
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Gate-Status: FAIL
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation
Selftest-Status: PASS
bus-nonce: 627b671c

## Scoped CI Proxy Receipt (`r12-post1500-w3-ci-install-replay-carries`)

- Ref: `refs/heads/handoff/r12-install-replay-carries`
- Head: `627b671c1ad295a22e584397fd510b0ee17b2988`
- Main / Merge-Base: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- Changed files (`3`): `dev/audit/config/bundles.json`, `tests/entities.py`, `tools/replay/install_replay.py`
- `Gate-Status`: `FAIL` (`tests/entities.py` in `tests / fast (3.14, 2/4)` exited `1` with `3 of 3489 ENTITY CHECKS FAILED`: 2 shallow-clone `updated-for` ancestor checks on `2a16b5437bd0654ea5448c16c8af82af3ab7ed5e`, plus 1 pre-existing barrier docstring mismatch on `tests/coverage_ratchet.py` inherited from `5316ce35843dce194572cc44c6ccf5796ab4b40a` commit `e287af2b2d`; all 5 `install replay:` checks in `tests/entities.py` and all other scoped scripts passed)
- `Selftest-Status`: `PASS` (`tools/replay/install_replay.py --self-test` passed all `31` checks; `selftest_wiring.py --check` passed; `policy_lint`, `rules_sync`, and `brief_lint` passed)
- Overall `Status`: `FAIL`

## Check Results

| Check | Command | Exit Code | Summary | Log |
|---|---|---|---|---|
| `install_replay_selftest` | `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --self-test` | `0` | `ALL 31 install replay checks PASSED` | `logs/install_replay_selftest.log` |
| `structure` | `python3 tests/structure.py` | `0` | `30` `ok` lines; `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `mutation` (`tests / mutation`) | `python3 tests/mutation_table.py --scope changed --base 5316ce35843dce194572cc44c6ccf5796ab4b40a --max 0` | `0` | `247 unpinned site(s) of 11827 candidate sites, 247 at the ratchet base`; `MUTATION TABLE PASSED (empty scope)` | `logs/mutation.log` |
| `run_sh_auto` (`tests / fast (3.14, 1/4..4/4)`) | `GATE_SCOPE=auto GATE_SCOPE_BASE=5316ce35843dce194572cc44c6ccf5796ab4b40a GOLDEN_MODE=drift GOLDEN_REF=5316ce35843dce194572cc44c6ccf5796ab4b40a RUN_PART=fast bash tests/run.sh` | `1` | `MODE: SCOPED -- 4 script(s) run, 40 scoped out`; `env_drift --claims-only` `ok` (`0s`), `closure.py selftest` `ok` (`6s`, `ALL 137 closure shrink pins PASSED`), `entities.py` `FAILED` (`1147s`, `3 of 3489 ENTITY CHECKS FAILED`: 2 shallow-clone `updated-for` + 1 pre-existing `tests/coverage_ratchet.py` barrier mismatch), `doc_claims.py` `ok` (`349s`), `class_ratchet.py` `ok` (`94s`, `ALL 490 checks PASSED`), `layout.py` `ok` (`8s`), `harness_headers.py` `ok` (`174s`, `ALL 120 HARNESS HEADER CHECKS PASSED`); `1 TEST SCRIPT(S) FAILED` | `logs/run_sh_auto.log` |
| `selftest_wiring` (`--check`) | `python3 -I tools/audit/seat/selftest_wiring.py --check` | `0` | `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
| `selftest_scope` (`select`) | `python3 -I tools/ci/selftest_scope.py select --base 5316ce35843dce194572cc44c6ccf5796ab4b40a` | `0` | `MODE: SCOPED -- 35 step(s) run` | `logs/selftest_scope.log` |
| `policy_lint` (`--budgets`) | `node tools/policy/policy_lint.mjs --budgets` | `0` | `always-loaded: ~3595 tokens`; `corpus: ~71246 tokens`; all caps within working band | `logs/policy_lint.log` |
| `rules_sync` (`--check`) | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `brief_lint` | `node tools/policy/brief_lint.mjs` | `0` | `0` errors; `LEGACY-CONTROL`, `LEGACY-LISTED-CLEAN`, `TREEREV`, `PLAYBOOK`, `REPIN` `ok` | `logs/brief_lint.log` |
