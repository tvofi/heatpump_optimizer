Fix review: blocked b9de86c4b7adcbace3794efeb82d11026fced1a9 class-open: axis d12 unenumerated (e.g. comfort or boost with no plan on an install without a supply switch, where the new pill says "running without a plan" and the integration writes nothing)

R12-SEAM-card-visual-F, first review. Head measured: b9de86c4b7adcbace3794efeb82d11026fced1a9, the body's head. Base for the figures: batch B, 4623d0edbece451292d3d31bd79af3880a78a15b. One defect blocks; it is one condition in one function. Everything else I ran holds.

## Blocking

**B1. The new pill replaces a true line with a wrong one where no supply switch is configured.**
`statusPill` picks "Comfort/Boost: running without a plan" from the mode and the boost switches alone. The body's reason is that the pump's switch is written, and `docs/dashboard-card.md` line 73 says the mode "still switches the pump on". Without `heat_pump_switch_entity` nothing is written, so the pump is on its own curve, which is what the base said.

Writes with both plans empty, counted with the finder's own helpers (`findings.py`, sha1 cf66a3a07f3a) in `ev/pill_writes.py` and `ev/setpoint_control.py`; pill read from Chromium in `ev/pill-render.txt`:

| control configured | mode | writes at head | pill at base | pill at head |
|---|---|---|---|---|
| supply switch | auto (null) | 0 | Fallback | Fallback |
| supply switch | comfort, boost | 1, 1 | Fallback (wrong) | running without a plan (right) |
| nothing | auto (null) | 0 | Fallback | Fallback |
| nothing | comfort, boost | 0, 0 | Fallback (right) | running without a plan (**wrong**) |
| space set-point only | comfort, boost | 0, 0 | not rendered apart | not rendered apart |

The set-point row has a writable 10 to 30 °C entity. With switch and set-point both configured the only write is the switch, so the switch alone decides. I did not see a set-point write in any cell, so for that row the zero rests on this stub.
The body's D12 row lists the control kinds for the Health tick; no row crosses them with the pill, and every pill figure in it has a switch configured.
To close: ask whether the supply switch is assigned (`inputAssigned(plan, "heat_pump_switch_entity")` already does in this file; `control_connected` is too wide, it is true for a set-point), keep Fallback otherwise, for the running-boost arm too. Add the check for comfort, boost and a running boost with and without the switch, and the condition to line 73 of the document.
Carry: R12-SEAM-card-visual-F

## Notes, none blocking

- Note: landing-order: this head stands on `handoff/r12-fix-modes-f` 5f4e25bbdb, which its own review blocked (an away setback wrote 19.0 instead of 16.0 °C). `_power_to_setpoints` and `_idle_action` here still have that form. It must land only after the approved round 3, f446439774. In a trial merge with batch C 7ead43eb41, which has it, this group's production change is five files (`accuracy.py`, `coordinator.py`, `sensor.py`, `store.py`, the card) and none of the blocked code returns. Merge batch C into the next head.
Carry: R12-SEAM-card-visual-F
- Note: conflict: that trial merge conflicts in `tests/features_actuation.py` and `tests/features_surface.py`, no production file.
Carry: R12-SEAM-card-visual-F
- Note: replay-lone-interval: a measured interval with a gap on both sides is a move with no line, so nothing is drawn for it. The sentence still counts its hours. Read in `replayPanel`, not measured.
Carry: dismissed: follows the approved design's new path per gap, and the sentence states the hours

## Verified

- **Finder's harnesses, base then head** (`ev/harness-base.txt`, `ev/harness-head.txt`): `escape_closes_view` 3, 0; its null 1, 1; `legend_rows_375px` 6, 1; `legend_rows_1100px` 2, 2; `nonadmin_assign_hint` 1, 0; `dhw_setpoint_covers` 9, 9, flat by design, with the row text changed. `whatif_sign.mjs`: -18 and +3 read "3–18 less" or "3–18 more", then "between 18 less and 3 more" in both orders; same-sign rows unchanged.
- `supply_on_without_plan` 2, 0. It reads 0 only because the sentence left the document. With the base document put back it is 2 at the head, as the body says.
- `h_card.mjs`, `h_card2.mjs`: the null tank minimum, the empty rate-limited answer, the fold toggle and the refused history request move as the body states. Several of their rows error on stubs at the head, as the body says.
- **Lead 13, the departure from the design**: the browser suite's label contrast check passes at the head. I did not re-measure the 1.31:1 of the design's variant.
- **Suites at the head**: `tests/card.mjs`, `tests/card_browser.mjs` (all pass), `tests/features_model.py` 528, `tests/features_surface.py` 964, `tests/structure.py`.
- **Drift**: `card_drift.mjs` against batch B: 49 states moved and claimed, 1 identical. `env_drift.py --all`: rc 0, no stale fixture.
- **My own mutants** (`ev/mutants.txt`), each red on a named check: money sorted without its sign; the retry wait removed (the check goes red, then the script loops to my time limit); the covering flag; the economy arm of the pill; the promise's start term; an unpriced sample summed as 0; a priced sample without a length. Null: an inert edit stays green.
- **Strings**: 17 keys added or changed against batch B, two of them from modes-F, each in six languages with the same placeholders.
- **Visual check** (`ev/sheet-*.png`, mine, at the head): phone and desktop, light and dark, tile, plan, tooltip at two positions, Setup, Savings, Advisor, Health. Button row, one-row legend, wrapped tooltip and pill match the design's previews. Learned Health rows and Setup values I read from the committed `docs/img/card/health-dark.png` and `setup-light.png`.

## Not run by me

- `tests/entities.py` was still running when I published: no failure of the tree in its first part, but no total, so I claim none. The body reports 2 red there, both from the merged stack.
- Mutants of mine that had not run: the two Health flags read by the card, the lower floor's scale, the duty words, the band, the drawn gap, the kept editor draft, the savings line. The body reports the duty words, the band and the kept draft killed; it does not name the lower floor's scale or the drawn gap.
- The write count under a running boost in auto or economy, the 20-pan and every-width button sweeps, the finder's text figures for D4-s1-04, D4-s2-07 and D4-s3-04 outside the suites named above, the closures, the architecture score and the gate.
