R12-MOVE-M7-STORE-SCHEMA: the store's schema moves to `store_schema.py`, so `snapshots.py` no longer reads the layer above it. Architecture score dS +0.5850 (`layer_violations` 2 -> 1). Base: the P05 handoff bee65f63dc89236c981610813abc9e9b350405c3; this branch holds its commits and cannot merge before it.

- `store_schema.py` holds `Domain`, `DOMAINS` and the walk over a payload against it. `store.py` keeps the `Store` classes and the load boundary.
- The constants the schema shares with `accuracy.py` and `defrost.py`, which import Home Assistant, moved to `const.py` (`DERATE_MIN`, `DERATE_MAX`, `LEAD_BUCKETS`, and `STORE_VERSION` as `DEFROST_STORE_VERSION`). Without this the move reads `layer_violations` 2 -> 3 and worsens.
- Four names now cross a module line and are public: `domain_tries`, `trie_child`, `flags_apart`, `UNDECLARED`. Left private they read `private_cross_module` 2 -> 6.
- `coordinator.py` had two imports from `const`; they are one. Five lines of spent history comments left `const.py`.
- Mutation-ledger entries of the moved functions moved with them; the closure tables name the new module beside `store.py`.

No rule, gate, threshold or constant value is added. Combination matrix: every row stays as today, because no runtime path, stored key or declared domain differs (null control below), so no setup can be served differently.

Two changes a reviewer should check: `tools/audit/enumerate.py` `d1-stores` now reads `DOMAINS` from `store_schema.py`, and its upgrade line for the defrost record is now keyed on `const.py:DEFROST_STORE_VERSION`.

## Head

c8a1628830c2c28df3cc8ffdd92db43a9795744a

## Mutation proof

Revert the property: append `from .store import off_domain` to `snapshots.py`, then `python3 tests/doc_claims.py`: `1 of 487 checks FAILED`, "a module importing no Home Assistant itself imports without it, but for ADR-002's named glue-reached set (D7-s1-06)  [reached beyond the set: ['snapshots']]". The score on the same mutant: `layer_violations 1 -> 2`, WORSENS.

## Null control

`DOMAINS` together with its resolved trie has the same repr at the base and at the head: 23 stores, 354121 characters, sha256 ceaa6676abc8c23b2f2f8fc507001df63e663f9fca88f1126974bedb7bcee517 at both. The loader code is unchanged text apart from the renamed names. `python3 tests/finite_boundary.py` passes all 164 checks at the head.

`python3 tests/stress.py` fails 1 of 136 at the head, and the untouched base bee65f63dc fails the same check on the same two scenarios on the same box: winter/tariff+cycle 261.7x head, 257.2x base (budget 207.3x); winter/tariff+pv+cycle 263.1x head, 256.6x base (budget 212.0x).

## Figures

- layer_violations 2 -> 1, dS +0.5850: `python3 tools/audit/archscore/score.py --diff bee65f63dc`
- module_excess_loc 20070 -> 20069, re-recorded: `python3 tests/structure.py`
- Full gate (the diff touches `tools/ci/selftest_closures.json`), `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh`: at the first commit five scripts red (entities, doc_claims, typing_ruler, stress, harness_headers); after the second commit entities, doc_claims, typing_ruler, harness_headers, features, rolling, finite_boundary and structure pass, rerun alone; stress is the base's red above. The other scripts were not rerun after the second commit.

## Red checks

No pull request, so no CI check has run. `mutation` is predicted by `tools/pr/ci_predict.py` for a move, which counts moved lines as added: the pins of the renamed functions are re-keyed in the third commit. Cheaper detector: that predictor, which `prepr.sh` already runs; no new cost.

Local reds of the first gate run: entities (`tests/features.py` over its frozen line count), doc_claims (the glue-reached set and a stale alias), typing_ruler (`attr-defined` on `LEAD_BUCKETS`) and harness_headers (the round-4 claims harness read `store.DOMAINS`). Each is found by running that script; all four are repaired in the second commit.

`tests/stress.py` is red at the P05 handoff bee65f63dc on this box, before this group's commits (the figures are under Null control). It is P05's to judge: R12-SIMPLIFY-P05.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
