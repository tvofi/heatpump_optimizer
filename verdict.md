Design review: approve f6fbfb2dc3f399242ff517fe81d99c9c1153ed30

Reviewer: design-review seat, round 2 (revise cycle 2). Delta only: `git diff 181848fa5b f6fbfb2d` against the five points of bade540aa9. Anchors re-read at origin/main 19a1d2835f and at PR #3872's head 71e3f1eb58.

## The five points

1. Resolved. The note now extends #3872's `duty_ledger.observe` (`3872:duty_ledger.py:41`) and `step_verdict` (`:89`) and moves no row logic. It states the full verdict order with `device-fault` first. It adds the `fault_hold` reason. It puts the stage tracking wherever the gate chain sits at the base: `3872:coordinator.py:7593-7597`, which I checked shows the `fault_hold.gate(frost_hold.gate(...))` chain, or `supply_hold.write_gated`. It names after-edges on FAULT-HOLD, COOLING-AUTORETURN and BOOST-DURATION and ends with a revalidation section. The `device-fault` precedence over `incomplete` has its own test.
2. Resolved. `restored_row` drops a row whose `start` path is in the store's `bounded` list (`main:store.py:875`, `:895`, checked) or is not on a step boundary. `load_record` keeps the store it opens (`main:arbiter_record.py:176`). The test now runs through `persist_record` -> `load_record`, and the null is a past row that is restored.
3. Resolved. The `minor_version` mutant is withdrawn. The step is pinned at the hook by finite_boundary's Arm 5, and the stub is left as it is.
4. Resolved. `no-rise` now needs a tank reading at both ends. A None at either end keeps today's mode-based `delivered`. Tests cover None at the open and None at the close, with a null of each.
5. Resolved. `docs/configuration.md:1013-1027`, `README.md:557` and `docs/architecture.md:279` are in the files list, pinned by `tests/entities.py:653` and `:1289` (both checked), plus `tests/doc_claims.py` where it pins the paragraph.

## Notes

- The roster edges, size L and files list are being added by the orchestrator, as the coordinator's message to this seat says. The note's list matches the files I named.
- One anchor is off: `3872:pump_arbiter.py:1890` is the return that also tests `_fault_stands`. Item r4 carries the placement, so this needs no change. Carry: dismissed: the anchor is carried by item r4 and revalidated at the fixer's base (item v1)
