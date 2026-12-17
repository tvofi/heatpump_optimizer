Fix review: merge 2a1aef02eb5711e6d1ad89ec4954cc1f06871d68

bus-nonce: 1ac1abc0a72f53c80d84678524fa32ee
pending-ci: gate

## Round

Delta review (tvofi 2026-11-09) of 96f1bbdc54e649a6fbd481a303f6c0309a90bcad (prior `merge`, probe/rev-4298-4b82e2ab) -> 2a1aef02eb5711e6d1ad89ec4954cc1f06871d68. The first-parent range is four merges: 5a76e6993c (ca558d8164, a mutation-ledger re-key: drops `MonthlyLedger._fuel_columns BOOLOP 2d936813`, a site now pinned on main as `_fuel_lines_sek BOOLOP c53d0e17`, and re-keys `merge_scenario_rows RETURN_DEL 1d35db6c -> 8c879142`, whose `old` text matches the merged line), 7555576aae and 5cad078731 (origin/main, up to 1a50e099de), and 2a1aef02eb (2e459b6070, one line in tests/entities.py). The brief named only the last two; the first two are ledger-only and main-only, as checked below. The PR's own config_flow.py diff is byte-identical between the two heads (`git diff 870a610b01...96f1bbdc54` vs `git diff 1a50e099de...2a1aef02eb`, +/- lines). No production delta from this PR, so the review does not widen.

## Prior findings

The verdict at 96f1bbdc54 recorded no open finding and no Carry. Its four GUARD_OFF items were resolved there and are unchanged by this delta.

## Judgement: scenario_entity as unpublished `_TARIFF`

Right. `CONF_SCENARIO_ENTITY` (const.py:574) is a price series for a hypothetical tariff. It is read only by config_flow.py:1863 (an options field), repairs.py, scenario_offer.py, scenario_savings.py and entry_config.py:165. No topology or layout file reads it, and `topology.ASSIGNABLE_KEYS` has no such key. Its siblings `price_entity`, the grid fee, the PV export price and the hybrid source cost are all `_TARIFF` already (tests/entities.py:8381, 8394-8399). A setup_topology slot would give a price input a place on the plant drawing, which the census rule (entities.py:8374-8379) rules out.

## Evidence

- Merge resolution (ev/merge_resolution.txt): `git merge-tree --write-tree <p1> <p2>` reproduces the committed tree of 5a76e6993c, 7555576aae, 5cad078731 and 2a1aef02eb exactly. The drivers report `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved` for structure_budgets, closures and D6 claims, so the main merges are git-resolved with nothing hand-edited. `git merge-tree --write-tree origin/main 2a1aef02eb` exits 0 at origin/main 1a50e099de.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at 2a1aef02eb: `ALL 3135 ENTITY CHECKS PASSED`, rc=0; the census line reads `ok every optional entity role is a setup slot or deliberately unpublished` (ev/entities_head.txt).
- Null control at 5cad078731: `FAIL every optional entity role is a setup slot or deliberately unpublished [unplaced: ['scenario_entity']; stale: []]`. Its FAIL set differs from the head's by exactly that one line; every other FAIL is a planted fixture present at both (ev/entities_null_5cad078731.txt). That run was cut at a 900 s timeout once it was past the census check.
- Round-note vacuous probe at the head prints `C 3`: LINE-REVERT UNMEASURED at config_flow.py:2056, :2077 and :2091 (ev/vacuous_probe_head.txt). At 96f1bbdc54 it prints `PASS ... C 0` (ev/vacuous_probe_96f1bbdc.txt). These are the same three `_page_schema` lines the body proves at :2061, :2082 and :2096; main's merge shifted them up by 5. I re-measured each line revert at the head with `tests/config_flow_steps.py` (unmutated: `ALL 948 checks PASSED`):
  - :2056 is killed (`NameError: name 'include_after_save' is not defined`).
  - :2077 is killed (`MultipleInvalid ... data['scenario_entity']`).
  - :2091 is killed (`1 of 948 checks FAILED`: the setup scenario_savings form omits the after-save field).
  So this is not a mutation-vacuous block (ev/line_revert_*.txt).
- Mutation proof of the delta: the only added line is the `_UNPUBLISHED_ROLES` entry. Removing it is the null control above, which fails for the stated reason.
- VERSION, RELEASE_NOTES.md and the manifest version are untouched. The manifest's only PR change is `"nuclear_whatif"`, which was reviewed earlier.
- Claim files: the delta changes `tests/golden/claimed_drift.txt` only through the driver-resolved main merge, and adds no fixture.
- Owed-red set (`merge_train.py owed-reds`): `tests / mutation`, `tests / typing`, `validate / validate-hacs`.
  - At this head `tests / mutation` is red: `MUTATION TABLE REFUSED -- 573 unpinned site(s) against 453 at the ratchet base 1a50e099de..., 120 of them added by this diff` (ev/ci_mutation_head.txt). These are the same 120 sites the prior merge verdict accepted, with each disposition under the body's `## Unpinned sites`. The body's `## Red checks` names it at 5cad078731 with the same count, so the answer carries.
  - `tests / typing` and `validate / validate-hacs` are green.
  - `tests / mutation-pins` shards were still queued or in progress at 19:17 UTC.
- CI: GitHub `classify` printed `WAIT 2a1aef02eb... pending: gate red: none` (rc 3) on every poll from 18:48:55 to 19:17:00 UTC (ev/classify_polls.txt). The review packet refused `head-ready` because classify could not read the head over GraphQL from this seat (rc 2 inside review_packet). The direct `classify --pr` call read it and printed WAIT. Owner remedy 2026-12-16: cloud CI ciproxy/4298-2a1aef02 RESULT.md reads `VERDICT: PASS` at head and target 2a1aef02eb (ev/ciproxy_RESULT.txt).
- Head confirmed: the PR's live head (REST `pulls/4298`) is 2a1aef02eb5711e6d1ad89ec4954cc1f06871d68 (ev/HEAD.txt).

## Findings

- Note: stale-figure: the body's LINE_REVERT proofs cite config_flow.py:2061, :2082 and :2096, which the main merge moved to :2056, :2077 and :2091, so the round-note probe reads them as unmeasured. This review re-killed all three at the head (see Evidence). Carry: dismissed: re-measured at the head by this review; numbering only, no code or test gap
