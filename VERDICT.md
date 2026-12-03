Fix review: blocked 98d90ba99b4f1fff9a66223ba346a8af9c83b504 mutation-vacuous: coordinator.py _watch_lift lift_factor and maplift tag, maplift baseline restore, law_moved save trigger, basis_view in the learning view; sensor.py cop basis attribute; cop_law.py parse_map comment-line skip

bus-nonce: 5b3e06a4a9567380829c380243c5701b

## Block

This re-fire republishes the earlier reviewer's verdict under this nonce. That verdict (probe/rev-4013-rev4013-, tip 67bdb5a8e428, copied to ev/prior-verdict.md with its evidence as ev/prior-*) did not relay because its nonce was malformed. It reviewed head 98d90ba99b4f1fff9a66223ba346a8af9c83b504, which is also this head, so `git diff <reviewed head> <this head>` is empty (ev/rereview-diff.txt). None of its findings is resolved, because no commit has landed since.

The block stands as written there. Several lines this diff adds under `custom_components/` change behaviour, and nothing in their closure checks them. Each of these mutants survives `tests/features_model.py`, `tests/config_flow_steps.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/cycle_lane.py`, `tests/ha_contract.py`, `tests/doc_claims.py` and `tests/debug_collect.py`:

- `coordinator.py` `_watch_lift`: `lift_factor(` -> `flow_lift_factor(`. Under a map, the COP watch normalises by the nameplate Carnot lift, not by the map's ratio.
- `coordinator.py:1255` `_watch_lift`: the baseline tag `"lift" if ... else "maplift"` -> `"lift"`. A map's watch then shares the nameplate baseline. I re-ran this mutant myself at this head, and it survives (ev/mutants-recheck.txt).
- `coordinator.py:4554` store load: `"maplift": "maplift"` dropped from `tags`. Every map baseline is then discarded at restart.
- `coordinator.py` store load: `or cop_law.law_moved(...)` dropped from `save`. A law change then no longer writes the store at load.
- `coordinator.py` learning view: `**cop_law.basis_view(...)` dropped. `cop_basis` vanishes from the payload.
- `sensor.py` `ModelStatusSensor`: the `basis` entry of the `cop` attribute dropped. Nothing reads the published attribute.
- `cop_law.py:117` `parse_map`: the `#` comment-line skip dropped. The example map in `docs/configuration.md` is then refused as `cop_map_invalid`. I re-ran this mutant myself at this head, and it survives (ev/mutants-recheck.txt).

Each site needs a check that fails with its mutant in place. Examples: a map install's watch reads the map ratio under the `maplift` tag, and its baseline survives a store round-trip; `cop_basis`/`basis` appear only under a map; `parse_map` accepts the documented example verbatim; a law change writes the store at load. The earlier review found the production code itself correct. The block is on the missing tests (C5).

## Findings

- Residual: `cop_law._row_values`'s `np.isfinite` refusal is near-equivalent. A `nan` or `inf` token is still refused by the axis-order or range rule, under another error key. Carry: dismissed: near-equivalent mutant, refused by the range rule under another key

## Evidence

- RESULT head: the PR head is 98d90ba99b4f1fff9a66223ba346a8af9c83b504, state open, and it equals the prior verdict's reviewed head (ev/HEAD.txt, ev/prior-HEAD.txt).
- RESULT re-check: I re-applied two of the seven survivors alone in a detached worktree at this head, and both pass all four fast closure scripts with rc 0 (ev/mutants-recheck.txt). The other five carry from the prior run (ev/prior-mutants-survivors-wide.txt, ev/prior-mutants-model.txt).
- RESULT prior: merge-tree against origin/main was clean (ev/prior-merge-tree.txt). VERSION, the manifest and RELEASE_NOTES.md are untouched (ev/prior-version-untouched.txt). features_model, config_flow_steps, features, structure and env_drift pass at this head (ev/prior-head-*.txt). The fixer's harness r11_cop_map matches the body (ev/prior-head-r11_cop_map.txt, ev/prior-base-r11_cop_map.txt).
- RESULT CI: `merge_train.py classify 98d90ba99b --pr 4013` printed `WAIT 98d90ba99b4f1fff9a66223ba346a8af9c83b504 pending: gate red: none`, rc 3 (ev/classify.txt). No red is read, so `## Red checks` owes nothing.
- Note: figure: the Raise justification quotes budget figures from the earlier merge base 6aee1e5b92. The deltas (+39, +56, +2) match three-dot against 7c9ffb609d, so this is paperwork only.
