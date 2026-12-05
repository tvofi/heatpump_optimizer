Fix review: blocked 18a499c9f19caf153b93fa46edb117a6551571b6 class-open: axis d12 unenumerated (e.g. wood removed after months were booked with it: a priced month still subtracts firewood with no saving_wood_cost, and an unpriced month withholds its saving with no label)

bus-nonce: 96967c371d2d871dd6fbf5ff3c343e07

Round 2 (scope: delta over the reviewed head 7c412fc19c87). Head measured: 18a499c9f19caf153b93fa46edb117a6551571b6, which is the PR's live head (`ev/HEAD.txt`). `review_carry.py 7c412fc19c87 18a499c9f19c` printed `FRESH-REVIEW`. The PR's own delta is c5652137bb, 214fcee22c, f0279f4666, 2b35061372 and 8ecf274f43, plus main merges.

## Block

- **D12 row missing: wood configured, then removed, with months already booked (custom_components/heatpump_optimizer/ledger.py `MonthlyLedger._fuel_columns`, reached through `coordinator.py` `savings_months(..., wood_configured=wood_furnace_on(config))`).** This round makes every surface read the month row's own `saving_wood_cost` (the receipt event, the card's receipt, the table badge and the page notes). That resolves round 1's block for houses that keep wood configured. But the row writes the label only `if wood_configured`, and `wood_configured` is the config in force now, not the month's. The fuel line and the `_unpriced_hours` meta stay in the stored month. The reviewer's probe `ev/probe_wood_removed.py` (output in `ev/probe_wood_removed.out`, run with `PYTHONPATH=tests/hastub:custom_components:tests` at the head) shows two cases:
  - A priced wood month read after wood is removed: `{'savings_sek': -78.42, 'fuel_sek': {'wood': 118.42}, 'saving_wood_cost': 'ABSENT'}`. The saving still subtracts 118.42 SEK of estimated firewood, but no label says so. The receipt event omits the key, and the card shows no note and no badge.
  - An unpriced wood month read after wood is removed: `{'savings_sek': None, 'fuel_sek': 'ABSENT', 'saving_wood_cost': 'ABSENT'}`. The saving is withheld, because `_unpriced_hours` meta still makes `unpriced` true, but there is no badge and no note to say why. This is round 1's "withheld wood months go unexplained" on the absent end of the secondary-heat axis.
  - Null control: the same two ledgers read with wood configured give `estimated` and `not_counted` with the same figures.

  The body's D12 matrix has row 8 for wood configured mid-month, but no row for wood removed after booking. Before this PR, no month subtracted fuel, so the removal case had nothing to label. This PR introduces it. A likely repair: the row's label is decided by the month's own record (`FUEL_BASIS_META`, a `savings_fuel_*` line or an `_unpriced_hours` meta present), not by `wood_configured`, and the matrix row has its check on both the ledger and the card.
- **Rule C of the round's vacuous probe** (`ev/vacuous_probe.txt`: `VACUOUS-PROBE: FAIL -- 7 changed production file(s); rule A 0, B 0, C 11`). The body records no result for 11 line reverts against the merge base 004f30d3f57a. The reviewer ran all 11 with `mutant_run.py --spec ev/vacuous_probe_spec.json` and the cmd `features_surface.py && features_plan.py`, NULL first (`ev/vacuous_probe_mutant_run.txt`):
  - KILLED: coordinator.py:9886, ledger.py:221, 386, 387, 590, 596 and 597.
  - SURVIVED: ledger.py:368 (`pending: Mapping[str, Any],` restored to `dict[str, float | None]`), ledger.py:410 (`-> bool:` restored to `-> None:`) and ledger.py:425 (`return False` restored to `return`). The reviewer reads all three as equivalent: two are annotations, and the one caller (`observe_spot_and_settle_savings`) reads the result only by truth. As equivalent survivors under `custom_components/`, they still owe a `survivor_triage` record and an answer in the body.
  - SURVIVED under this driver: notifier.py:324 (`_event_data(...)` restored to the `EVENT_DATA` comprehension). This one is not equivalent: a house without wood would fire `saving_wood_cost: null`. `tests/features.py:75974` asserts that fired keys exclude `OPTIONAL_EVENT_DATA`, so it likely kills the mutant. The reviewer did not run it, because the body measures that script at 1033 s. The body owes the kill record.

## Findings

- Instrument friction: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify 18a499c9f19c --pr 4067` read the head and printed `APPROVAL-OWED` with rc 4 (`ev/classify.txt`). So the packet's `head-ready` and `required-red` refusals on this seat measure the packet's own read path, not the head. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head

## Evidence

- RESULT delta mutants (reviewer's `ev/mutants_delta.py`; each is one textual edit in a worktree at the head, then restored):
  - Python, cmd `features_surface.py`: SURVIVED NULL_py; KILLED r1_receipt_label_from_payload, r2_receipt_label_dropped, m2_fuel_unscaled, m4_basis_every_booking and m11_no_tank_top (`ev/mutants_delta_py.txt`).
  - Card, cmd `card.mjs`: SURVIVED NULL_js; KILLED c1_receipt_from_sensor, c2_no_badge, c3_page_note_estimated_only, c4_notcounted_key_empty, c5_receipt_withheld_no_note and c6_receipt_saved_no_note (`ev/mutants_delta_js.txt`).
  - Round 1's three survivors (m2, m4, m11) are killed at this head, and each failing check names its case.
  - c5 and c6 were re-run on a clean card, after a timed-out c4 run had left its edit in place. Their re-run lines are the ones recorded.
- RESULT seam scripts at head: `ALL 523 FEATURE CHECKS (surface) PASSED`; `ALL CARD CHECKS PASSED` (after `tests/plan_view.py`).
- RESULT kernels: `cloud-setup.sh --kernels` running `features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_surface.txt`).
- RESULT drift: `GOLDEN_MODE=drift env_drift.py --all 004f30d3f57a` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (`ev/env_drift_tail.txt`). The only claim is `coord_all_features`, under `claims-for: 10.2.1`, which equals `VERSION` 10.2.1. `card_claimed_drift.txt` is unchanged against the merge base.
- `VERSION`, the manifest and `RELEASE_NOTES.md`: the three-dot diff against the merge base is empty.
- `git merge-tree --write-tree origin/main <head>`: rc 0, no conflict (`ev/merge_tree.txt`).
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- CI: `merge_train.py classify 18a499c9f19c --pr 4067` printed `APPROVAL-OWED ... class_excess_loc: 16995 -> 17040 (a cap went up) ...` with rc 4, so this review judges the head as GREEN. The live digest shows `gate` and `budget-raise-gate` red only on that approval. No other required check is red, so no `## Red checks` answer is owed.
- Round 1's other findings: the receipt, card and `docs/automations.md` null reasons are resolved, as checked by the mutants above and by reading the docs diff. The budget raises are unchanged at +45, +1 and +38 under mandate 6893738184. The reviewer did not re-derive them, and CI's `arch-score` reads success.
