Fix review: merge dc7b175f963b4a01c423828da999365ab7304574

bus-nonce: 23403c4f983c7efda77842a3aa94a137
pending-ci: gate, tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs

## Summary

Reviewed at dc7b175f963b4a01c423828da999365ab7304574, the dispatched head. The live PR head is 56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8, a merge of dc7b175f into 735c3865 with the same tree as dc7b175f (`git diff --quiet` exits 0). `review_carry.py dc7b175f 56ffa7fb` prints `review_carry: CARRY`, so this verdict carries to that head. The change adds fi/nb/da integration catalogues, code-side tables and card dictionaries, plus parity checks. Its claims reproduce at this head, the new checks kill their mutants, the D12 matrix covers every axis the setup text reaches, and it merges cleanly with origin/main.

## Findings

- Follow-up: no test checks that the `topology._TRANSLATIONS` tables have matching keys. Mutant M2 deletes the fi entry for the 4-way layout description ("A wood tank beside the heat-pump tank; ...", topology.py:427-428). It survives `tests/features.py` (`ALL 6492 FEATURE CHECKS PASSED`), and fi installs then show that sentence in English. `tests/features_surface.py` also passes under M2. The checks compare slot labels, catalog labels and headings, never descriptions or inferred-plant reasons. The gap predates this PR: `_SV` and `_DE` have the same hole. A key-parity check (every table's keys equal to `_SV`'s, or to the English strings `describe_setup` renders) would kill it for all five languages. Carry: dismissed: pre-existing gap class shared by sv/de, outside this PR's scope; text-only fallback to English, no behaviour change

## Evidence

- Head and merge: `git merge-tree --write-tree origin/main dc7b175f` exits 0, so there is no conflict. VERSION, the manifest, RELEASE_NOTES.md and tests/golden do not change in the three-dot diff (0 lines).
- Checks at the head (outputs in `ev/`):
  - `features_surface.py`: `ALL 577 FEATURE CHECKS (surface) PASSED`. It passes under all four kernels (`cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none`).
  - `card.mjs`, run after `plan_view.py`: `ALL CARD CHECKS PASSED`.
  - `doc_claims.py`: `ALL 464 checks PASSED`.
  - `structure.py`: `STRUCTURE RATCHET PASSED`.
  - `comment_ratchet.py`: `long_units_base=2272 long_units_head=2272`, OK.
  - `closure.py select --diff fadeb8cd`: `MODE: SCOPED -- 31 script(s) run, 9 scoped out`.
  - `owner_only_channel.py`: `RESULT arms=48 failed=0`.
  - `check_scopes.py --self-test`: `SELF-TEST passed`.
  - `check_scopes.py --ref HEAD`: `ok D6 mode=files seats=11 universe=408`, largest seat s2 at 4331u. This matches the body's figures.
- entities.py: 54 FAIL lines at the head and 54 at merge base fadeb8cd. The sorted FAIL-name sets are identical (`ev/entities_fail_diff.txt` is empty, diff rc=0), so the head adds no new failure. This matches the body's comm rule.
- vacuous_probe.py (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.
- Mutants:
  - Empty `_NB` table: features_surface.py reds "every D12 setup row reads the same plant in every language ... [full/nb: English labels ['outdoor_temp_entity', ...]" (1 of 577 FAILED). This reproduces the body's topology.py:445 STMT_DEL proof.
  - M1, deleting the fi "Two tanks, one 4-way valve" entry: features.py reds "every slot label and no summary heading is English on a fi install". Killed.
  - Card language check, with translations/da.json hidden: card.mjs reds "the card carries a dictionary for every language the integration ships, and no other". Killed. The check reads both sides.
  - M2 survives: see Findings.
- D12 matrix (owner order): the rows full, no buffer, no DHW, no wood, no mixing valve, one zone, no outdoor probe and minimal each drop one axis that describe_setup reads. The perturbation check confirms each row's plant differs from full. Null control: an unknown language renders English (features.py and entities.py checks pass). Emitters, cooling, control surface and secondary-heat flag: describe_setup reads none of these keys, so the tables change words only. I accept the body's "unreached" claim for these.
- CI: the dispatched head dc7b175f has no check runs of its own; CI runs on 56ffa7fb (same tree). `merge_train.py classify` prints `WAIT ... pending: gate red: none` (rc=3) on both heads after more than 30 minutes, hence the `pending-ci` line. `owed-reds`: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs.
- review_packet refusals: `classify unreadable` came from GraphQL being unavailable to the packet tool, and its direct REST re-run reads WAIT. `moved-head` is the no-op merge above. `head-note` is stale: the live body's `## Head` names dc7b175f.

## Notes

- Note: wording: the body states the fi/nb/da text has had no native-speaker review. That is a product-quality caveat, not a code or test defect.
