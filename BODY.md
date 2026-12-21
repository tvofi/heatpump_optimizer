The `hb:menu_saves` red on nightly-ha (floor and stable) is a stale harness route, not an options-flow defect. `4fe70c6dd6` ("options flow: seven-entry first menu over a three-level menu tree") moved `comfort` under `menu_comfort_hot_water` in `config_flow._MENU_NODES`. The `menu_saves` scenario in `tests/nightly_ha.py` (`_async_check_hb`) still sent `{"next_step_id": "comfort"}` straight to the `init` menu. That menu now lists only its seven children. Real Home Assistant validates a menu answer against `vol.In(menu_options)`, so it raised `InvalidData @ data['next_step_id']` before any save, and `reloaded=False`. The product's menus are consistent: `init` offers `menu_comfort_hot_water`, that menu offers `comfort`, and `_save_or_menu` returns through `settings_index.parent_menu` to the menu that lists the page. `a5:pages_ok` already walks every page down its chain and was green in the same run.

The fix opens `HB_PAGE` through `_async_open_options_step`, which walks the parent chain from `init`, as `hb:changed_save` already does. Each later save picks `HB_PAGE` from the menu the previous save returned to. The scenario still makes five real menu saves, each an `async_update_entry`, and `reloaded=True` is asserted. It now also pins the return-to-parent-menu path: if a save returned to the wrong menu, real Home Assistant would refuse the next pick.

Alternatives considered. (a) A product change so that `init` accepts every page id: this breaks the menu-tree design of `4fe70c6dd6`, and Home Assistant's menu schema refuses an unlisted id, so it would need a parallel routing mechanism. (b) Hard-coding the two hops `menu_comfort_hot_water` and `comfort` in the harness: this duplicates `_MENU_NODES` and goes stale at the next move. The fix takes the existing chain walker instead.

## Head

The head adds `5ea7c381ed12647fa54abfaa5ed760e555aa0809` (deps(typing lock): pin homeassistant 2026.12.3) to `64f2e59d85cabbc085a30291cd535a3fc57b72d9`; the evidence below for that commit is measured at that head, origin/main at `2b3ffd1e53519ba8ccba6e10b25552231516589b`, 2026-12-21T01:15Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not re-merged.

Earlier heads:

`64f2e59d85cabbc085a30291cd535a3fc57b72d9` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4787.md`. The authored code head is `a89de55a80ba36a9bba5a58b1f6552b7c2e0da79`.

`f07d37d3f97f3f51361940f43bc454027988a72b` merges origin/main `488b1e37c3` into the authored code head `a89de55a80ba36a9bba5a58b1f6552b7c2e0da79` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`a89de55a80ba36a9bba5a58b1f6552b7c2e0da79`, cut from `origin/main` `93a8170c3dcef67257f9d7cf7b89527f67badcf8` (2026-12-20T22:09Z).

## Typing lock

The same `tests / nightly-ha (stable)` job that printed `ok hb:menu_saves` (156422910815) went red on its next step: `the typing lock pins homeassistant 2026.12.2, behind the latest stable 2026.12.3`. `tests/requirements-typing.txt` moves to homeassistant 2026.12.3 by its header's single-package route: the homeassistant block deleted, the lock compiled with itself as input (`uv pip compile <lock> --python-version 3.14.7 --python-platform x86_64-manylinux_2_28 --generate-hashes --no-header --no-annotate --override <overrides>`). Below the header the only change is homeassistant's version and its two hashes; homeassistant-stubs is untouched, because the ruler's census reads its pair and passed. The header's override list was stale since the 2026-12-13 pip-group bump (99194347cb): the compile needs seventeen overrides, five of them (python-slugify, sqlalchemy, zeroconf, numpy, numpy-typing-compat) unnamed. The header now names all seventeen, each with the pin it moves past.

## Mutation proof

The changed line is in `tests/`, which the `--diff` arm does not draw, so the revert is mutated by hand from a spec. The spec restores `flow = _flow_id(await flows.async_init(eid))` at `menu_saves`'s open. The killing check runs the harness's `--inside --heartbeat-only` half against real Home Assistant 2026.12.2 and exits 0 only on `ok hb:menu_saves`.

    python3 tools/audit/seat/mutant_run.py --in-place --probe --diff 93a8170c3d...HEAD --spec mutants.json --timeout 900 --cmd "bash hb_check.sh tests/nightly_ha.py"
    PROOF menu_saves_open_revert: killed by tests/nightly_ha.py, which the diff changed; green on the head and on an inert edit
    ADVISORY menu_saves_open_revert rule C: the mutant edits no line the diff added, so its kill pins a neighbour

`--in-place` is used because `_stage` runs `git ls-files`, which fails in the default `git archive` copy (CalledProcessError, rc 128).

## Null control

The base `93a8170c3d` is the fix reverted, because the diff is this one file. Same local real-Home-Assistant run, at the base:

    FAIL hb:menu_saves  [max gap 0.9 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True); raised InvalidData: Schema validation failed at 'next_step_id']

The same run at the head:

    ok   hb:menu_saves  [max gap 21.5 ms over 3833 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]

At both ends `hb:positive_control`, `hb:untouched_exit` and `hb:changed_save` read `ok`. The scheduled Nightly run 50561151761 ran at main `b792ae1752`, which contains `4fe70c6dd6`. Its jobs `nightly-ha (floor)` 156012281275 and `nightly-ha (stable)` 156012281332 print the same `FAIL hb:menu_saves ... raised InvalidData: Schema validation failed @ data['next_step_id']`. That is the red reproduced locally above.

## Figures

- Typing pin, `python3 tests/typing_ruler.py --stable-ha 2026.12.3`: rc 1 at `64f2e59d85` (`::error::the typing lock pins homeassistant 2026.12.2, behind the latest stable 2026.12.3`), rc 0 at `5ea7c381ed`. Control on the same head: `--stable-ha 2026.12.4` refuses (`pins homeassistant 2026.12.3, behind the latest stable 2026.12.4`), so rc 0 is the comparison passing, not the step skipped. `python3 tests/typing_ruler.py` at `5ea7c381ed`: `ALL 12 typing-ruler source checks PASSED`.
- Lock body, `diff` of the old lock body against the compile's output: one hunk, the homeassistant block's 3 lines; 3185 lines on both sides. `uv pip install --no-deps --require-hashes -r tests/requirements-typing.txt` into a fresh Python 3.14 venv: rc 0, homeassistant 2026.12.3 installed.
- Overrides, rule: an override is needed when the compile fails without it. Leaving each of the seventeen out one at a time, the compile failed seventeen times out of seventeen; with all seventeen it resolves 118 packages. The pip-check part of the set is `uv pip check` on the old lock installed with `--no-deps`: 16 incompatibilities; numpy-typing-compat is the one the resolver needs that pip check does not list.
- The local runs drive Home Assistant 2026.12.2 (`/opt/hpo/venv-ha`), which the CI images do not provide. CI on this pull request runs nightly-ha's PR arm on `floor` (2025.6.0) and `stable`, because the diff touches its driver. That arm is the floor/stable proof, read at the head, not claimed here.
- Gate scope at `5ea7c381ed`, by `python3 tests/closure.py select --diff 488b1e37c3`: `MODE: SCOPED -- 8 script(s) run, 36 scoped out`. Run with `PYTHONPATH=tests/hastub`: `tests/class_ratchet.py`, `tests/config_flow_steps.py`, `tests/debug_collect.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/plan_view.py`, `tests/typing_ruler.py` and `node tests/card.mjs` each rc 0; `python3 tests/structure.py` rc 0. The earlier line below is the code head's own scope.
- Gate scope, by `python3 tests/closure.py select --diff 93a8170c3d`: `MODE: SCOPED -- 4 script(s) run, 39 scoped out`. Run with `PYTHONPATH=tests/hastub`: `tests/config_flow_steps.py` rc 0, `tests/debug_collect.py` rc 0, `tests/doc_claims.py` rc 0, `tests/entities.py` rc 0; `python3 tests/structure.py` rc 0.

## Red checks

Read at `64f2e59d85`; the set answered is `python3 tools/audit/seat/merge_train.py owed-reds`.

- `tests / coverage` (job 156422910770): cancelled, not failed. The log ends `ran tests/features_plan.py exit=0 wall=2234s`, then `##[error]The operation was canceled.` at 00:36:49Z; no step failed and no line in the log names the cancel's cause. Before the cancel, at 23:49Z, it printed `reused measurement grades below the floor; re-measuring the reused scripts`, then the same three FAIL lines the ratchet printed. Cause: a CI cancellation, not this diff. Cheaper detector: none, because a cancellation is no defect in the tree.
- `tests / coverage-ratchet` (job 156452779155): `FAIL config_flow.py coverage 99.82 % >= 100.0 %` and `FAIL every module >= 95.0 % (2 below)` (off_restore.py 88.17 %, scenario_offer.py 88.50 %), graded from the `coverage-json` artifact of the cancelled run above, `34720/34975 statements`. The diff changes no line under `custom_components/` (`git diff 488b1e37c3...HEAD --stat -- custom_components www` prints nothing), and the merge base's own ratchet, job 156418565201 at `488b1e37c3`, read `ok config_flow.py coverage 100.00 %`, `ok every module >= 95.0 % (0 below)`, `34818/34975 statements`. The statement total is equal and 98 fewer statements are covered, which fits a partial or reused measurement and not a code change. Cause: the cancelled coverage job's measurement, inherited; the push of this head re-runs both. Cheaper detector: none; a ratchet grading an artifact from a cancelled producer is a CI-lane question outside this hotfix's purpose.
- `pr-contract / pr-contract` (job 156453340592): `ERROR [pr-body] ... check \`tests / coverage-ratchet\` is red and \`## Red checks\` does not name it`. Repaired by this section. Cheaper detector: `tools/pr/prepr.sh`'s body check, run on this body before the handoff.

## Forward-carry

none

## Friction

- `dev/governance/rules/defect-root-cause.md`: contradiction: the brief asks `## Red checks` to answer `tests / nightly-status`, but the seat's standing text answers only a name in `merge_train.py owed-reds`, which does not list it. The proof therefore sits in `## Null control`. Carry: dismissed: the seat's standing rule governs, and the proof is in the body either way
- `dev/governance/roles/fixer.md`: cost: the local nightly-ha reproduction needs a scratch runner. It stages `_stage(two_zone_dhw=True)` into a private mount namespace over `/opt/hpo` and `/config`, with `REQUESTS_CA_BUNDLE` unset, because Home Assistant's `util/ssl.py` prefers that file over certifi and so ignores the harness's self-signed price-server certificate. The runner binds machine paths, so it stays out of the tree, and the CI arm reproduces the figure. Carry: dismissed: the CI arm is the canonical reproduction

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

