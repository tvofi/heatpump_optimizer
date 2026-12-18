Fix review: merge 65653bdab71506ce6363cb37d63bb7013f428e9a

bus-nonce: 8cc467ce23b04fe69de6bf644fff4b6f

Round: second (delta review against 7168fb476b884b896f894af261c9e7ad36d089f6, whose verdict was blocked class-open on the D12 matrix).

## Findings

- The prior block is resolved. The body's `## D12 matrix` now has rows for `building_preset`, `heat_curve`, `entities_pump` and `rooms`, each naming the check the prior verdict cited. It also adds rows for metering, grid, scenario savings, tuning, learning, comfort/away, thermal model and the device pages. All 16 named check strings are in `tests/config_flow_steps.py` at the head (`ev/d12_row_checks.txt`; the `quick_setup` string is split across two literals at :8261-8262). Carry: dismissed: resolved at this head
- The prior finding on the proof-line spelling is still open in the body. `vacuous_probe.py` on the body as written prints `rule C 51`, because the body writes `<file>.py:<line>:LINE_REVERT` and the probe reads `<file>.py:<line> LINE_REVERT`. With that colon read as a space it prints `C 1`: `config_flow.py:1479`, a blank head line whose revert re-adds `_TOP: Final = "top"`. `_TOP` has no reference in `custom_components/` or `tests/` at the head, so the mutant is equivalent. The body says it is equivalent under its old line number (:1545), but not in a form the probe reads. This is not a vacuous survivor: every other line revert is killed (the prior round's sweep: 55 KILLED, SURVIVED NULL). The production own-diff has not changed since then, so that sweep carries. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- The two prior notes are not settled by this PR. First, the `_MENU_NODES` row LINE_REVERTs are killed at import by `NameError`, not by placement; the hand mutants m1-m12 in `verdict/4324` re-proved the behaviour. Second, Back is asserted on two submenus only. Carry: R11-OPTIONS-FLOW-CONSOLIDATION

## Evidence

- Head `65653bdab71506ce6363cb37d63bb7013f428e9a` is the PR head: `refs/pull/4324/head` and REST `pulls/4324` .head.sha, author `hpo-author[bot]`.
- Delta `7168fb47..65653bdab71506ce6363cb37d63bb7013f428e9a`: first-parent commits `328507e2f0` (merge of main `d04a1285ea`, automatic) and `65653bdab7` (merge of `548c667a37`; the tree is identical to `548c667a37`). `review_carry.py` prints FRESH-REVIEW, because `548c667a37` (merge of main `edecd2c82e`) is not the automatic merge.
  - Its only hand resolution is a README.md conflict on the Learning Run System Identification button row. It keeps main's wording ("Refuses a press with an error") and the PR's menu path ("Learning, diagnostics & reset"). The D6 claims files were merged by the `d6_register.py` drivers.
  - The PR's own three-dot diff under `custom_components/` is byte-identical at `7168fb47` (base `99d5cea938`) and at the head (base `edecd2c82e`): PROD-OWN-DIFF-IDENTICAL. Main's production changes in the range touch only `process_plant.py`, `scenario_offer.py` and `topology.py`, none of the flow files.
  - No "Advanced settings" text remains in README.md, `docs/` or `custom_components/`.
- The scope is not widened: there is no production delta.
- `git merge-tree --write-tree origin/main 65653bdab71506ce6363cb37d63bb7013f428e9a` (origin/main `7aa72eeb80`) rc=0 (`ev/merge_tree.txt`).
- CI: `merge_train.py classify 65653bdab71506ce6363cb37d63bb7013f428e9a --pr 4324` prints `GREEN 65653bdab71506ce6363cb37d63bb7013f428e9a pending: none red: none`, rc=0 (`ev/classify.txt`). The cloud CI ref `ciproxy/4324-65653bda` RESULT.md reads `VERDICT: PASS`, `MODE: SCOPED -- 28 script(s) run, 14 scoped out`, with structure, policy_lint, brief_lint and closure-no-copies at rc=0.
- At the head, `PYTHONPATH=tests/hastub`:
  - `tests/config_flow_steps.py`: `ALL 996 checks PASSED`
  - `tests/assistant.py`: `ALL 164 assistant checks PASSED`
  - `tests/doc_claims.py`: `ALL 474 checks PASSED`
- `vacuous_probe.py` output: on the body as written, `ev/vacuous_probe.txt`; on the body with the colon read as a space, `ev/vacuous_probe_normalised.txt`.
- `VERSION`, the manifest and `RELEASE_NOTES.md`: the delta adds no change to them beyond main's.
- Comms: `seat_comms.sh` init, heartbeat and checkpoint ran; no orchestrator command arrived.
