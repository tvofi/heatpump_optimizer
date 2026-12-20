Fix review: merge 190a1ceef3fe0e54b1191ae9544778646c7b76d1

bus-nonce: b0a50d40e812b4ad55a1d0669cd339b1

## Evidence

- Round: first (no reviewed head before this one). The head I measured is 190a1ceef3fe0e54b1191ae9544778646c7b76d1. It matches the PR's live head (REST `pulls/4715` `.head.sha`) and the body's `## Head`. Merge base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34. `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the role copy is current.
- CI: `merge_train.py classify 190a1ce... --pr 4715` printed `GREEN 190a1ceef3fe0e54b1191ae9544778646c7b76d1 pending: none red: none` (ev/classify.txt). The packet digest's `tests / nightly-status` failure lies outside the set classify grades; it is neither owed nor a block.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 with no conflict (ev/merge-tree.txt).
- Step 1, mutation proof, re-run by me with `PYTHONPATH=tests/hastub`:
  - `mutant_run.py --probe ... scenario_offer.py:763 LINE_REVERT --cmd 'python3 tests/features_surface.py'`: `PROOF ... killed by tests/features_surface.py ... green on the head and on an inert edit` (ev/mut-scen763.txt).
  - `circulation.py:64 LINE_REVERT --cmd 'python3 tests/features_actuation.py'`: `PROOF ... killed` (ev/mut-circ64.txt).
  - All of the diff's mutants in `circulation.py` and `off_restore.py` under `tests/features_actuation.py` (ev/mutants-diff.txt): one survivor, `SURVIVED custom_components/heatpump_optimizer/circulation.py:80 LINE_REVERT` on the `_pump_restored` docstring. That mutant is equivalent, as the body says. The `unread_value` and `_reading` CONST_SWAPs are killed.
- Steps 4 and 5: `git diff --stat <base>...HEAD -- VERSION manifest.json RELEASE_NOTES.md tests/golden/` prints nothing, so both claim files and the version stamps are untouched (ev/untouched.txt). `env_drift.py --claims-only <base>`: `claims hygiene: ... ok` (ev/claims.txt). `tests/structure.py`: `STRUCTURE RATCHET PASSED` (ev/structure.txt). CI's `arch-score` is green; I quote it and did not re-run it.
- Step 6, other configurations. The restore's population is circulation's two pumps (SPACE, DHW), which both register through one `_register`/restorer factory, and other off_restore consumers (`unread_value` defaults to None, so the `_restore_key` value chain is unchanged for them). The 9-row prior-state × writes × legacy matrix covers SPACE. DHW shares the factory, and the body dispositions it.
- Step 16, actuator refusal. The diff widens `async_arm`'s refusal from off writes to every write. I drove the new rearm entry state with a probe I built myself, not the finder's: the pump entity changes from switch.a (captured baseline 0.0) to switch.b, and a restore to switch.a raises (ev/rearm-probe.txt; script at ev/rearm_probe.py). The ON write to switch.b is refused while switch.a's restore fails (`calls: [('turn_off','switch.a')]`). On the next cycle switch.a answers, the rearm lands, and the ON is sent (`[('turn_off','switch.a'), ('turn_on','switch.b')]`), re-armed on switch.b with its own reading. The refusal ends by itself on a valid configuration with no person involved. The busy refusal ends when the restore in flight ends.
- Step 8: I re-derived the body's 9-row count from `_cw_prior_rows` (2 priors × 4 write sequences + 1 legacy). Its 14-description count is strings.json plus 6 translations × {config, options}. The `tests/features.py` line count and the mutation-ledger figures rest on CI's green `tests / fast` and `tests / mutation` at this head; I did not re-take them.
- Step 11: the reds on earlier heads (`tests / fast (3.14, 1/4)`, `tests / mutation`, `tests / mutation-autofix`, `gate` at 3d9c90060b) are each answered under the body's `## Red checks`. The fast red names its cheaper detector (`features_freeze.tree_refusals`) and process state (b).
- Step 10: the body's Forward-carry is `none`. Its two Friction items are dismissed with reasons, and the packet's carry_audit reports `2 routed, 0 unrouted`.

## Findings

none
