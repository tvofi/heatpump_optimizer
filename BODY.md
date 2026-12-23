The solver prices `max_temperature` as firmly as the minimum, and plans a valve hold only where something can carry it out.

- **#4450**: a kelvin over `max_temperature` costs what a kelvin under the minimum costs (ten times the squared breach plus the linear price, per zone), as the setting's help text says.
- **#4586**: a valve hold is a candidate only when `mixing_valve_write_entity` is set (`ThermalParameters.valve_write_configured`, false unless configured). The mode stays `smart_write`, so the card and the setup page still offer the missing entity.
- **#4690**: `_shipped_and_received` returns both combined draws, and `_build_result` adds the hot water through the same helper.
- **#4570**: the solve certificate also covers seven hot-water days. Two hold a gap over the bar and are recorded in `_CERT_CLAIMS` with the refusal each falls under (#1293, #4713).
- **#4713**: refused as a production start and claimed, the outcome the approved design allows. The certificate now races the start at three quarters of the headroom and sees the gap on `dhw|two|winter_moderate|winter_cold`. The issue's closed-loop reading had that start earn no money its flat twin did not. A family of several levels was not measured.
- **#4590, in part**: a branched first solve keeps each finished descent by everything it reads and never repeats one. The memo replaces `_lowest_arm`'s own cache. The issue stays open: a priced switch still multiplies the solve's work.
- The hot-water solve races the reference's 0.35x start in one zone too. With the ceiling priced firmly, a one-zone away day shipped above it without.

Two approved designs were built, measured and left out. Each is carried to a design revision with its reading:

- **#4451**: a pull that is one-sided in setback steps leaves nothing asking the plan to cool. A holiday night saved at 18 C was planned at 19.5 C, against `R11-OWNER-COMFORT-HOLIDAY-BAND` (`tests/entities.py`). #4770 counts it as a member and stays open with it.
- **#4658**: the refill price's slope in the room's end temperature multiplies every store's deficit, and `tests/backtest.py` read the 750 L store earning less than the flat null on a typical winter day.

Also not built:

- **#3785** stays open: the design leaves its closing to the orchestrator.
- **D7-s2-06** waits for the N-order-coupling barrier, which is not on main (pull request 4839 is open).
- **D0-s3-02, D0-s1-02, D0-s1-03, D2-s3-06**: the round-12 register holds an id, a verdict, a severity and a class for each, and no claim, harness or reading was found on any ref. There is nothing to re-verify at main.

**Open question for the owner.** Six goldens are claimed; they move alike under OpenBLAS's Haswell, Zen and SkylakeX kernels. `capacity_tariff` and `valve_storage_small_tank` move under SkylakeX and Nehalem only, so a name claim would read stale on the others and none is made. On a runner with AVX-512 `tests/env_drift.py` therefore reports both as unclaimed. The mechanism for that is a standing `may-drift` entry, which loosens the guard; none was added.

Alternatives considered: rewriting `smart_write` to `manual` loses because it hides the missing entity; starting the unpriced descent from two points loses on the plan it ships (Figures).

Departure from the approved design: `_lowest_arm`'s `through` takes the arm alone, because the memo does what its second argument did. Two effects follow. A single arm reports its own descent's status, not the both arm's. If one descent of the both arm raises, the single arms still run.

Closes #4450
Closes #4570
Closes #4586
Closes #4690
Closes #4713
Closes #4766

#4766's class has no enumerator that moves under its own perturbation (`dev/audit/config/class_ratchet.json`, `void`), so it closes on its members #4570 and #4713.

### Setups

| setup | behaviour | cell |
|---|---|---|
| no hot water, one zone | the ceiling pays the floor's price | `tests/features_plan.py` R12 #4450, one zone |
| several zones | each zone pays the full linear price at both bounds; the quadratic is averaged | R12 #4450, two zones, each zone alone |
| separate hot-water tank | as above; descents are not repeated | R12 #4590 |
| combi tank | the memo is kept per tank flux, which the objective carries | `tests/features_plan.py` combi branch checks |
| hybrid (second source) | fuel term unchanged | `tests/golden.py` `wood_coil` |
| `smart_write`, write entity absent / present | no hold planned / as before | R12 #4586 |

## Head

1bf589b0679396a73512ec641b9d7b7303adc92c, against main at c2f41ca8ac4e, 2026-12-23T05:20:38Z.

Prepr, scoped (the code and closure steps skipped by ruling): `PRE-PR: 1bf589b0679396a73512ec641b9d7b7303adc92c 000000000000000000 rc=0 elapsed=110s`

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<file:line> LINE_REVERT' --cmd '<block>'`, the block being `tools/audit/seat/features_block.py` from `def _f21_penalties` to `# The full-price floor made the two-zone`.

- PROOF custom_components/heatpump_optimizer/optimizer.py:3911 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:3893 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit

## Null control

With main's production code under this head's tests, the grid-draw, ceiling, valve and repeated-descent checks fail. The controls pass on both: nothing is charged at the bounds, a zone's pull stays quadratic, and an unpriced switch repeats nothing. A plan that never passes the ceiling keeps its objective bit for bit.

## Figures

- #4450, #4586, #4590 and #4570 before and after: the finders' harnesses on `r12pre/find/D17-k2`, `D12-k2`, `D9-k1` and `D14-k2`, run on main and on this production code. They are not in the tree. sha1: c_ceiling_pricing.py 96946d01d3ca229f2dc266f6aee61900485d2883, m4_valve.py a5e32083fc4a967dd778bd124ebc7c0fbb811f69, h_duty_b1.py ca17f636f95806dc43d4330425d19d82937fddfd, p4_dhw_cert.py bd643d96f18c70202eb8e90d530edbf51101daea.
  - planned overshoot at a price of -5: 0.623 to 0.285 K at comfort weight 1, 0.184 to 0.044 K at 5; flat-price null 0.000 on both
  - hold steps with no write entity: 96 to 0 per cycle; with one, 96 on both
  - multi-starts of a solve with a priced switch: 6 to 5 on seven of ten days, 6 to 4 on one, 6 to 2 on one, 2 on both for the last; unpriced days unchanged
  - hot-water days over the certificate's bar, of the finder's five: 2 to 1
- the refused cheaper descent, and its `--null`: `python3 dev/audit/harnesses/duty_switch_seeded_descent.py --days 5`
- the certificate and the one-zone away day: `python3 tests/optimality.py`
- the claimed fixtures: `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`
- structure totals, all lower or level: `python3 tests/structure.py`
- Architecture score: dS +1.3570: `python3 tools/audit/archscore/score.py --diff origin/main HEAD`

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:258 BOOLOP`: the no-repeat check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:258 GUARD_OFF`: the no-repeat check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:263 GUARD_OFF`: the no-repeat check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:265 RETURN_DEL`: the no-repeat check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:365 RETURN_DEL`: the combi branch checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:397 BOOLOP`: the grid-draw check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF`: the grid-draw check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL`: the grid-draw check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3883 CLAMP_DROP*2`: the ceiling check; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5307 RETURN_DEL`: `tests/guard_pins.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5612 CLAMP_DROP`: `tests/env_drift.py`, which killed the line it replaces; pinned by `mutation-autofix`

## Red checks

- `mutation`: predicted, not observed: no commit of this branch has a check run. The diff adds the sites listed above without a pin, and `mutation-autofix` pins them on the first run. The cheaper detector exists and ran: `python3 tools/pr/ci_predict.py` lists each site before the push, in under a minute. No further one is owed.
- `tests / mutation` at 1bf589b06793: red by construction on the 11 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- #4451's pull has to deliver the setback and hold the day. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4451.json`, control and remeasure included
- #4658's refill price without the slope across stores. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4658.json`, control and remeasure included
- The auxiliary price-tile and fuse solves of #4590, and the descents' own cost. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4590.json`, control and remeasure included
- D7-s2-06 after the barrier lands, and the four findings without a write-up. Carry: dismissed: the round-12 plan already lists all five as this group's carries, and this body names them as not built
- Refusing `smart_write` without a write entity in the options flow. Carry: dismissed: the approved design routes it to the round-12 config-validation group, and the hold is no longer planned either way

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
