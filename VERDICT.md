Fix review: merge 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3

bus-nonce: 6810fb08c52301f6955c320fbe01a763

## Evidence

- RESULT: round 1 (first review; no reviewed head). Measured head 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3 equals the PR head and the body's `## Head` (authored code head e65bed2a89 plus one delivery-row commit touching only `dev/programme/delivery/4003.md`).
- RESULT: merge base 9ad238f10823b13f1b240be891499732e53b0713. `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge-tree.txt): merges cleanly. `dev/governance/roles/` unchanged between merge base and origin/main.
- RESULT: unmodified head, `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED` (ev/doc_claims_head.txt), the null control "the same texts read against a hold one minute longer are all found" ok.
- RESULT, mutation proof re-run by the reviewer (driver ev/mut.sh, output ev/mutants.txt; each mutant restored with `git reset --hard HEAD`):
  - M1 docs/configuration.md reverted to merge base: FAIL, `configuration.md: '| Fault alarm | none | On while the pump' lacks *Fault hold* or 10 minutes`.
  - M2 translations/sv.json reverted: FAIL, `sv.json:config.user_sensors` and `.sections.plant` lack 'Felpaus' or '10 minuter'.
  - M3 `and not page_has_option` deleted: FAIL on `options.entities_pump` in every catalogue, so the exclusion is load-bearing.
  - M4 walk emptied: both the main check and the null control FAIL (`pre-fill fault help not reached`; `0 helps, 3 rows`).
  - M5 strings.json reverted, M6 de.json reverted: FAIL, naming both user_sensors helps.
  - M7 (reviewer's own) only the en.json `sections.plant` help reverted: FAIL, naming exactly that path, so the walk reaches the nested section.
  - M8, a control rather than a mutant: the `len(rows) < 3` guard disabled passes at the head. That is expected because the head has exactly 3 Fault alarm rows, and the guard only fires when a row is removed. M1 shows that a row losing the hold is caught by the per-row check.
  - ev/mutants-first-run-index-contaminated.txt: an earlier driver run whose restore (`git checkout -- .`) left the reverted files staged, so its mutants stacked. Superseded by ev/mutants.txt, and disclosed rather than used.
- RESULT, production claim: the hold applies to a fault slot set on any page. `fault_hold.py:81-87` builds `EntryConfig.from_mapping(config)` from the merged `{**entry.data, **entry.options}` (coordinator.py:3506, __init__.py:322), and `fault_hold` defaults to True (const.py:1097, entry_config.py:182). The new setup-page sentence ("With Fault hold on (the default), a fault on for 10 minutes also suspends actuation") is therefore true for the config-flow slot too.
- RESULT, class: the body names its rule (every `heat_pump_fault_entity` help on a page without the `fault_hold` option, plus every `| Fault alarm |` row). strings.json has 5 such help sites: config.user_sensors, its sections.plant, config.device_prefill, options.entities_pump (excluded by rule, carries the option), and options.modbus_prefill. The rule reaches all 4 non-excluded sites in each catalogue (M3/M4/M7). configuration.md has 3 `| Fault alarm |` rows (99, 163, 674), all read. The combined GCHV-suggestion row at configuration.md:585 names "Fault alarm (*HP Alarm*)" among eight slots as a suggestion source, not as a description of the slot, and the pre-fill row at :163 already states the hold for that suggestion. It is outside the class, and not class-open.
- RESULT: VERSION, manifest version, RELEASE_NOTES.md, tests/golden/ and both claim files are untouched by the three-dot diff. No claims needed and none moved, and no golden-bearing code changed.
- RESULT: the carries were checked. `_ml_t2x` is on origin/main (`tests/features_plan.py`). `WRITE_REASONS` and `def gated` are absent under origin/main custom_components, so the R11-OUTSIDE-DUTY-LEDGER-KEPT carry rests on a true premise. carry_audit at the head: 1 item, 1 routed, 0 unrouted.
- RESULT: figure_lint at the head reports 10 resolved, 0 not verified. The body's local-gate figures (11 of 13 ok, card.mjs heap OOM, entities.py wall-clock check) were not re-run, because CI's heavy runs are the authority (fix-review step 11).
- RESULT: no finder's harness is named (a docs/text residue of R11-OWNER-FAULT-HOLD). The control is `check_prefill_fault_hold`, built under #3872 and widened here, and its null (`minutes + 1` must find `helps + rows`) moved under M4.
- CI: `merge_train.py classify 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3 --pr 4003` printed WAIT (`pending: gate`) from 04:37 to 05:08 UTC, then exited 0 at 05:09:17: `GREEN 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3 pending: none red: none` (ev/classify.log). The review packet's digest showed `gate` as a concluded failure at render, but classify reads it GREEN at this head, and classify decides. No red at this head, so no owed-red answer is due.
- RESULT: the diff carries no actuator-write change (step 16 n/a) and no budget or metric movement (step 14 n/a). It changes only text in four catalogues, one docs row, one test and the delivery row.
