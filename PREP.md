# PREP: R13-TEXT-DOCS, second half by id (D5-s2-65 to D7-s3-71)

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, and the branches in flight as they stood at 01:07Z on 2 January.

## How to build from this

1. `apply_edits.py TREE --check` lists which of the false sentences still stand in TREE; `apply_edits.py TREE [part of a file name]` writes the true ones. It reads `edits_*.py` beside it. Each edit is (finding, file, false words, true words, note). It matches the words whatever the line breaks are, so moved lines and new wrapping do no harm.
2. MISSING means another group has changed the sentence. Read what stands there now. Write a new edit only if it is still false.
3. `text-docs-2.patch` holds the files no branch in flight touches (SECURITY.md, RELEASE_NOTES.md, docs/img/model/hydronic-single-buffer.svg). It can go in whenever the group opens.
4. Everything else waits for the groups named under "What waits for which group". ADR-R13-018: text follows behaviour, and this group is last.
5. After the edits: `python3 tests/doc_claims.py`, `python3 tests/entities.py`, the landing-page test, and the scoped gate.

6. Not done here: no test of the repository has been run with the edits in place. They were matched by words against main and 31 heads, nothing more. Run step 5 before the handoff, and read each changed paragraph once as a whole.

## Traps

- `docs/index.html` quotes README.md and DISCLAIMER.md word for word, and a test refuses a quotation the source no longer makes. Change both in one commit: the edits for `index.html` and for its source carry the same new words.
- The table and the footnotes in `docs/setup.md` between the two `supported-installs` comments are generated: `python3 tools/audit/enumerate.py d12-installs --markdown`. Change the generator, never the table.
- A count written in digits in the reader documents is read by `tests/doc_claims.py`; a count in words is not. Do not turn one into the other to get past it.
- RELEASE_NOTES.md: only released sections are corrected. The heading of the unreleased section belongs to the stamp.
- R13-BLUEPRINTS adds "(a tariff alone reports only in the months it bills)" five lines below the headroom paragraph of `docs/automations.md`; with the edit here it is said twice, so drop the bracket.
- `docs/img/card/*.png` and `chart-*.svg` are taken again by three card groups. Take them once more only after the last of them.

## What waits for which group

| file | groups with a branch that changes it |
|---|---|
| README.md | beta channel, help page, notices, settings table, seam-feeds, honest saving, seam-entities, message path, hold ledger, day record, blueprints, calendar-and-small, assistant removal |
| docs/configuration.md | the same, and comfort money, repairs, hot-water step, learn evidence, seam-readings, COP learner, seam-pins, owner setup tests, emitter known, seam-lifecycle, solve record |
| docs/how-it-works.md | nearly the same, and write door, learner laws, honest saving |
| docs/architecture.md | n-zone publish, help page, solve inputs, seam-readings, write door, settings table, seam-feeds, COP learner, message path, emitter known, seam-lifecycle, hold ledger, day record, calendar-and-small, number door, assistant removal |
| docs/dashboard-card.md | n-zone publish, card helpers, card drawings, help page, solve inputs, card house, settings table, honest saving, seam-entities, assistant removal |
| docs/setup.md, docs/index.html | help page, settings table, assistant removal |
| docs/heat-curve.md | seam-entities |
| docs/automations.md, blueprints/ | blueprints, message path (writes notifications.yaml anew) |
| docs/img/model/make_model_figures.py, dhw-demand-windows.svg | hot-water step |
| SECURITY.md, RELEASE_NOTES.md, docs/img/model/hydronic-single-buffer.svg, docs/img/readme/make_readme_figures.py, docs/img/card/make_card_figures.mjs | none |

Left out here because a branch in flight already changes it (confirm at its merge): README set-up diagram and "menu of 31 pages" (assistant removal, help page, settings table); README notices "The pump return and the floor loop return are the same sensor" and "The floor return sensor reads far warmer than any floor loop" (both notices are retired by message path and notices: delete the two bullets); configuration "Four of the pages save nothing" (help page); card page "More advice, once turned on" (seam-entities); architecture diagram (calendar-and-small), "open_meteo.py owns the network client" (seam-feeds), "One options page template" (settings table); every text of `notifications.yaml` under D6-s2-05 (message path); the manual-plan example of `docs/automations.md` (blueprints now compares created_at and expires_at).

## Written as edits

See SENTENCES.md for the old and the new words side by side, by finding.

INFLIGHT.md: of the 108 edits only two are already changed by a branch in flight, both by the help page (README "three read-only pages", configuration "Four of the pages save nothing"). All others stand word for word at 31 heads.

## Left as text, not as edits

docs/architecture.md (D6-s8-02): COP state, a COP sensor's own reading is taken before measured heat is asked. The switch row omits HybridSourceSwitch and HybridManualSwitch: add both after R13-HYBRID-SOURCE, and let the row check of `tests/entities.py` build a house with two heat sources. The block of the module map the set-point hotfix changed is to be read again.
D7-s3-71: one sentence that the module map's line is the contract, and a paragraph is for a module that owns a shared rule. Last of all, when the set of modules stands.
docs/setup.md: the quoted note under line 13 says all pictures are generated renders; only 01 and 03 have a generator (`render_first_screen.mjs`). Generated table (`tools/audit/enumerate.py`, then write it again): heat-curve correction needs an indoor sensor; frequency control also needs the pump's power meter; measured room temperature and the heat-loss learner take an indoor sensor or a room list; room lift not with two zones; footnote [1] is measured on 22 chosen installs, not on all 1280.
docs/dashboard-card.md: in the pill table move the **Planning...** row above **Comfort**, **Boost** and **Fallback**: the card decides in that order.
D6-s2-02 is in the patch: `hydronic-single-buffer.svg` had an empty style block and drew black (58.1 % black, 0.6 % with the block of `hydronic-two-tank.svg`). Trap: the card-house and card-drawings groups draw the schematics again; if they also write this file, keep theirs and run the test below.
D6-s2-09 and D6-s2-10: the words are edits in the three generators; each needs its picture drawn again in the same commit (`how-it-works*`, `dhw-demand-windows.svg` after R13-HOT-WATER-STEP, `chart-anatomy.svg`). `make_card_figures.mjs:396` "so it widens with" lead time: the band follows the error on record for that lead time; reword and draw `chart-dashed-lines.svg` again.
D5-s2-65: the comment at `make_card_figures.mjs:6-9` says docs/ is inert and the generator needs no closure entry. tests/closures.json names it in: tests/class_ratchet.py. True: "Lives beside its output. tests/closures.json names it, so a change here selects that script."
D6-s2-03: set-up pictures 02, 04, 06, 07, 08, `options-hot-water-by-day.png` and the four README pictures show Tibber as the only price source. Take again last, and give each a row in the picture manifest.
D6-s2-07: `notify_wood_cheaper_window.yaml`: each qualifying replan sends one, compared only with the plan just before, and a window that was gone for a while and is back is sent again. Say so in its three texts, after R13-BLUEPRINTS.

## Failing tests the tree can answer

- D6-s2-02: `svg_classes.py TREE`: each `setup-*` class a tracked drawing uses has a rule in its own style block. Fails on main (only the single-buffer drawing), passes with the patch. Put it as a check in `tests/entities.py`.
- D6-s2-07, D5-s2-66: the labels the card page prints in bold (**Undo my changes**, **More advice**, **Back to automatic**) and "Press Enter to add or edit a slot" must each be in the card's source. Fails on main for the first two and the last.
- D6-s6-01: `tests/doc_claims.py` rows that read `BIAS_TRIP_DAYS` (5) and `SLAB_INTERCEPT_PRIOR_SD_KW` (0.1) and look for the number in the sentence. Fails on main: neither number is there.
- D6-s9-02: the same for the 4 degree limit of `curve_learning.py:43-44` in docs/heat-curve.md.
- D6-s8-02: the set of modules that load without Home Assistant, derived from the imports, against the sentence at lines 395-398. Fails on main for `setpoint_check`.
- All other sentences: `apply_edits.py TREE --check` must read "would apply 0" at the head of the pull request. It is the finder's word for word test, turned round.

## Carries

Closed at main already: the pump duty verdict *unknown* (now *unmeasured*), D6-s1-89 (30 degree ceiling, lines 879-884), README "every 5 minutes", forecast rows in configuration.md (lines 2232-2235 now give 1.1 to 1.8 kB a plan and 8 to 13 MB). D6-s1-85 is in `edits_1_readme.py`.
Not read yet: "Two zone sentences", D6-s7-25, D6-s1-91, D6-s1-87, D6-s1-96, D5-s1-* of round 12, act-wrong-first facts 1, 2, 4, 6, 7, 8, and issue #4379 (sentences over 40 words).
