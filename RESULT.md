INCOMPLETE
R13-ASSISTANT-REMOVAL, live review. Branch handoff-wip/r13-assistant-removal-wip, newest head read 073a541268b711f6091487524351de04278ff619, merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. No frozen head yet, so no verdict. Findings with their state: FOUND.tsv. Nothing is open at 073a541268.

Followed to the end and right
- Nothing else used a deleted piece: every function, class and constant of the two removed modules, 156 keys of strings.json and the six translations, the card's section and its words, the after-dependency on ai_task, the test stub.
- No stored key exists that could be left behind: in all 20 tags from v11.0.0 to v12.0.0 the removed modules write no store, no issue and no entity. The saved answers are ordinary options and stay.
- Update in a real Home Assistant 2026.12: v12.0.0 with both services used, six approved values stored, an options flow and a set-up flow open; then 5bffd34840. The entry loads, options 21 to 21, data 2 to 2, services 18 to 16, no repair, no trace in diagnostics, stored files or states; the two open flows end as unknown flows, as at the base; reload and removal work.
- A call to one of the two removed services raises Home Assistant's own "service not found", and an automation that uses one gets its own repair. docs/configuration.md says so.
- All 232 remaining options pages open (239 at the base).
- Mutation ledger: 12,840 rows, each names a line that still stands in its function; 269 dropped rows, each names one that is gone.
- The checks removed from the scripts that stay covered only the removed feature.
- Both new pictures of the Setup page looked at, light and dark: right.
- Runs: setup_check 395 of 395, doc_claims 493 of 493, features_surface pass (eda0808862); config_flow_steps 1,447 pass (bc73e78ce8); env_drift --all exit 0 with 57 fixtures, card_drift 6 states moved and claimed, 44 identical (c4fbd821a2); structure, page pictures (P40) and the keyboard walk pass (073a541268).

Not settled
- Running: the ten re-pinned mutants against the scripts they now name, the group's update test on the old code, the rest of card_browser, entities, the smaller gate scripts.
- The release line that tells a person who used the two services is not in the fixer's result ref yet.
- On the frozen head: delta, mutation table, closures, no-copies.

Together with R13-CARD-DRAWINGS (8946bc1f8b) the page pictures fail: pages.json records 740 px for the Setup page, the merged card draws 584. Whichever lands second redraws setup-light.png, setup-dark.png and their two records, and merges tests/golden/card_claimed_drift.txt.
