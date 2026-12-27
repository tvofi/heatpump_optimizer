Fix review: blocked b535968430ff9273ad058385c3d278482c539ab4 code-defect: fix-review.md:8 <nonce8> edit breaks cloud_relay.sh --self-test step 66 (rc=3); closeout.py MAX_BRANCHES=3 and two p11_write_record.py branches survive mutation

Adversarial fix-review (round 1) of PR #4963 (`fix/r12-batch-tools-6`, 4 merged groups) at `b535968430ff9273ad058385c3d278482c539ab4` (clean `merge-tree` `db93868b8bce9eb9dd25da850d86409fa42ba053` against `origin/main` `4d5b96bb01332597d49d4138b425ee278c4b6766`).

## Blocking findings

1. **code-defect (`dev/governance/roles/fix-review.md:8` breaks `tools/audit/seat/cloud_relay.sh:1324-1337`)**:
   - Live CI run `52137312805`, job `governance / instrument-self-tests` (`161218623257`), step 66 (`Show the cloud relay refusing its own fixtures`): `FAIL the probe layout fix-review.md states relays (rc=3, want 0)`.
   - Cause: PR #4963 replaced `` `probe/rev-<pr>-<nonce first 8>` `` with `` `probe/rev-<pr>-<nonce8>` `` in `dev/governance/roles/fix-review.md:8`. `cloud_relay.sh:1326` substitutes `<nonce first 8>`, leaving `<nonce8>` unexpanded so line 1331 (`case "$ref$subj$first$nl" in *'<'*) return 3;; esac`) returns `3`.
   - Fix: restore `<nonce first 8>` in `dev/governance/roles/fix-review.md:8` (or update `cloud_relay.sh:1326` alongside it).
2. **mutation-vacuous (`tools/audit/seat/closeout.py:91`, `tools/audit/classes/p11_write_record.py:180,296`)**:
   - Reverting `MAX_BRANCHES = 3` to `MAX_BRANCHES = 2` in `tools/audit/seat/closeout.py:91` (the sole functional change in `closeout-p1` besides the new `r12` `self_group_for` assertion) survived `python3 -I tools/audit/seat/closeout.py --self-test` (`rc=0`, `59 checks, 0 failed`). No test in `tests/` or `tools/` asserts `MAX_BRANCHES` or `OVER the target of 3`.
   - Removing `elif isinstance(n, ast.ExceptHandler) and n.name:` (`tools/audit/classes/p11_write_record.py:180`) and removing `and root.id not in self.shadowed.get(key, ())` in `_type(ast.Call)` (`tools/audit/classes/p11_write_record.py:296`) both survived `python3 -I tools/audit/classes/p11_write_record.py --controls` (`rc=0`, `7 checks, 0 failed`; `controls_classes=1 failed=0`).
   - Fix: add a `closeout.py` self-test covering `left == 3` (not over target) and `left == 4` (over target), and add `except Exception as os:` and shadowed call-return (`for os in xs: r = os.make(); r.send(fd)`) cases to `p11_write_record.py:alias_controls()`.

## Non-blocking notes

Note: harness: `dev/audit/harnesses/r11_no_indoor_learners.py` (imports updated in this PR) crashes in part 2 at line 145 (`AttributeError: property '_current_action' of 'HeatPumpOptimizerCoordinator' object has no setter`; `coordinator.py:3249` is read-only `_view("_pipeline.hub.action")`, pre-existing outside the import diff).
Note: harness: sibling harnesses `dev/audit/harnesses/r10_dead_rate_limit.py:66-67` and `r10_learner_eta.py:65` still reference `coord_mod.HOUSE_LOSS_ALPHA` / `coord_mod._LEARNER_TRUST_REGION`, which are absent from `coordinator.py`.
Note: redundant-code: `tools/audit/seat/content_guard.py:138` `ln.rstrip("\r")` in `ask_bytes` survived mutation (defensive: `charge()` splits via `text_of(raw).splitlines()`, which already strips `\r`); `have = {raw.rstrip(b"\r") ...}` and `and "\x00" not in ln` were killed.
Note: edge-case: `tools/audit/regret_oracle.py` `step_s <= 0` does not guard `NaN` (`math.isfinite`), and `tests/harness_headers.py:_scan_stmts` skips `ClassDef` bodies and aliased `import_module` calls.
Note: ci-pending: on run `52137312805` at snapshot time, `tests / closures` and `tests / coverage` were `in_progress`, `governance / instrument-self-tests` was `cancelled` after step 66 failed (step 143 cancelled), and `tests / nightly-status` failed on scheduled run `52033890447` (`slow` at `aa618b5`, 2026-12-27T00:49:32Z). Gate runs `52137318183` and `52137335465` failed only because `52137312805` was still running. `## Red checks` reads `none` while those reds exist.
Note: typo: `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/part-1-solver.md:3`, `part-2-actuation.md:3`, and `part-3-flow-card.md:3` repeat inline tokens (`is_throttling` / `throttled = mixing_valve.is_throttling`).
Note: policy-approval: `tvofi` posted `APPROVED` at `b535968430ff9273ad058385c3d278482c539ab4` (`2026-12-27T16:25:20Z`) under mandate `7995383668` (scope: `all`), superseding the PR body's `pending` line.
Note: no-bus-nonce: dispatch brief carried no `bus-nonce:` line; pushed to `refs/heads/probe/rev-4963-86fad596` only.

## Verification summary

- Sensitive paths: 0 changes in `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or `tests/golden/`.
- `git merge-tree --write-tree origin/main HEAD`: clean (`db93868b8bce9eb9dd25da850d86409fa42ba053`, exit 0).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`always-loaded: ~3581`, `corpus: ~71255`, `role fixer: ~6239`, `role record: ~7208`, `role policy: ~9935`).
- `python3 tools/audit/check_scopes.py --repo .`: `ok coverage tracked=23758 in_universe=2178 excluded=21580 unclassified=0`, harness citations `0`.
- `python3 tools/audit/seat/ref_privacy.py --check --base origin/main`: `38 file(s) with a push site, 14 guarded, 1621 line(s) added since 4d5b96bb0133 judged, 0 refused`.
- `python3 -m py_compile` on all 13 changed `.py` files: exit 0.
- `r12-roundend.md`: 21 headings `P849..P869`, 21 `Verdict:` lines (`ACCEPT: 5, DEFER: 7, LOG: 5, REJECT: 4`).
- 31/31 spot-checked line pins in `RECONCILIATION.md`, `r13-per-room/*.md`, and `r12-roundend.md` match `b535968430ff9273ad058385c3d278482c539ab4` (including `coordinator.py:928,977,1362,4689,6599,6630,6654,7712,8723,8726`, `pump_arbiter.py:719,772,874,1245,1259`, `zone_physics.py:299`, `mixing_valve.py:77`, `flow_lift.py:79,391,395`, `sysid.py:1942`, `climate.py:262`, `store_schema.py:302`, `inputs.py:940`, `tests/gate_lock.py:79`, `bus.sh:869`, `selftest_absorb.py:226`, `merge_pr.sh:527`, `agy_cloud_admin_merge.py:101`).
- Killed mutations: `p11_write_record.py` (`expr.id`, `f.value.id`, `For`, `With`, `NamedExpr`), `regret_oracle.py` (options merge, `step_s <= 0`, promise slicing, `decode_row` `Refuse`), `content_guard.py` (NUL filter, `have` `.rstrip(b"\r")`), `review_packet.py` (`.strip()`), `harness_headers.py` (try scan with `try_pins_first`/`try_deferred`, dynamic import, kwarg `name`, anchored `LIVE_HEADER_RE`).
- Passed self-tests: `regret_oracle.py` (83 arms), `closeout.py` (59 checks, 0 failed), `review_packet.py` (168 checks, 0 failed), `p11_write_record.py --controls` (7 alias checks + `controls_classes=1 failed=0`), `content_guard.py` (all 20 printed checks including all 3 new CRLF/NUL checks passed before 60s local timeout; `cg_rc=124`), `r10_heat_meter.py` (rc 0), `r10_slot_floor_twins.py` (rc 0, `unclassified_seams=0`), `r10_trust_relative_bundle.py` (import ok), `r12_refusal_reach.py --list` (rc 0).
- Live CI `52137312805` passed: `tests / fast (3.14, 1/4..4/4)`, `tests / mutation`, `tests / arch-instrument`, `tests / briefs`, `tests / browser`, `tests / closure-scope`, `tests / typing`, `governance / env-matrix`, `governance / policy-docs`, `governance / wave-script`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs`, `CodeQL`. Inside `governance / instrument-self-tests`: step 62 (`regret_oracle`), step 91 (`closeout`), and step 96 (`review_packet`) passed; step 66 (`cloud_relay`) failed; step 143 (`pre-PR`) cancelled.

## Round

Round 1 of PR #4963 at `b535968430ff9273ad058385c3d278482c539ab4`.
