Fix review: merge b94598f651acbe2d30e24e40e97deac3d90c0054

bus-nonce: 23eaf2625ccb945dba5d8bb881102520

## Scope

Delta round over the reviewed head 56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8 (review_packet `## Review scope: delta`). The PR's own commits since then are f160f3fd1b and d47ec50baa (test-only, `tests/features_surface.py`) and ce5862e086 (`www/heatpump-optimizer-card.js`, which adds the three keys main put in en, sv and de to fi, nb and da). The rest of the 56ffa7fb..b94598f6 range is merges of origin/main d6da72aa8c and is not this PR's diff. The only production delta is new string-table entries keyed by fixed ids, so it puts no already-reviewed code at non-obvious risk, and the review is not widened.

## Previous finding

- The block at 56ffa7fb (class-open: axis d12 unenumerated, lower-zone radiators emitter row) is resolved. `_d12_rows` now carries `lower radiators`, `lower underfloor`, `upper radiators`, `one zone, radiators` and `DHW coil in wood tank`. The emitter keys match `const.py` (`CONF_LOWER_EMITTER = "lower_floor_emitter"`, `CONF_UPPER_EMITTER = "upper_floor_emitter"`, `CONF_DHW_WOOD_COIL_ENABLED = "dhw_wood_coil_enabled"`). The single-zone row matches `_zone_emitters` (topology.py:794-815): the single-zone house maps the lower answer to `upper_zone`, so `lower_zone` is None, nothing is relabelled and no loop-return slot is drawn. The test asserts `None` for that row, and the null rows assert byte-identical English text.

## Findings

none

## Evidence

- RESULT classify: `GREEN b94598f651acbe2d30e24e40e97deac3d90c0054 pending: none red: none` (rc 0) at start and again before the verdict (ev/classify.txt, ev/classify_final.txt). Nothing is red, so no `## Red checks` answer is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main b94598f6` exits 0 at origin/main d6da72aa8c, which is the PR's merge base.
- RESULT head checks: `features_surface.py` prints `ALL 580 FEATURE CHECKS (surface) PASSED`; `card.mjs` (after `plan_view.py`) prints `ALL CARD CHECKS PASSED`; `structure.py` prints `STRUCTURE RATCHET PASSED`; `comment_ratchet.py` prints `OK` (ev/head_checks.txt).
- RESULT mutants on topology.py, against features_surface.py (ev/mutants_topology.txt). All 5 are killed, and each fails for the reason the fix states:
  - deleting the `_FI`, `_NB` or `_DA` "Radiator loop return" entry: the D12 language check fails with `lower radiators/<lang>: English labels ['floor_return_temp_entity']; ... English phrases ['Radiator loop return']`. At 56ffa7fb the fi and nb mutants survived.
  - disabling the relabel (`if False and (...)`): the perturbation check and the emitter null-control check both fail.
  - widening the relabel to `("radiators","floor")`: the null-control check fails on `lower underfloor`.
- RESULT mutants on the coil phrase and the card keys (ev/mutants_coil_card.txt). All 6 are killed:
  - deleting the fi or da "(refilled through a coil in the wood tank)" entry: the D12 language check fails on `DHW coil in wood tank/<lang>`.
  - deleting fi `slots.group_aria`, nb `menu.remove_slot_at_dhw` or da `menu.remove_slot_at_space`, or renaming the da `group_aria` placeholder `{times}` to `{time}`: `card.mjs` reports `2 CARD CHECK(S) FAILED` (key-for-key with en, and its planted-controls companion).
- RESULT vacuous-probe (proto/vacuous-probe, base = merge base): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels` running `plan_view.py; node tests/card.mjs` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.log).
- RESULT body figures re-derived (ev/figures.txt):
  - `ALL 578 FEATURE CHECKS (surface) PASSED` holds at d47ec50b. The head prints 580 because the main merge added two surface checks.
  - Card null control at cbf8a12457 (the main merge without ce5862e0) prints `2 CARD CHECK(S) FAILED`, as the body states.
  - `closure.py select --diff d6da72aa8c` prints `MODE: SCOPED -- 31 script(s) run, 9 scoped out`, as the body states.
- D12 matrix (owner order): every axis the setup text reaches is a tested row, now including the emitter and coil axes, and the null control is asserted. The card delta adds no plant axis: its strings are keyed by fixed ids.
- VERSION, manifest, RELEASE_NOTES.md, goldens, claim files and `*_budgets.json` are untouched by the PR's own commits.
- Not re-derived (unchanged since round 1 and outside the delta scope): the governance figures for the D6 ledger, check_scopes and owner_only_channel.
- Round 2 of review for this PR.
