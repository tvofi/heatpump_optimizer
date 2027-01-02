Fix review: merge 0b422d248b0ecd974b181d3047b406cca68de8d3
R13-ASSISTANT-REMOVAL, live review. Branch handoff-wip/r13-assistant-removal-wip, merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. Nine findings sent (FOUND.tsv), all nine settled by own runs. The verdict is for 0b422d248b and not for 073a541268, where tests/harness_headers.py is red (finding 9).
Docs: none owed. The release line stands in BODY.md; two words of it are wrong, see Notes.

From 073a541268 to the verdict's head, delta read whole
- 56c7f9fb1b takes the two removed service schemas out of dev/audit/rounds/round4/D6/claims.py, where the harness stopped. 0b422d248b commits the two files the harness then writes, claims.json and claims.md: services 18 to 16, with an optional entry_id 14 to 12, option pages 31 to 30, links 119 to 118, every row still true.
- Own runs: tests/harness_headers.py at 56c7f9fb1b fails 1 of 123 checks, the two uncommitted files; claims.py at 0b422d248b exits 0, writes both files and leaves the tree unchanged. The whole script at 0b422d248b: exit 0, ALL 123 HARNESS HEADER CHECKS PASSED.

Not this change's: the browser red "every rendered SVG shape and text lies within viewBox"
- Process view, Norwegian, 768 and 375 px, the word "Varmtvannssirkulasjon" (case M26_S6). Own runs: the same check fails with the same two cells at the base 4989674191 and on this branch (c4fbd821a2; the card script has not changed since).

Followed to the end and right
- Nothing else used a deleted piece: every function, class and constant of the two removed modules, 156 keys of strings.json and the six translations, the card's section and its words, the after-dependency on ai_task, the test stub. Scanned again at 0b422d248b: code, tests, tools, documents, blueprints and workflows name none of it, except the one sentence in docs/configuration.md:1950 that says the two actions are gone.
- No stored key exists that could be left behind: in all 20 tags from v11.0.0 to v12.0.0 the removed modules write no store, no issue and no entity. The saved answers are ordinary options and stay.
- Update in a real Home Assistant 2026.12: v12.0.0 with both services used, six approved values stored, an options flow and a set-up flow open; then 5bffd34840. The entry loads, options 21 to 21, data 2 to 2, services 18 to 16, no repair, no trace in diagnostics, stored files or states; the two open flows end as unknown flows, as at the base; reload and removal work. All 232 remaining options pages open.
- A call to a removed service raises Home Assistant's own "service not found", and an automation that uses one gets its own repair. docs/configuration.md says so.
- The six issues (5105, 5205, 5224, 5265, 5324, 5647) lie wholly in the removed pages: the finders' harnesses count at the base as reported and at the head stop because the module or page they drive is gone; the false sentences are gone from the documents.
- Mutation ledger: 12,840 rows, each names a line that still stands; 269 dropped rows, each names one that is gone. Eight of the ten re-pinned rows re-driven: each turns tests/config_flow_steps.py red, the unchanged tree is green.
- Runs: setup_check 395 of 395, doc_claims 493 of 493, features_surface pass (eda0808862); config_flow_steps 1,447 pass (bc73e78ce8); env_drift --all exit 0 with 57 fixtures, card_drift 6 states moved and claimed, 44 identical (c4fbd821a2); structure, page pictures, keyboard walk, closure.py no-copies and selftest pass (073a541268). Both new pictures looked at, light and dark. VERSION and RELEASE_NOTES.md are untouched.

No whole gate run exists at any head, so CI must show these green before the merge
- entities, features_plan, features_actuation, features_cycle, features_dhw, features_inputs, features_model, guard_pins, cycle_lane, and the score pair. I ran none of them to the end. None names a removed piece.
- Taken from the fixer's report, not run by me: the two rows re-pinned to tests/features_surface.py (services.py _entry_id_schema, settings_index.py _fields), and the group's update test at the base (four of five checks red).

Notes
- BODY.md, release line: "Quick setup now reads" and "the new Set-up check page". Both came with v12.0.0 (its RELEASE_NOTES.md lines 3 and 25; async_step_quick_setup there already runs the device page first). Without "now" and "new" the line is right.
- BODY.md, Red checks, names a second red of harness_headers.py, sysid_estimator_frontier.py over its CPU-time bound. My run at 56c7f9fb1b has that check green.
- tests/features_surface.py:15810-15821 reads README.md, docs/*.md and blueprints/**/*.yaml; its list in tests/closures.json holds none of them, so the closure check will say UNDER-SCOPED until the automatic repair.
- dev/audit/harnesses/r12_simplify_p14_ab.py:57 still imports the removed module.
- Together with R13-CARD-DRAWINGS the page pictures fail (run with 8946bc1f8b): pages.json records 740 px for the Setup page, the merged card draws 584. Whichever lands second redraws setup-light.png, setup-dark.png and their two records, and merges tests/golden/card_claimed_drift.txt.
