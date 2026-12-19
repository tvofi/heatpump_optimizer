STATUS: FINAL

# R12 pre-intake — D12 verifier, lens 3 of 3 (V3: reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees, `PYTHONPATH=tests/hastub`.
Input: r12pre/find/D12-k1 (1 finding), -k2 (3), -k3 (3). Every finding's harness, perturbation and
null control re-run; readings quoted verbatim in `verdicts.jsonl`. nproc 4, load1 0.36 at start
(up to ~3.5 during parallel runs); every counted number is contention-immune.

Security/privacy findings dropped: 0.

| id | verdict | seat severity | class | moves under own perturbation |
|---|---|---|---|---|
| D12-k1-1 | confirm | medium | bug | phantom_rows 10 -> 0; card_fail 9 -> 0 |
| D12-k2-1 | confirm | medium | bug | qs_clear_stale 2 -> 0 |
| D12-k2-2 | confirm | low (hygiene) | hygiene | lever_claims 3 -> 2 (one-line), solo-mapped 0 |
| D12-k2-3 | confirm | medium (sub-seat argued high) | bug | nowrite_adopted_cycles 3 -> 0; savings 33.154 -> 32.272 |
| D12-k3-1 | confirm | medium | bug | absorbed_kw 4.000 -> -0.217 |
| D12-k3-2 | confirm | medium | bug | switch_only cold/mild 2/4 -> 0/0 |
| D12-k3-3 | confirm | low (hygiene) | hygiene | fabricated_fields 6 -> 0 (gate) |

Totals: 7 confirm, 0 refute, 0 void.

## Lens-3 notes the judge should see

- **Duplicates:** D12-k2-2 and D12-k3-3 are one mechanism (displace values published without the
  `heat_curve.commanded()` gate). Both are reached in real HA every cycle, but the values sit only in
  secondary attributes and an internal payload that nothing reads, so class is hygiene. The seam that
  neither property covers is user-visible: `sensor.py` `ECL110_TOPIC_SLOTS` includes the read-only
  `CONF_ECL110_STATE_TOPIC`, while `commanded()` does not. On a plant with only a state topic, the
  ECL110 displace sensor is available and reports a command that was never sent.
- **D12-k2-1:** reached in real HA (the cleared picker posts an absent key; the handler's baseline
  refills it). Mainly an options-flow persistence defect; it counts as D12 through the wood->no-wood
  reconfiguration. The seam rule holds: quick setup is the only options step that skips `_clear_absent`.
- **D12-k2-3:** smart_write with no write entity can only be reached through the options flow:
  `_plumbing_errors` accepts it, while the initial flow never shows the mode. The published
  `plan_predicted_savings` sensor and the climate `predicted_savings` attribute carry the +0.88. The
  rule misses the non-planner seams `topology._slot_driven` and the flow validator.
- **D12-k3-1:** the finder's `house_scale_step=0` comes from a harness defect (the scale list is never
  appended). Measured directly, the house scale is perturbed on two-zone plants (fold sign reversed),
  not on one-zone plants. The duty-entity variant reproduces (4.000 / -0.217). The rule misses the
  other consumers of the unobserved fallback: `heat_energy.py` attribution (:602) and settle (:689).
  The proposed fix would also refuse spans on plants with many defrosts.
- **D12-k3-2:** the switch is held ON for the whole step (no sub-step duty cycling, so this does not
  refute). The rule is documented in docs and translations, which a fix must update. `k3_A_cells.py`
  encodes the documented rule, so it cannot detect non-monotonicity. It also misses the rule's other
  consumers: `learner_unmetered`, `draw_range.py:1276` and `coordinator.py:2506`.
- **D12-k1-1:** the committed golden `coord_minimal.json` already carries the phantom rows. The
  property covers every candidate whose subject is a plant feature, because `_ADVISOR_CANDIDATES` has
  no wood or PV candidate. A fix moves value-bearing goldens, so it goes through the claim-files process.
