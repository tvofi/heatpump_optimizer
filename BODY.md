The `hb:menu_saves` red on nightly-ha (floor and stable) is a stale harness route, not an options-flow defect. `4fe70c6dd6` ("options flow: seven-entry first menu over a three-level menu tree") moved `comfort` under `menu_comfort_hot_water` in `config_flow._MENU_NODES`. The `menu_saves` scenario in `tests/nightly_ha.py` (`_async_check_hb`) still sent `{"next_step_id": "comfort"}` straight to the `init` menu. That menu now lists only its seven children. Real Home Assistant validates a menu answer against `vol.In(menu_options)`, so it raised `InvalidData @ data['next_step_id']` before any save, and `reloaded=False`. The product's menus are consistent: `init` offers `menu_comfort_hot_water`, that menu offers `comfort`, and `_save_or_menu` returns through `settings_index.parent_menu` to the menu that lists the page. `a5:pages_ok` already walks every page down its chain and was green in the same run.

The fix opens `HB_PAGE` through `_async_open_options_step`, which walks the parent chain from `init`, as `hb:changed_save` already does. Each later save picks `HB_PAGE` from the menu the previous save returned to. The scenario still makes five real menu saves, each an `async_update_entry`, and `reloaded=True` is asserted. It now also pins the return-to-parent-menu path: if a save returned to the wrong menu, real Home Assistant would refuse the next pick.

Alternatives considered. (a) A product change so that `init` accepts every page id: this breaks the menu-tree design of `4fe70c6dd6`, and Home Assistant's menu schema refuses an unlisted id, so it would need a parallel routing mechanism. (b) Hard-coding the two hops `menu_comfort_hot_water` and `comfort` in the harness: this duplicates `_MENU_NODES` and goes stale at the next move. The fix takes the existing chain walker instead.

## Head

`a89de55a80ba36a9bba5a58b1f6552b7c2e0da79`, cut from `origin/main` `93a8170c3dcef67257f9d7cf7b89527f67badcf8` (2026-12-20T22:09Z).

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

- The local runs drive Home Assistant 2026.12.2 (`/opt/hpo/venv-ha`), which the CI images do not provide. CI on this pull request runs nightly-ha's PR arm on `floor` (2025.6.0) and `stable`, because the diff touches its driver. That arm is the floor/stable proof, read at the head, not claimed here.
- Gate scope, by `python3 tests/closure.py select --diff 93a8170c3d`: `MODE: SCOPED -- 4 script(s) run, 39 scoped out`. Run with `PYTHONPATH=tests/hastub`: `tests/config_flow_steps.py` rc 0, `tests/debug_collect.py` rc 0, `tests/doc_claims.py` rc 0, `tests/entities.py` rc 0; `python3 tests/structure.py` rc 0.

## Red checks

none

## Forward-carry

none

## Friction

- `dev/governance/rules/defect-root-cause.md`: contradiction: the brief asks `## Red checks` to answer `tests / nightly-status`, but the seat's standing text answers only a name in `merge_train.py owed-reds`, which does not list it. The proof therefore sits in `## Null control`. Carry: dismissed: the seat's standing rule governs, and the proof is in the body either way
- `dev/governance/roles/fixer.md`: cost: the local nightly-ha reproduction needs a scratch runner. It stages `_stage(two_zone_dhw=True)` into a private mount namespace over `/opt/hpo` and `/config`, with `REQUESTS_CA_BUNDLE` unset, because Home Assistant's `util/ssl.py` prefers that file over certifi and so ignores the harness's self-signed price-server certificate. The runner binds machine paths, so it stays out of the tree, and the CI arm reproduces the figure. Carry: dismissed: the CI arm is the canonical reproduction

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
