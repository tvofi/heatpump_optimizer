Fix review: merge b78926586bb6afa28a597de5492095993d20be1a

pending-ci: gate

A delta from bf9422e6b2e7, which I gave merge (`probe/pre-4809-bf9422e6-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4878, #4859, #4854 and #4855.** This head holds all four (db35ec771a91, c8e0dd05b9a1, 96442c217242, b4f2483208e7), each on its own verdict.

## The delta: five merges, no other commit

Each committed tree is what git and the repository's merge drivers give, except where resolved by hand. I read every such place:

- `coordinator.py`, `_known_prices_for` (with #4854): this pull request's call to `price_model.known_prices_for` stays, and #4687's rule, read `total` and nothing else, moves into that function. Its other caller hands over rows that ingress built with `total`, so no price is lost.
- `coordinator.py`, the capacity cap (with #4859): the COP is read at the bucket's own temperature, as here, and heat becomes a draw through #4859's `power_for_heat_kw`, which bounds the draw by the COP. Both changes hold.
- `features_cycle.py`: the sections each side added are whole. `product_reads.py`: `HOLD_MODULES` holds the names of both sides.
- `structure_budgets.json`: `recorded_at`, and values lowered to what the joined tree measures.

## Checked for a clash git cannot see

- Every line this pull request and #4859 each add to the eight Python files they share is there. The same holds for #4854 and #4855 at ff96729efb8a, apart from the joined `HOLD_MODULES` line.
- No module calls the old conversion with a bare quotient: `coordinator.py` and `optimizer.py` use `power_for_heat_kw` throughout, and the guard test that patches it patches that name.
- No name either side removed is still used, and every module of the integration imports.
- It merges with main 8627b00d1ae4 and with #4843 (197f4dc99ba6) without a conflict. With #4858 (7830b821b851) it conflicts in `price_model.py`: the second of the two needs a new head.

## Measured at this head

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value, and none is above main's.
- Eight class enumerators, each at its recorded count: P1 75, P11 19, `N-silent-zero` 52, `N-solve-recompute` 29, `N-stale-step-actuation` 26, `N-staleness` 14, `N-step-grid` 1, `N-swallowed-failure` 54. At ff96729efb8a, before #4859 and #4878's last head came in, every other class matched too, except `N-finally-return` and `P2`, which ran out of time.
- `tools/audit/check_scopes.py`'s own check on dimension D5 passes: seat s2 holds 4135 units, cap 4500.

Not run at this head: `tests/structure.py`'s self-checks, `tests/entities.py`, the feature suites, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the closure derivation, the mutants and the gate. This is the first tree with all five changes together, so results at older heads do not cover it.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on bf9422e6b2e7
