Replaces the vulnerable `orjson 3.13.0` stanza in `tests/requirements-typing.txt` with the `meteorjson 3.13.0` + `meteorjson-orjson 0.1.0` drop-in replacement already hash-pinned in the lock (installed by `homeassistant` 2026.12.2+; Dependabot alerts #150-#153).

- `tests/requirements-typing.txt`: removes the 60-line `orjson` 3.13.0 stanza (1 pin line + 59 `--hash=sha256:` lines), keeps `meteorjson` 3.13.0 and `meteorjson-orjson` 0.1.0 unchanged, and documents the post-compile strip step in the header comment without `name==` spelling so `dev/audit/harnesses/dependabot_stale_hash.py --tree` stays clean. Every installer of this lock (`tests.yml` `typing` job, `cloud-setup.sh`, `seat_venv.sh`) passes `--require-hashes --no-deps`.
- `tools/audit/prepare_baseline.sh`: reads both `meteorjson` and `meteorjson-orjson` pins from `tests/requirements-typing.txt`, verifies under `-I` that `import orjson` resolves to `meteorjson` at the pinned version with the pinned `meteorjson-orjson` distribution installed, emits a `--require-hashes --no-deps` install command on mismatch, and records the `meteorjson` drop-in state in `BASELINE.md`.
- `tools/audit/seat/cloud-setup.sh`: updates the comment citing `prepare_baseline.sh`'s pin read from `orjson`'s to `meteorjson`'s.

CI caveat: this fix was verified in a throwaway macOS arm64 venv installing the lock's `meteorjson` and `meteorjson-orjson` stanzas with `--require-hashes --no-deps`; CI's Linux `typing` job will verify the full Linux `--require-hashes --no-deps` lock install and `mypy` census once the pull request opens.

## Head

1030d9c7ec88a632c0e89f628b4277aa2bf6fe81

## Mutation proof

Extracted `METEORJSON_PIN=...` through `fi` from `tools/audit/prepare_baseline.sh` at `1030d9c7ec88a632c0e89f628b4277aa2bf6fe81` into a temp script and replaced `if name == "meteorjson":` with `if True:` (dropping the module-identity guard while returning `meteorjson <ver> (meteorjson-orjson 0.1.0)`), then ran it against an interpreter carrying `orjson 3.13.0` (no `meteorjson`):

- Unmutated snippet vs `orjson 3.13.0` venv: `new_vs_orjson_rc=2 msg=refusing: <venv-orjson> resolves import orjson to orjson 3.13.0, tests/requirements-typing.txt pins meteorjson 3.13.0 and meteorjson-orjson 0.1.0`
- Mutated snippet vs `orjson 3.13.0` venv: `mut_vs_orjson_rc=0 msg=` (wrongly accepts `orjson 3.13.0`)

## Null control

- Unmodified `origin/main:tests/requirements-typing.txt` carries `orjson 3.13.0` (`BEFORE_ORJSON_STANZA=60`: 1 pin line + 59 hash lines).
- Unmodified `origin/main:tools/audit/prepare_baseline.sh` lines 186-194 run against the edited lock:
  - `old_vs_mj_rc=2 msg=refusing: <tmp>/v_mj/bin/python has orjson 3.13.0, tests/requirements-typing.txt pins nothing`
  - `old_check_vs_bare_rc=2 msg=refusing: <tmp>/v_bare/bin/python has orjson none, tests/requirements-typing.txt pins nothing`
- Updated `prepare_baseline.sh` snippet across four interpreters:
  - `meteorjson 3.13.0` + `meteorjson-orjson 0.1.0` venv: `new_vs_mj_rc=0`
  - bare venv (no `meteorjson`): `new_vs_bare_rc=2 msg=refusing: <tmp>/v_bare/bin/python resolves import orjson to none, tests/requirements-typing.txt pins meteorjson 3.13.0 and meteorjson-orjson 0.1.0`
  - `meteorjson 3.13.0` only (no `meteorjson-orjson`): `new_vs_mj_only_rc=2 msg=refusing: <tmp>/v_mj_only/bin/python resolves import orjson to none, tests/requirements-typing.txt pins meteorjson 3.13.0 and meteorjson-orjson 0.1.0`
  - `orjson 3.13.0` venv (no `meteorjson`): `new_vs_orjson_rc=2 msg=refusing: <venv-orjson> resolves import orjson to orjson 3.13.0, tests/requirements-typing.txt pins meteorjson 3.13.0 and meteorjson-orjson 0.1.0`

## Figures

- `git show origin/main:tests/requirements-typing.txt | sed -n "/^orjson==/,/[^\\]$/p" | wc -l`: `60`
- `grep -c "^orjson==" tests/requirements-typing.txt`: `0` (`grep -n "orjson=="` matches only lines `1833:meteorjson==3.13.0 \` and `1899:meteorjson-orjson==0.1.0 \`)
- Throwaway venv installing the exact `meteorjson` and `meteorjson-orjson` stanzas from edited `tests/requirements-typing.txt` via `pip install --require-hashes --no-deps -r <req>` (deleted via trap after testing; `orjson` distribution absent, `orjson_dist_present=False`):
  - `python -I -c "import orjson; assert orjson.__name__ == 'meteorjson'; print('isolated:', orjson.__name__, orjson.__version__, orjson.dumps({'a': 1}))"`: `isolated: meteorjson 3.13.0 b'{"a":1}'`
  - `python -I -c "import orjson; print('nan:', repr(orjson.dumps(float('nan'))), 'inf:', repr(orjson.dumps(float('inf'))))"`: `nan: b'null' inf: b'null'` (matches `orjson` semantics; `tests/hastub/homeassistant/helpers/__init__.py`'s `_json_bytes` runs the finite check before delegating to `orjson.dumps`)
  - `hastub` `homeassistant.helpers.json.json_bytes` against `meteorjson`: `hastub_finite: b'{"a":1}'`, `hastub_nonfinite: nan ValueError orjson rejects non-finite floats`, `hastub_nonfinite: inf ValueError orjson rejects non-finite floats`
  - `site-packages/orjson-stubs`: `orjson-stubs: True ['__init__.pyi', 'orjson.pyi']` (`orjson.pyi` re-exports `from meteorjson import *` and `__version__`)
  - `meteorjson_orjson_startup.pth`: `import _meteorjson_orjson; _meteorjson_orjson.install()` (`_OrjsonFinder` inserts at `sys.meta_path[0]`)
- `python3 dev/audit/harnesses/dependabot_stale_hash.py --tree`: `summary tree=worktree files=5 exposed=0` (exit 0); `--self-test`: `self-test OK`
- `python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` and `ALL 9 typing-ruler checks PASSED` (with `HPO_TYPING_PYTHON` set; measured before the 1-line refusal-message wording edit in `prepare_baseline.sh`, which `typing_ruler.py` does not read)
- `bash tools/audit/seat/seat_venv.sh --self-test`: `seat_venv self-test: 32 checks, 0 failed`
- `node tools/policy/check-wave-script.mjs`: `310 passed, 0 failed`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 4 script(s) run, 40 scoped out.` (`tests/entities.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/typing_ruler.py`)
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: `env_drift.py --claims-only` ok (1s), `plan_view.py` ok (5s), `closure.py selftest` ok (10s), `card.mjs` ok (871s); stopped `entities.py` after 2h17m under host load 55 and re-ran `PYTHONPATH=tests/hastub python3 -u tests/entities.py` directly: `2 of 3253 ENTITY CHECKS FAILED` (both Linux-only checks under `## Red checks`).
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` (stopped in `ci_predict.py` / `policy_lint_envmatrix.mjs` after shape 1 took 66 min locally): passed `body path`, `merge-base`, `transport`, `gate mode` (`MODE: SCOPED`), `policy_lint` (1007s), `rules_sync`, `fragments` (9s), `hooks` (32s), `codeowners_gap` (8s), `machinery ratchet` (104s), `brief_lint` (2714s), `agreement lane` (240s), `temp paths` (17s), `ref privacy` (23s), `shell hazard`, `inline walks` (17s), `pinned graders` (3s), `wave-script` (5s, `310 passed, 0 failed`), `no version edit`, `claim files` (`byte-identical to origin/main`), `claims hygiene` (3s); skipped `mutants`, `field coverage`, `register check`, `self-test`, `closures`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`: `PRE-PR: 1030d9c7ec88a632c0e89f628b4277aa2bf6fe81 00000000000000000 rc=0 elapsed=1032s` (`merged structure` ok, `ci predict` ok against `d7de0b05fb22`, `layout guard` ok, `preflight` ok, `pr-body` 0 errors, `figures` 15 resolved / 3 not verified / 0 refused, `figure blocks` 0 refused, `carry` 0 findings).

## Pre-PR

`PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` passed all earlier checks listed in `## Figures`; `ci_predict.py` / `policy_lint_envmatrix.mjs` was deferred due to local load (~66m for shape 1 `pr` alone). Scoped `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` passed cleanly (`PRE-PR: 1030d9c7ec88a632c0e89f628b4277aa2bf6fe81 00000000000000000 rc=0 elapsed=1032s`, `merged structure` ok and static `ci predict` ok against `d7de0b05fb22`, `pr-body` 0 errors); the full 3-part `HEAD^{tree}` receipt (`31dec512834af8a133c39620b60ed8261b8a1be1`) will be generated on cloud or CI.

## Red checks

- `tests/entities.py` (macOS local run, `2 of 3253 ENTITY CHECKS FAILED`):
  - `a measured script's late-writing descendant is waited for, not recorded as nodata`
  - `under four lanes a lane's refused script fails the coverage stage before it writes coverage.json`
  - Cause: `tools/coverage/coverage_tree.sh` `wait_descendants()` returns 0 immediately on non-Linux hosts (`[ -d /proc/self ] || return 0`, line 170), so both `wait_s=0` refusal arms exit 0 on macOS. Verified standalone via AST extraction of `_coverage_revalidation`: `late_script= features_plan ref_rc= 0`, `waited_rc= 0 ref_rc= 0 ref_cov= True`. Unrelated to this diff; CI runs Linux where `/proc/self` exists. No countermeasure owed here (existing platform guard).
- Local `HPO_TYPING_PYTHON` venv (`venv-ha`) currently holds `homeassistant 2026.12.0` and `orjson 3.13.0` (behind `tests/requirements-typing.txt`'s `homeassistant` 2026.12.3 pin), which is why the updated `prepare_baseline.sh` snippet refuses it as expected until rebuilt via `seat_venv.sh`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
