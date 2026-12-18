Fix review: merge 5b052582e7333400288564c1a57ab4db5829c08a

bus-nonce: cfd382bdf5435f5bf429b95a375e6e3d

Round: second review of #4331 (R11-OWNER-SETUP-PROCESS-VIEW, part P1). This is a delta review against the blocked verdict at 0f3081820b69d24cf996e7f2ba3a0cce78627712 (ref verdict/4331).

## Delta

- `review_carry.py 0f3081820b 5b052582e7` prints FRESH-REVIEW. The cause is that 6cb2dfebe3 is a merge of main with conflicts resolved by hand. The PR's own commits since 0f3081820b are b072e51d99 (CI pin rows), 8c7179fd51, 4336b69e87 and bd17be1f3e (tests/features_surface.py checks), and 99fc113154 (two ledger pins). The other commits merge origin/main (266f81f4cf, then 99d5cea938). The body says the merge conflicts in features_surface.py and claimed_drift.txt were resolved as unions.
- Production is unchanged across the delta. `git diff <merge-base>...<head> -- custom_components www` is byte-identical at 0f3081820b and at this head (the `diff` of the two is empty). Nothing widens the review.
- New tests, read in full: an emitter per zone (radiators/floor, floor/radiators, unanswered); the combi variant for every `COMBI_TANK_PRESETS` type plus `custom`, with an unknown type reading the default; wood_coil off and on; the host and role of every hosted part; and the tank draw for a 3-way valve against a 4-way valve.

## Prior block and findings

- Block (class-open: axis d12 unenumerated: emitters, combi types, wood coil): resolved. Each row the block named now has a check that reads its published value, and the matching mutant is killed (below). The body's D12 matrix names each check.
- Survivors L207 emitter, L71 combi type, L184 wood_coil and L192 room host: each is KILLED at the head by the prior reviewer's driver (ev/mutants.txt).
- Survivors the prior verdict wanted a golden or a pin to kill (L160 wood_boiler host, L161 pump_boiler role, L186 pump_dhw host, L194 pv host): each is KILLED by the new hosts-and-roles check in tests/features_surface.py.
- L113 equivalent site: the body keeps the clause and records `any(...) -> True` as an equivalent mutant. I re-derived its enumeration (ev/equiv_enum.py, ev/equiv_enum.txt): over 32 flag combinations of `layout_edges("two_tank_4way", ...)`, 0 tank sources do not feed mixing_valve. The null control on `no_valve` lists buffer_tank twice. The mutant still SURVIVES, consistent with equivalence. L113 BOOLOP `and -> or` is KILLED by the new 3-way check.

## Notes

- Note: stale-figure: `## Figures` still opens with "at the head: ALL 785 FEATURE CHECKS (surface) PASSED". The merged head prints `ALL 816 FEATURE CHECKS (surface) PASSED`, which is the figure the `## Head` section gives (ev/features_surface_head.txt). Carry: dismissed: paperwork; the correct figure is stated in the body's Head section and measured here

## Evidence

- RESULT killing check at the head: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` -> `ALL 816 FEATURE CHECKS (surface) PASSED` (ev/features_surface_head.txt).
- RESULT mutants (ev/mutants.sh, ev/mut_driver.py taken from verdict/4331, output in ev/mutants.txt): 10 of 11 KILLED (emitter, combi_type, wood_coil, room_host, boiler_host, boiler_role, dhwpump_host, pv_host, boolop_113, CONTROL_exchanger). 1 SURVIVED: four_way_mid L113 `any(...) -> True`, the recorded equivalent. The worktree was clean after every restore.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT claims: `env_drift.py --all 99d5cea938` -> `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57 committed fixture(s)`, rc 0 (ev/env_drift.txt).
- RESULT VERSION, the manifest version and RELEASE_NOTES.md are untouched in the three-dot diff (ev/version_untouched.txt).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify 5b052582e7 --pr 4331` -> `GREEN ... pending: none red: none`, rc 0 (ev/classify.txt). The cloud CI ref ciproxy/4331-5b052582 reads `VERDICT: PASS` at this head (ev/ciproxy_RESULT.md). The owed-reds set is tests / mutation, tests / typing and validate / validate-hacs; none is red at the head. The body answers its earlier reds (tests / mutation, tests / coverage-ratchet).
- Not re-derived: the 46-row ledger counts, the archscore dS, and the structure and mutation_table figures. CI's heavy runs are cited, not re-run.
- Finder's harness: none named (owner feature); the design acceptance items moved to P2 are carried in the body's `## Forward-carry`.
