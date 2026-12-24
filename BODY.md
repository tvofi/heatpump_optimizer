The layout editor answered a drawing that matches no layout with "Closest: X", ranking every catalog entry, so X could be a layout `apply_topology` refuses. `LayoutEditor.evaluate` now ranks only the entries this install can store (`R12-SEAM-plant-shape-F`, `ADR-R12-004`).

**None of the group's six findings is built.** The round-12 claim, evidence and harness of D2-s1-02, D2-s1-03, D2-s1-04, D2-s2-03, D2-s2-04 and D17-s1-03 are still not on origin: 964 round-12 branches were searched under `dev/audit/rounds/round12`, `dev/programme/round12` and `dev/programme/rosters`, plus the round-12 D2 and D17 finder and re-verify branches whole, and every hit is an id, class, severity or verdict. They were not re-measured and are not dismissed: each stays an open carry of round 12 on this group's entry in `handoff/audit-r12-roster`, waiting for its text.

What is built is lead 8 of the round-12 judge file for D5/D6 (`topology.py` catalog / card `LayoutEditor.evaluate`, from D5-s4-16): "The editor steers the user to a layout it cannot store". It reproduces at the base. It named the unmodelled slab shunt, as reported, and more often a selectable layout this install lacks the valve, zone or probe for. Both are refused by the same service, so both are closed by one predicate, the catalog's own `valid`.

- A layout drawn exactly still explains itself: "needs ..." or "not selectable" is unchanged.
- An install always has a storable layout: `topology_layout_valid` accepts `no_valve` without a throttling valve and `single_tank_valve` with one. The added precondition check asserts it on every plant cell.
- Rejected pipes are now the ones the storable layout lacks, so they agree with the sentence.

The text findings the brief lists (D5-s4-16 and the rest) describe no sentence this diff changes; they stay with their text groups.

Alternative, not taken: skipping only `selectable: false` closes the reported instance and leaves the larger half (mutant A below: 781 bad answers remain).

## Head

`238dd63fe8463eb04b9132478fff2cdd4bd49846`, base `origin/main` `7e94959af0a127d22db05755fe12af788637afbf`, not stacked: no open pull request touches the card or `tests/card.mjs` (read 2026-12-24).

## Mutation proof

Each break by hand in its own worktree of this head, `tests/card.mjs` whole:

- A, the narrower predicate (`if (!entry.valid)` -> `if (entry.selectable === false)`): 3 red: "a layout the configuration cannot run explains what it needs", "a catalog without requirement text degrades, never 'undefined'", and the added "the layout editor's closest layout is one this install can store, on every plant cell" (781 of 1313).
- B, the unstorable entry ranked again (`continue` deleted): 6 red, among them both added checks: "a drawing near the unmodelled layout is steered to a storable one" and the plant-cell one (925 of 1313).

On the unfixed card with the two checks added, the same two are red.

## Null control

Exact-match, "needs" and "not selectable" verdicts: 120 of the 1489 drawings, 0 differ between base and head.

D12 matrix, one pipe added to or removed from every catalog layout, over the 980 installs of `tests/plant_cells.py` (24 distinct catalogs: zones x valve x wood x hot water x buffer, and each optional part). "Closest" names a layout the install cannot store:

| | base | head |
|---|---|---|
| the unmodelled shunt | 281 of 1369 | 0 of 1369 |
| a selectable layout this install cannot run | 707 of 1369 | 0 of 1369 |

No option key, model or payload changes: the diff is the card and its test, and no golden is in the scope.

## Figures

- The null-control counts: a scratch probe driving the production `LayoutEditor.evaluate` over `python3 tests/plant_cells.py`; the added check in `tests/card.mjs` holds the same property over the same installs.
- The verifier's `h_editor.mjs` (`handoff/audit-r12-verify-d5-late`, `harnesses/s4/`, sha1 adabc53a0558a941f0d190479025542284c88c45), on a two-zone valve install without a wood probe: base "Closest: Separate slab shunt.", head "Closest: Valve on the radiators, slab fed direct."
- Seams that read the catalog's storability: the `apply_topology` schema and `_layout_in_force` in `services.py` (already guarded), the exact match in `evaluate` (already guarded), the closest search in `evaluate` (closed here).
- `python3 tests/structure.py`: passed, nothing raised.
- `python3 tools/audit/archscore/score.py --diff 7e94959af0a127d22db05755fe12af788637afbf`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/closure.py select`: MODE: SCOPED, 10 scripts. Every one exits 0 at this head, run as single scripts: `tests/card.mjs` (1997 checks), `tests/features.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/card_drift.mjs`, `tests/plan_view.py`, `tests/class_ratchet.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/arch_score_head.py`.

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
