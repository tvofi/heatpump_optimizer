Question: R11-OUTSIDE-HYBRID-SOURCE-P4 needs the hybrid mode from part 3, and part 3 is not on main. Should this group wait for part 3 (add its group to `after:` and re-dispatch when it merges), or should the plan authorise splitting part 4 now?

Base: origin/main 9fcab2c0e8157314b64b189c7b084859d300a86b (#4202 merged). No code was written. This seat is fixer-r11-outside-hybrid-source-p4-r2; it re-fires the seat that stopped at a3e6e403.

The brief says parts 2 and 3 merged with #4202. Only parts 2 and E merged:
- design/r11-outside-hybrid-source-p2 558aa60aa6, section 6: "Parts 2 and E in parallel (`optimizer.py`; `external_heat.py` plus one `coordinator.py` line), then part 3 (`coordinator.py`, `config_flow.py`, `switch.py`, `store.py`, `learning_freeze.py`, `tests/seam_map.json`)".
- `git diff --stat 9fcab2c0e8^1 9fcab2c0e8` lists const.py, coordinator.py (1 line), external_heat.py, inputs.py, optimizer.py, thermal_model.py and valve_store.py. It does not list config_flow.py, switch.py, store.py, learning_freeze.py or hybrid_source.py.
- `git grep -l -e second_source -e source_cost -e SecondSource origin/main -- custom_components/heatpump_optimizer`, less optimizer.py, valve_store.py and thermal_model.py, prints nothing. No coordinator, options or entity read builds the source for a solve. Control: the same grep without the filter prints optimizer.py and thermal_model.py, so the pattern does find the term where it is present.
- `git grep -c -i hybrid origin/main -- config_flow.py coordinator.py strings.json learning_freeze.py` (under custom_components/heatpump_optimizer) prints nothing. `hybrid_source.py` does not exist.
- The roster at handoff/audit-r11-roster still has R11-OUTSIDE-HYBRID-SOURCE-P2 at `stage: in-progress`. Searching PRs for "hybrid source" finds only #4106 and #4202, both closed. No PR builds part 3.

What part 4 needs from part 3:
- The ledger's realised fuel (design section 4) is "the modelled source heat of each executed interval (the interval replay, `_replay_step`, with that interval's availability) times the cost in force". Part 3 owns `_replay_step`'s source and the cost and availability reads. Without them the coordinator has no hybrid entry to put in the snapshot's `fuel`, and no `<source>_unpriced_hours` or fuel basis for a hybrid month to stamp.
- The D7 refusal with the wood group moved to part 3 (design p2 carry p2-w6a: "P4 cites part 3's test"). It has no test to cite yet.
- The card's fuel display needs part 3's payload block (design p2 section 4, surface-card row).

What part 4 could build alone (optimizer.py only, inert until part 3 builds the source; SolveInputs already carries `second_source` and `source_cost`):
- Register the priced source in `_planned_fuel_sek`'s `heat_kw`, so `predicted_savings` subtracts `source_fuel_cost` on both solve paths.
- Cap `_deferred_energy_cost`'s refill value at the source's last-step cost (`valve_store.end_price`), signed like `_source_capped`.
Building only this half would ship a planned saving under answer (a) while the metered saving keeps the 2026-11-04 rule once part 3 turns the mode on. The approved plan names no such split, and fixer.md allows `Carry: <own group>` only for a split the plan names. So the split is the orchestrator's decision, not this seat's.

Options:
(i) Add part 3's group (R11-OUTSIDE-HYBRID-SOURCE-P2, or the group cut for part 3) to this group's `after:`, and re-dispatch when part 3 merges. All of part 4 is then built in one PR, as design section 9 orders.
(ii) Authorise P4a now (the two optimizer.py items above, with their tests and a D12 matrix whose rows are all mode-off on main) and P4b after part 3 (ledger, snapshot `fuel`, unpriced hours, fuel basis, D7 citation, card). Record the split in the roster so both halves have a destination.

Carries still pending for this group (1199c51d, 733abed6, 2acc8dde, 6c34322b): none was acted on.

Friction: this seat's fire text pins the git identity as hpo-fixer, but the brief's standing terms say user.name tvofi. This commit uses hpo-fixer, following the fire text, and the conflict is pending owner confirmation. Carry: dismissed: identity wording is the dispatcher's template, recorded here for the relay.
No handoff/ or handoff-body/ ref was pushed: there is no code to hand off, and an empty head would open an empty pull request.
