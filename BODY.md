R12-MOVE-M7-STORE-SCHEMA: the store's schema moves to `store_schema.py`, so `snapshots.py` no longer reads the layer above it. Architecture score dS +0.5850 (`layer_violations` 2 -> 1). Base: the P05 handoff bee65f63dc89236c981610813abc9e9b350405c3; this branch holds its commits and cannot merge before it.

- `store_schema.py` holds `Domain`, `DOMAINS` and the walk over a payload against it. `store.py` keeps the `Store` classes and the load boundary.
- The constants the schema shares with `accuracy.py` and `defrost.py`, which import Home Assistant, moved to `const.py` (`DERATE_MIN`, `DERATE_MAX`, `LEAD_BUCKETS`, and `STORE_VERSION` as `DEFROST_STORE_VERSION`). Without this the move reads `layer_violations` 2 -> 3 and worsens.
- Four names now cross a module line and are public: `domain_tries`, `trie_child`, `flags_apart`, `UNDECLARED`. Left private they read `private_cross_module` 2 -> 6.
- `coordinator.py` had two imports from `const`; they are one. Five lines of spent history comments left `const.py`.
- Mutation-ledger entries of the moved functions moved with them; the closure tables name the new module beside `store.py`.

Repair of round 1's review (verdict b412e67c, on c8a16288):

- `tests/features_surface.py` imports `store_schema`, not `store`, for `admitted`.
- The reasons for `DERATE_MIN`, `DERATE_MAX` and `DEFROST_STORE_VERSION` sit beside their values in `const.py`, as trailing comments: the block form read `module_excess_loc` 20076 against a budget of 20069.
- `dev/governance/dimensions/D15.md` step 4 names `store_schema.DOMAINS`. That file is policy: **this change needs tvofi's approving review.** Only the name changes.

No rule, gate, threshold or constant value is added. Combination matrix: every row stays as today, because no runtime path, stored key or declared domain differs (null control below), so no setup can be served differently.

Two changes a reviewer should check: `tools/audit/enumerate.py` `d1-stores` now reads `DOMAINS` from `store_schema.py`, and its upgrade line for the defrost record is now keyed on `const.py:DEFROST_STORE_VERSION`.

## Head

c8b3cb4a9fdd0a003dc1cb71701b70428279814a

## Mutation proof

Revert the property: append `from .store import off_domain` to `snapshots.py`, then `python3 tests/doc_claims.py`: `1 of 487 checks FAILED`, "a module importing no Home Assistant itself imports without it, but for ADR-002's named glue-reached set (D7-s1-06)  [reached beyond the set: ['snapshots']]". The score on the same mutant: `layer_violations 1 -> 2`, WORSENS. (Measured at c8a16288.)

The repair's own revert, by hand in a detached worktree at a486addafb: `tests/features_surface.py` imports `store` again, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: rc 1, `AttributeError: module 'heatpump_optimizer.store' has no attribute 'admitted'`. Unmutated, the same script passes inside the gate run below.

## Null control

`DOMAINS` together with its resolved trie has the same repr at the base bee65f63dc and at c8a16288: 23 stores, 354121 characters, sha256 ceaa6676abc8c23b2f2f8fc507001df63e663f9fca88f1126974bedb7bcee517 at both. Since c8a16288 the production delta is comments: `ast.dump` of `const.py` and of `defrost.py` is equal at c8a16288 and a486addafb, while their text differs.

`tests/stress.py` fails 1 of 136 at the head, and the untouched base bee65f63dc fails the same check on the same two scenarios (measured on the round-1 box: winter/tariff+cycle 261.7x head, 257.2x base, budget 207.3x; winter/tariff+pv+cycle 263.1x head, 256.6x base, budget 212.0x). At a486addafb, on this box: 251.8x and 252.1x.

## Figures

The head is `origin/main` merged twice into the repair commit a486addafb (at d5e61384f5, then at the head with bb113e71a6): each time the branch no longer merged without the repository's local merge drivers, which CI does not run. The one hand-resolved conflict is the import block of `coordinator.py` in the second merge: `main`'s two new imports are kept, and `admitted` still comes from `store_schema`.

- At the head, all rc 0: `tests/features_surface.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/features_dhw.py`, `tests/doc_claims.py`, `tests/finite_boundary.py`, `tests/typing_ruler.py`, `tests/closure.py selftest`, `tests/env_drift.py --claims-only`, `tests/structure.py`.
- At d5e61384f5, not rerun at the head, all rc 0: `tests/features.py`, `tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_inputs.py`, `tests/entities.py`, `tests/harness_headers.py`. The full gate on the merged tree is CI's.
- `python3 tools/pr/ci_predict.py` at the head against bb113e71a6: no predicted red.
- The lines below were measured where they name a commit.

- layer_violations 2 -> 1, dS +0.5850: `python3 tools/audit/archscore/score.py --diff bee65f63dc`, run at a486addafb.
- module_excess_loc 20069 <= 20069 at a486addafb: `python3 tests/structure.py`. The repair commit changes no budget file.
- Scoped gate over this round's delta, at a486addafb: `GATE_SCOPE=auto GATE_SCOPE_BASE=c8a1628830c2c28df3cc8ffdd92db43a9795744a GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: `MODE: SCOPED -- 40 script(s) run, 4 scoped out`, `1 TEST SCRIPT(S) FAILED`, which is `tests/stress.py` above. `tests/features_surface.py`, `tests/features.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py --all` and `tests/harness_headers.py` are among the passes.
- Not run in this round: `tests/rolling.py` (`SLOW=1` only; it passed at the second commit and this delta does not reach it), `tests/arch_score.py`, `tests/ha_contract.py`, `tests/md_tables.mjs` (scoped out of this delta).

## Red checks

No pull request, so no CI check has run and the red history is unread. `mutation` is predicted by `tools/pr/ci_predict.py` for a move, which counts moved lines as added: the pins of the renamed functions are re-keyed in the third commit. Cheaper detector: that predictor, which `prepr.sh` already runs; no new cost.

Round 1's block, `tests/features_surface.py` crashing on the moved name: the detector is that script, and it was not rerun after the second commit. No new check is owed: the gate already runs it.

Local reds of the first gate run: entities (`tests/features.py` over its frozen line count), doc_claims (the glue-reached set and a stale alias), typing_ruler (`attr-defined` on `LEAD_BUCKETS`) and harness_headers (the round-4 claims harness read `store.DOMAINS`). All four are repaired in the second commit.

`tests/stress.py` is red at the P05 handoff bee65f63dc, before this group's commits (the figures are under Null control). It is P05's to judge: R12-SIMPLIFY-P05.

## Approval

Pending: `dev/governance/dimensions/D15.md` is policy. Its one change (step 4, `store.DOMAINS` to `store_schema.DOMAINS`) needs tvofi's approving review before merge.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
