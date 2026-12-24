Fix review: merge ef96c477829cbb93eaccacfc363367b79ff21369

R12-SEAM-card-visual-F, second review: its own commits since b9de86c4b7adcbace3794efeb82d11026fced1a9, blocked by the first review. The head also holds the Process flow card d6aa05d9 and batch C at f1745e2e, both reviewed apart.

## The block is repaired

**B1, the pill without a supply switch.** `statusPill` now asks `inputAssigned(plan, "heat_pump_switch_entity")` before it says "running without a plan", for comfort, boost and a running boost alike. Otherwise it stays on Fallback, which is what the pump does there. The answer is there before the first plan: both plan sensors publish `setup_topology` with no plan, and `setup_slots.SLOTS` lists the switch on every plant. The row in `docs/dashboard-card.md` names the condition. New checks: comfort, boost and each running boost, with nothing assigned and with a set-point alone, read fallback; with the switch they read as before.
Run here at this head: `tests/card.mjs` up to its census of the page's controls, 1,735 checks, no failure, all 48 checks of the pill among them. I stopped it there because the machine was overloaded. Mutant: with the condition taken out, exactly the 16 new checks fail and none beside them.

## The other commits

- **ba8ca34a, batch C merged in.** In production the merge adds B1's condition and nothing else. Against batch C this group's own change is five files, as the first review read them: `accuracy.py`, `coordinator.py`, `sensor.py`, `store.py` and the card. So the modes code its first review warned of does not return. In the Python tests every top-level statement of either side is kept; the three that differ take batch C's or main's newer form of the same check (ev/test-merge.txt).
- **dc45c41b, the Process flow card merged in.** The card's own 424 changed lines are all there, line for line. Two conflicts, both joined by hand and right: the run state keeps this group's duty rule and the new card's "is the pump watched"; the editor keeps the new card's tag and this group's empty draft.
- **f5155479**, tests only: a hole in one edge of the band alone, each edge in turn, gives two regions. The first review had asked which check kills that mutant. Read, not run: it comes after the point where I stopped the script.
- **ef96c477**, one sentence in `docs/dashboard-card.md`: a mixing valve no sensor places is filled while water is taken to move through it, and is marked "(assumed)". That is what the card draws.

## The Process view against d6aa05d9

112 pairs of screenshots, tab and standalone card, light and dark, 1100 and 375 px, four plants, eight states (ev/pixels.txt): 92 are the same to the pixel. The other 20 all have a heat pump that names its duty (`heat_pump_duty_entity`). There the hot-water valve, its pipes and the pump's line follow that word, where they followed the plan and the temperatures before. It is this group's rule from its approved design, and it is right: a pump that says "dhw" was drawn as heating the house (ev/*-before.png, ev/*-now.png). Not compared: other languages, cooling, the editor.

## Findings and the body

- D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-93, D6-s1-94, D6-s1-95, D6-s4-81, the behaviour part of D6-s1-96 and ten behaviours of D6-s4-01: measured by the first review, and untouched since.
- D4-s1-01, D4-s1-02 and D4-s3-03 were cured on main by e03490e3c4 (#4828); I measured that at main and at d6aa05d9. Nothing is built for them here.
- Note: the body on origin is of 13:38Z, for b9de86c4. It has to be renewed for this head, with those three ids and their commit, and the corrected valve sentence.
  Carry: R12-SEAM-card-visual-F (item body-renewal)
- Note: a trial merge with batch C's present head 18316ac1 conflicts in `tests/features_surface.py` alone, two appended sections.
  Carry: R12-SEAM-card-visual-F (item batch-c-join)

## Not run

The rest of `tests/card.mjs`, `tests/card_browser.mjs`, `tests/entities.py`, `features_surface.py`, `features_model.py`, structure, drift, the closures and the ledger at this head; the first review ran the card's browser suite at b9de86c4. `pending-ci: gate`.
