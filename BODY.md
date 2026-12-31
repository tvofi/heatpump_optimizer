Hot water on a combi store came back lukewarm after an absence, because the reheat estimate left out the part of each charge that warms the store's heating part.

A `uniform` store gives 0.7 of a hot-water charge to its heating part (`dhw_charge_below`). The estimate turned the tap part's missing heat into power as though the whole charge landed there, so the reheat started too late. It now adds the heating part's heat with the model's own `charge_below_kw`; there is no second formula.

A started reheat also stays on until the return while the stated return is unchanged. Before, a tank that warmed faster than estimated fell back to the away minimum, stopped half way and started again.

`dhw_added_power_kw` was not called directly: it caps the heat at the outlet limit for one step, so a whole reheat passed to it reads as about an hour. With a 60 C outlet and an 8 K charging offset it gives 1.10 h where the stepped tank needs 3.65 h; this estimate gives 4.03 h. A check kills that form.

Refs #4749

## Head

ae08b9aed9934a351fa8264578bcf7c3612053a9

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/coordinator.py:6907 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
```

Mutated by hand as well, each against the new checks in `tests/features_dhw.py`, all killed: the heating part's share dropped, the exchanger dropped (`p.dhw_min_temp` for `store_temp_for_tap`), `dhw_added_power_kw` called with the whole reheat, the hold removed, the hold kept over a changed return, a hold without a started reheat, a hold without a stated return, `or` made `and`, the wrong earlier state handed in by the coordinator, the margin dropped, the 24 h limit, the floor under a pump of no power and the floor under the COP. The script is `harness/mut2.py` on the evidence ref.

## Unpinned sites

`mutation-autofix` pins the killed ones; the killing file is named.

- `custom_components/heatpump_optimizer/away.py:302 GUARD_OFF`: `tests/features.py`, a house without hot water
- `custom_components/heatpump_optimizer/away.py:307 GUARD_OFF`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:307 CMP_BOUND`: equivalent, recorded under `tests/mutation_ledger/survivor_triage/`
- `custom_components/heatpump_optimizer/away.py:310 CLAMP_DROP`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:311 CLAMP_DROP*2`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:311 RETURN_DEL`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:322 BOOLOP`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:323 CMP_BOUND`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:548 GUARD_OFF`: `tests/features_actuation.py`, which killed the same guard under its earlier wording; that pin named the old line and is deleted

## Null control

With the checks added and the repair absent, four of the new checks fail: the estimate for a `uniform` store reads 1.21 h against 3.15 h stepped, and the live signal reads on, then off. The separate tank's rows pass at both ends. In the closed loop, houses whose store gives nothing to a heating part and whose signal never dropped are unchanged from the previous commit.

## Figures

- Tank model stepped at full power, 2 kW and 200 l, share 0.7: 3.15 h at 15 C and 6.40 h at -10 C outside. The estimate was 1.21 h and 2.17 h. `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`
- Closed loop over the review's 56 houses. Tank at the return, before and after this commit: `uniform_flow` 40.5 and 55.5 C, `uniform_flow_big_pump` 47.7 and 55.9 C, `uniform_flow_out0` 40.8 and 54.2 C; each needs 51.2 C. The harness and the full table are on `probe/pre-t-fix-r13-tank-recovery-2`.
- One house of 56 stands lower than on main: `combi_real`, 54.6 against 54.7 C, 3.4 K above its need. It starts half an hour earlier and coasts.
- Signal switchings in the six houses where a fast tank dropped it: 5, 3, 7, 3, 7 and 3 before, 1 each after. `moved_later` keeps its 3, because the stated return itself moves there.
- Architecture score against the merge base: dS +0.0000. `python3 tools/audit/archscore/score.py --diff 9fdad610b6`

## Red checks

- `mutation`: predicted red until `mutation-autofix` commits the pins of the sites above. The cheaper detector exists and named them before the push: `python3 tools/pr/ci_predict.py --only mutation`, a few seconds in `prepr.sh`. The one site no check can kill is recorded as equivalent.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
