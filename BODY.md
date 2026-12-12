The `typing` job runs mypy against the homeassistant pin in `tests/requirements-typing.txt`; at runtime `nightly-ha` runs only `floor` (hacs.json) and `stable` (a moving tag). Per the owner's ruling of 2026-12-06 (option B: two arms, the pin on the latest stable, a check refusing a pin behind it), the composite action's stable arm now runs `tests/typing_ruler.py --stable-ha "$STABLE_HA"`, where `STABLE_HA` is `steps.tag.outputs.version`, the version that arm's own resolver already reads (the image's `io.hass.version` label, which `nightly.yml`'s change gate keys on). `typing_ruler.stable_pin_status` refuses a pin behind it (`::error::`, exit 1) and a lock with no readable pin; a stable version that is not a plain `X.Y.Z` release (empty when the registry read failed) is `unread`: `::warning::`, exit 0, so a registry failure alone never reddens the arm. A pin ahead of the image passes. The step runs only where `inputs.image == 'stable'`, outside `resolve-only`, and on `!cancelled()` after the lane, as the floor-names verify step does. `lock_pins` is extracted from `lock_disagreements` so both readers of the lock share one parser.

The pin moves to homeassistant 2026.12.2 (the latest release on PyPI, and the release `homeassistant/home-assistant:stable` carries by digest and by the action's resolver) through the lock's single-package route. The compile adds `meteorjson` 3.13.0 and `meteorjson-orjson` 0.1.0, new exact requirements of 2026.12.2, and changes nothing else. The header's `<overrides>` list was stale: the compile is unsatisfiable with it (truststore 0.10.5 against homeassistant's 0.10.4), so it now names the set the compile needs.

Alternatives: a third typed matrix arm (refused by the ruling); the check in the `typing` job, reading the latest release from PyPI (lost: a second, network-bound read of "latest" on every pull request that touches the lock, red on an upstream release the pull request did not make); a new `tools/ci/` module (lost: `typing_ruler.py` already owns reading this lock).

Carry 0 (#4138 item eeb88ae7) is built here: the derivation-rule tree in `tests/entities.py` gains `import pkg2`, whose `pkg2/__init__.py` is the only route to `via_init.py`.

## Head

`ca529892034c3fc3e256153ed47dfa0c7660a49a` adds one commit to `2ab0be808a60d89ad59d5c68b91e9296d198fcdf`: it renames two test-local symbols that `closure.py no-copies` read as copies of production names, `_tr` to `_typing_ruler_mod` in `tests/entities.py` and `_release` to `_release_triple` in `tests/typing_ruler.py`; no behaviour changes. Main not merged: `git merge-tree --write-tree origin/main HEAD` reports no conflict.

`2ab0be808a60d89ad59d5c68b91e9296d198fcdf` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4250.md`. The authored code head is `5020271a6712db57233d619e8519640e1e9d4b0b`.

`fc0a05206180303f97ea588d2ffadc5ad4d47370` merges origin/main `dc0facbae7` into the authored code head `5020271a6712db57233d619e8519640e1e9d4b0b` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`5020271a6712db57233d619e8519640e1e9d4b0b`, on origin/main `edae518476`; measured `2026-12-12 12:47 UTC`.

## Mutation proof

`mutant_run.py --list --diff <base>...HEAD` draws no mutant (the diff adds `.py` lines only under `tests/`), so each is a hand mutant. `mutant_run.py --in-place --probe --spec` cannot take `tests/entities.py` on this host: it reads the unedited head as red (`UNMEASURED ... exited 1 on the unedited tree`), because its `PYTHONDONTWRITEBYTECODE=1` reddens the pre-existing check `a mutant swapped into a worker tree within one mtime second runs as the mutant, ...`, which reads cached bytecode. So each mutant was applied by hand in its own detached worktree at this head and `PYTHONPATH=tests/hastub python3 tests/entities.py` run there (driver `hand.py`, scratch); each run exited 1 with exactly one `FAIL` outside the harness's own a*/hb null-control lines, the one named. Control: the unmutated tree, `ALL 3074 ENTITY CHECKS PASSED` at `951cffc663`, which differs from this head only in the comment split the 40-word ratchet required.

- `tests/typing_ruler.py` `if have < latest:` to `>`: `FAIL a typing pin behind the latest stable Home Assistant is refused by the stable arm, ...` (2026.12.2 read `ok`, 2026.11.2 `behind`)
- `return "unread", ...` to `"behind"`: the same check (every unresolved input read `behind`)
- the no-pin `return "behind", ...` to `"ok"`: the same check (`a lock with no pin -> ok`)
- `--stable-ha`'s `return 1 if status == "behind" else 0` to `return 0`: the same check (CLI exits `[0, 0, 0]`)
- `_release_triple`'s (was `_release`) `re.fullmatch` to `re.match`: the same check (`2026.12.0b1` read `behind`)
- `.github/actions/nightly-ha/action.yml` the step's `!cancelled() && ` dropped: the same check
- `tools/ci/nightly_gate.py` `_resolve` dropping `f"{stem}/__init__.py"` (#4138's carried survivor): `FAIL the gate's read derivation follows each rule it states, scanning each module once per tree` (`[False, True, 7, True, ...]`: `pkg2/__init__.py` and `via_init.py` unread)

## Null control

- The floor arm keeps resolving its tag from hacs.json, the floor-names verify step still runs only where `inputs.image == 'floor'`, every image the action pulls or runs is still `steps.tag.outputs.tag` (`_NHA_ACTION.count(...) == 3`), and each matrix is still exactly `floor`, `stable`: the existing `tests/entities.py` checks `nightly-ha re-asks the floor-names snapshot in the floor's own image` and `both nightly-ha matrices run exactly the floor and the latest stable, ...` pass at this head unchanged. The diff to the action is one appended step; no line of either workflow file moves (`git diff origin/main...HEAD -- .github/workflows` is empty). Required contexts are unchanged: no workflow job, name or matrix changed.
- Unresolved stable: `python3 tests/typing_ruler.py --stable-ha ""` prints `::warning::the stable image's release is unresolved ('')...` and exits 0 (the test's CLI arm).
- At the merge base, the new check applied to origin/main's lock with stable 2026.12.2 reads `behind`; at this head, `ok`.

## Figures

- Repair head `ca529892` (main not merged; origin/main `a05a8c1eae`, 2026-12-12 15:28 UTC): `python3 tests/closure.py no-copies` exit 0 (control at `2ab0be80`: exit 1, the two `COPY-CLAIMED` lines); `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`; `tests/typing_ruler.py --stable-ha 2026.12.2` exit 0; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `PYTHONPATH=tests/hastub python3 tests/entities.py` `ALL 3074 ENTITY CHECKS PASSED` (exit 0).
- Arms whose resolved release equals the typing pin (rule: the floor arm's `hacs.json` `homeassistant`, the stable arm's `io.hass.version` read by the action's own resolver command, `docker buildx imagetools inspect homeassistant/home-assistant:stable --format '{{json .Image}}'`, which printed 2026.12.2 on 2026-12-12 12:47 UTC; compared to `typing_ruler.lock_pins(<ref>:tests/requirements-typing.txt)["homeassistant"]`): origin/main pin 2026.12.0, 0 of 2; this head pin 2026.12.2, 1 of 2 (`stable`). `stable_pin_status` on the same inputs: origin/main `behind`, head `ok`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: before the fix, `AttributeError: module 'typing_ruler' has no attribute 'stable_pin_status'` (exit 1); at this head `ALL 3074 ENTITY CHECKS PASSED`.
- `.venv-typing/bin/python tests/typing_ruler.py --mypy`, the lock installed `--require-hashes --no-deps` under Python 3.14: `ALL 9 typing-ruler checks PASSED` with homeassistant 2026.12.2.
- Gate scope: `python3 tests/closure.py select --diff <base>`: `MODE: FULL` (the action file is a gate file). Run here: `closure.affected` of the three non-gate files names `tests/doc_claims.py` (`ALL 473 checks PASSED`), `tests/entities.py`, `tests/harness_headers.py` (`ALL 112`), `tests/typing_ruler.py` (`ALL 12 typing-ruler source checks PASSED`); run_always `tests/env_drift.py --claims-only origin/main`, `tests/closure.py selftest` (`ALL 118`), `tests/layout.py`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`. The rest is CI's.
- `python3 tools/audit/archscore/score.py --diff <base>`: `Architecture score: dS +0.0000 NULL`.
- The change gate's lane inputs: `nightly_gate.job_reads('nightly-ha (stable)', ...)` names 143 exact files at origin/main and 160 here, the 17 added being `tests/typing_ruler.py`'s measured closure (it, `tests/typing_budgets.json`, `tests/requirements-typing.txt` and 14 package modules). Through `nightly_gate.all_paths` and `touches`, which add the declared globs (`custom_components/*`, `tests/requirements-*.txt`), the probe set {`tests/typing_ruler.py`, `tests/typing_budgets.json`, `tests/requirements-typing.txt`} runs the stable lane on only the lock at origin/main (a detached worktree) and on all three here: the two new inputs are the ruler and its budget file. The floor lane shares the action text, so it gains the same two.
- Enumeration (step 8): `grep -rn "nightly-ha" .github tests/entities.py tests/nightly_status.py` returns 77 lines in five files. Dispositions by file: `.github/actions/nightly-ha/action.yml` (the action: the new step, keyed on `inputs.image`, adds no check name); `.github/workflows/tests.yml` (the PR arm's job, matrix and path rule for `nightly_ha`: unchanged; the arm is unrequired and grades nothing, and its path rule lists what the driver reads, which this step is not); `.github/workflows/nightly.yml` (the resolve-only call, the matrix job and the gate record's `nightly-ha (<arm>)` names: unchanged, and a red on this step is not recorded green, so the next night reruns the arm); `tests/nightly_status.py` (keys on the check name `nightly-ha (stable)`, unchanged: a refusal surfaces there as that arm's failure with the step's name); `tests/entities.py` (the existing matrix, action and gate pins: unchanged and passing, plus the new check).

## Red checks

- `tests / closures` at `2ab0be80` (run 48977281199): `python tests/closure.py no-copies` refused `COPY-CLAIMED: tests/entities.py defines '_tr', which is production's topology._tr` and `COPY-CLAIMED: tests/typing_ruler.py defines '_release', which is production's fault_log._release`, both names added by this PR's diff. Repair: the renames at `ca529892`; at that head `python3 tests/closure.py no-copies` prints `closure: no test file defines a symbol production also defines` (exit 0), at `2ab0be80` the two lines above (exit 1). Cheaper detector: `python3 tests/closure.py no-copies`, about a second, already run by `prepr.sh`'s closures step; it was not run on the authored head before handoff, so no new detector is built.
- `pr-contract` at `2ab0be80`: refused because `tests / closures` was red and this section did not name it; answered by the line above.

## Forward-carry

none

## Friction

fixer.md: cost: `mutant_run.py --probe` reads `tests/entities.py` as red on the unedited head under its `PYTHONDONTWRITEBYTECODE=1`, so this diff's seven mutants ran by hand in seven worktrees, about 30 minutes at four in parallel. Carry: dismissed: no live group owns the mutation driver's environment (the one valid target is carries-open); recorded here for the round-end friction count

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

