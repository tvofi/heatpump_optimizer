R11-D12-WOOD-MIX-PROBE-TEXT (items 889297f5, 08f6bf71 of R11-D12-wood-plant, #4147, design W5). Carry 0 (items 889297f5 and 08f6bf71, from r11-d12-wood-plant) is built in this pull request. Without the two-tank model, `tank_levels` hands the external-heat detector `hp_tank_temp` = the buffer probe reading, or the hot-water probe on a combi tank, and otherwise None. `ExternalHeatDetector` then returns free heat 0 and wood energy None. No setup surface said this. The buffer_tank_temp_entity description named only standing-loss learning. The valve_outlet_temp_entity description said "with the tank sensors" and did not name which one. Both descriptions now name the buffer probe as the heat-pump side of the wood mix without the two-tank model, with the combi-tank exception, in `strings.json` and in the en, sv and de catalogues. This diff changes text only; no production code moves.

Wording: the new text follows the copy-style rule of R11-SEAM-product-text (`dev/audit/rca/R11-N-copy-style.md`): sentence case, no quote marks added, and no degree figure. Each language uses the same name for the two-tank model as its own existing text: "two-tank model", "tvåtanksmodellen" and "Zwei-Speicher-Modell" (the `two_tank_layout` descriptions at translations/*.json line 319). The tank term follows the same rule: "combi tank", "kombitank" and "Kombispeicher" (line 909).

Alternatives considered:
- Name the probe in the plan only (a repair issue or diagnostics). Rejected: the gap is at setup, where the probe is chosen. Translations are the existing mechanism for that surface (fixer.md step 17).
- Match the field's exact label in the check. Rejected: the sv and de labels do not read grammatically in the middle of a sentence. The check uses a per-language term for the buffer tank instead, matched without regard to case.

## Head

`4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

b5bb483f1c87dcd3091a3b0d70eb85f0b347fcbe, measured on 2026-12-09 UTC, on base 8ce7daeccd8a3be96775732c83effaf88c0676f4 (origin/main at the fork and at the measurement).

## Mutation proof

Killing check: `check_wood_mix_probe_text` in `tests/doc_claims.py`, run alone (load `tests/doc_claims.py` with `PYTHONPATH=tests/hastub`, call `check_wood_mix_probe_text()`, exit with `R.close`), and also run inside the full `python3 tests/doc_claims.py`. The check was first written as a block of `tests/features.py`. It moved because that file is line-frozen: `tests/entities.py` refused "tests/features.py has 106426 lines, above the 106383 tests/features_frozen_budgets.json records". `tests/features.py` is now byte-identical to the base.
- The base fails it. Run with the catalogues checked out at the merge base, it prints `1 of 1 wood mix probe text FAILED` (rc 1), with 8 open pairs: each of strings.json, en, de and sv reports "buffer description silent on the wood mix off the two-tank model" and "valve-outlet description does not name the buffer probe off the two-tank model".
- The fix reverted fails it. `mutant_run.py --spec <8 mutants> --cmd '<killing check>'` takes each changed description line back to its base text, one at a time per file and key. Output: `SURVIVED NULL`, then `KILLED` for each of `strings.json:buffer_tank_temp_entity:REVERT`, `strings.json:valve_outlet_temp_entity:REVERT`, `en.json:…`×2, `sv.json:…`×2 and `de.json:…`×2 (8 of 8). The spec is built by diffing each catalogue against the merge base: each mutant's `old` is the head line and its `new` is the base line.
- An edit that keeps the role text passes it. The same 8 lines, each with " Inert." appended (valid JSON), give `SURVIVED NULL` and 8 of 8 `SURVIVED`. The check therefore kills the removal of the role text and not just any edit.
- `mutant_run.py --probe` printed `VACUOUS … rule B` for all 8. This is an artefact of the instrument on JSON files: its inert edit appends `# mutant_run vacuity probe` (`INERT`, tools/audit/seat/mutant_run.py), which makes any JSON catalogue unparseable, so every reader fails on it. The valid-JSON inert run above is the control that rule B stands in for. Its `rule C` advisories have the same cause: each spec `old` starts with the preceding newline so that it is unique in the file. Carry: see `## Friction`.
- No Python line is added under `custom_components/`. `mutant_run.py --list --diff <base>...HEAD` printed no mutants, so prepr's `MUTANT_CMD` pass draws nothing.

## Null control

- Two-tank install: its mix credit does not depend on the buffer probe, and its reading is unchanged. The existing 72-cell matrix `R11-D12-wood-hp-tank-probe` (tests/features.py, `_r11wp_grid`) passes at the head. Its two-tank quadrants with no buffer probe read the plan seed `S` (41.0, 43.0), which feeds wood energy, displacement and free heat. Run with `features_block.py --emit-prelude` then `features_block.py --prelude …` from "# --- R10-BUFFER-OPENLOOP (D12-s1-01)" to "# R11-D12-WOOD-MIX-PROBE-TEXT (design W5)": `ALL 8 FEATURES BLOCK PASSED`.
- No production code, constant or schema changes. The diff under `custom_components/` is two description strings per catalogue: the three buffer_tank_temp_entity occurrences and the one valve_outlet_temp_entity occurrence in each of 4 files. Goldens cannot move, because no solver input changes.

D12 combination matrix (axes this text describes: layout {two-tank model, not}, combi tank {yes, no}, buffer probe {mapped and reading, unmapped, unavailable}, hot-water probe {same three}, plan seed {present, absent}, wood {furnace on, gated off, no wood probes}). Every row is tested by the existing checks `R11-D12-wood-hp-tank-probe` (72 cells, plus 4 gated-off arms), which pass at the head as above. The new text states the outcome of each row:
- Not the two-tank model, not combi, buffer probe unmapped or unavailable: hp_tank_temp None, wood energy None, free heat 0 (`-` cells). The text says "without it a fire earns no credit".
- Not the two-tank model, combi, buffer probe absent, hot-water probe reading: the hot-water reading (`D` cells). The text says "unless … a combi tank whose hot water probe reads".
- Any layout, buffer probe reading: the buffer reading (`B` cells). The text says "this probe is also the heat-pump side of the wood mix".
- Two-tank model, no probe, plan seed present: the plan state (`S` cells). The text limits its claim to "no two-tank model" or "without the two-tank model".
- Wood gated off or no wood probes: no free heat (gated-off arms). The text is conditioned on "with a wood furnace".

## Figures

- New check at the head: `check_wood_mix_probe_text` passes (`ALL 1 … PASSED`). With the catalogues at the merge base it fails with 8 open pairs (4 catalogues × 2 keys).
- Class enumeration (step 8, the brief's rule): `grep -n "buffer_tank_temp_entity\|valve_outlet_temp_entity" custom_components/heatpump_optimizer/translations/en.json custom_components/heatpump_optimizer/strings.json`. It returns 10 lines per file. Dispositions:
  - lines 229, 274 and 680 (buffer data_description in config user_sensors, options, and the third flow step): closed in this diff.
  - line 941 (valve-outlet data_description): closed in this diff.
  - lines 213, 263, 673 and 924 (field labels): name the field only and carry no role claim; no change.
  - line 2709 (a service-field description citing the key as an example): no role claim; no change.
  - The same lines in sv.json and de.json are covered by the new check over `SHIPPED_CATALOGUES`. The check also refuses a shipped language that is missing from its terms table, so a fourth catalogue fails until it is written.
- Neighbour seam: the wood_tank_top_entity description already says its energy is "counted only above the buffer tank temperature plus 2 °C" (en; sv and de alike), so it is already guarded.
- Revert mutants: `mutant_run.py --spec` gives 8 of 8 KILLED and NULL SURVIVED. The inert control gives 8 of 8 SURVIVED (commands in `## Mutation proof`).
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels <killing check>` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Gate scope: `python3 tests/closure.py select --diff <merge-base> --workdir <dir>` printed `MODE: SCOPED -- 13 script(s) run, 27 scoped out.` The 13 scripts are arch_score_head, config_flow_steps, deployment_shape, doc_claims, entities, env_drift, features, features_plan, features_surface, golden, harness_headers, plan_view and card.mjs. At 914e5b7 (catalogues plus the check in features.py), each of them other than features.py passed with `PYTHONPATH=tests/hastub`, as did run.sh's closure selftest and layout.py. golden printed "NO UNCLAIMED DRIFT: 56 scenario(s)" and "NO STALE FIXTURE: 56". The exception was entities.py, at 4 of 2926: the features.py line freeze, which this head clears by moving the check. The delta from there to this head touches only tests/doc_claims.py (+45) and restores tests/features.py to the base. At this head: `tests/doc_claims.py` printed ALL 462 PASSED, `tests/entities.py` ALL 2926 PASSED, and `tests/structure.py` STRUCTURE RATCHET PASSED. features.py itself was not run whole, and CI runs it: its changed region at 914e5b7 was the moved block alone, run through features_block.py, and the R11-D12-wood-hp-tank-probe block passed with ALL 8.
- Round-note probe: `python3 vacuous_probe.py --repo . --head HEAD --base <merge-base> --body BODY.md` (proto/vacuous-probe) printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `tests / nightly-status` (run 48286660201, job 148245669059): unrelated to this diff. It reads main's last scheduled nightly (run 48199695425, `slow` failed on main); the repair is in flight in #4183, outside this pull request. Not a required context on `main-protect`.

## Forward-carry

none

## Friction

- mutant-run-json-inert: unenforced: `mutant_run.py --probe`'s inert edit is a `#` comment line, so on a JSON file (translations, strings.json) every check that parses the file reads as rule-B VACUOUS. A text-only translation fix cannot get a `PROOF` line, and the seat has to run a valid-JSON inert spec by hand. Carry: dismissed: instrument behaviour outside this group's files; the hand control is in `## Mutation proof`.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


