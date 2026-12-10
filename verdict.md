Fix review: blocked 15636000e0deb6d1c7da04ead8a602654200fc7e mutation-vacuous: topology.py _FI/_NB/_DA layout-catalog entries added by 7b478413 (Valve on the upper floor, lower floor fed direct; Separate lower floor shunt; their description, requirement and known-layout note) survive deletion: all 15 removed, ALL 616 FEATURE CHECKS (surface) PASSED

bus-nonce: 0a1980a539d1a0070a40359f1016675c

## Block

- Mutation proof (fix-review.md step 1) for the delta's production commit `7b478413` (`topology._FI`, `_NB`, `_DA`). It adds seven phrases to each of the three tables. The two buffer phrases ("System water", "System water temperature") are killed. The five lower-floor layout-catalog phrases are not:
  - "Valve on the upper floor, lower floor fed direct"
  - "Separate lower floor shunt"
  - the valve layout's description ("Only the upper floor circuit sits behind the valve; ...")
  - the shunt's known-layout note ("A second shunt on the lower floor circuit. ...")
  - the requirement ("a throttling valve, two zones, and no wood-tank probe (...)")
- Mutant: all 15 entries removed together, whole entries, by `ev/mut_layout.py` (27 lines; `topology.py` still parses). Result: `ALL 616 FEATURE CHECKS (surface) PASSED` (ev/mutant_layout_all.txt).
- The single mutant removing the nb "Separate lower floor shunt" entry also survives: `surface=[ALL 616 FEATURE CHECKS (surface) PASSED] card=[ALL CARD CHECKS PASSED]` (ev/mutants_delta.txt).
- No other closure script reads these tables. Only `tests/features_surface.py` names `_NB`, `"nb"`, `TOPOLOGY_SLAB_SHUNT` or "lower floor shunt" among `tests/*.py` and `tests/*.mjs` Under the same mutant, `tests/config_flow_steps.py` prints `ALL 797 checks PASSED` (ev/mutant_layout_closure.txt). `entities.py` hit a CI-artifact fetch error (HTTP 502), so it gave no reading. I stopped `features.py` and `doc_claims.py` before they finished; neither names these tables.
- Cause: the PR's all-languages check ("every D12 setup row reads the same plant in every language, with every slot label and summary heading translated") reads slot labels and summary headings, not the layout catalog. Main's R11-SEAM-product-text catalog check covers only en, sv and de. A `lower radiators` install in fi, nb or da therefore falls back to English catalog text, and nothing goes red.
- Remedy: extend the language check, or main's catalog matrix, to fi, nb and da on the contradicted rows (catalog `label`, `description` and `requirement` translated). Show it killing this mutant, with the null control that the agreeing rows stay byte-identical.
- The vacuous probe prints `rule A 0, B 0, C 0` (ev/vacuous_probe.txt), so the probe misses this survivor. The hand mutant decides it.

## Findings

- `tests / nightly-status` and `governance / instrument-self-tests` are red at the head. classify prints `RED ... introduced: 2`, naming the steps "Show a planted owner-only canary reaching no public path of the audit pipeline" and "Show the self-tests outside tools/audit/seat/ refusing their own fixtures". Both fail in `check_scopes` (job log: `FAIL SCOPES null ...`; `null control: the live D5 and D6 pass the cap and the line: False`).
  - `check_scopes.py --ref` prints the same refusal at the PR's main parent `84b68dc994` and at origin/main `2c2d7a2dc3`: `FAIL D5 ... over ledger.max_units 4500: s10 holds 4564 units`. s10 is 445 files, 4564 units at all three refs.
  - At `b94598f6`, the PR's previous head, it exits 0 (ev/check_scopes_refs.txt). So the red arrives with main's merge, not with this PR's diff.
  - It does not decide this verdict, which blocks on the mutant above. Carry: dismissed: inherited from main, which fails the same check_scopes D5 s10 cap at 84b68dc994 and 2c2d7a2dc3

## Evidence

- RESULT scope: delta over reviewed head `b94598f6`. `review_carry.py b94598f6 15636000` prints `FRESH-REVIEW`, because `3e201b0d` is not the automatic merge of its parents. There are three branch commits: `3e201b0d` (merge of origin/main `84b68dc994`), `7b478413` (fi/nb/da strings), `30b744f3` (`tests/doc_claims.py` term triples). `15636000` is the orchestrator's merge of `30b744f3`.
- RESULT merge resolution: `3e201b0d`'s only hand-resolved file is `tests/features_surface.py`. Its sorted lines equal the union of the auto-merge's two sides, apart from 2 blank lines and one `)`. Main's section is kept, then the PR's section.
- RESULT previous finding: the verdict at `b94598f6` was `merge` with no findings, so there is nothing to re-check.
- RESULT head checks (ev/head_checks.txt):
  - `ALL 616 FEATURE CHECKS (surface) PASSED`
  - `ALL CARD CHECKS PASSED`
  - doc_claims `ALL 465 checks PASSED`
  - `STRUCTURE RATCHET PASSED`
  - `comment_ratchet: OK`
- RESULT null control: at `3e201b0d` the surface suite prints `1 of 616 FEATURE CHECKS (surface) FAILED` on the System water phrases, matching the body.
- RESULT mutants that are killed (ev/mutants_delta.txt):
  - fi "System water" deleted: the surface check fails (1 of 616).
  - fi card `health.input_buffer_tank_temp_entity_system_water` deleted: `3 CARD CHECK(S) FAILED`.
  - da card `health.input_floor_return_temp_entity_radiators` deleted: `3 CARD CHECK(S) FAILED`.
  - The da-throttle line in that file is my driver's error (it deleted the value line of a two-line entry, a syntax error) and counts for nothing. The whole-entry mutant above replaces it.
- RESULT translations (ev/translation_parity.txt, ev/reworded_coverage.txt):
  - fi, nb and da have exactly en.json's keys and placeholders.
  - All 13 en keys that main added or reworded between `b94598f6` and the head were changed in each of fi, nb and da.
  - The `_FI`, `_NB` and `_DA` tables each hold 61 entries, the same key set as `_SV` and `_DE` (ev/table_parity.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 15636000` exits 0 at origin/main `2c2d7a2dc3`.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.
- RESULT CI: `merge_train.py classify` exits 1: `RED 15636000e0deb6d1c7da04ead8a602654200fc7e pending: gate red: none introduced: 2` (ev/classify_red.txt). `owed-reds` prints coverage-ratchet, fast (3.14), mutation, typing and validate-hacs. The two red checks are outside that set, so no `## Red checks` answer is owed.
- VERSION, the manifest version and the RELEASE_NOTES.md heading are untouched by the branch commits.
- Body figures re-derived: 616 surface checks, red at `3e201b0d`, doc_claims 465 checks.
- Not re-derived: `entities.py` five FAILs at `3e201b0d`, `card_drift` 50 states, `closure.py select` 31 scripts.
- D12: the delta adds text for an existing plant axis (two-zone, lower floor emitter) and adds no new axis. That axis's catalog rows are the unkilled ones above.
- Round 3 of review for this PR.
