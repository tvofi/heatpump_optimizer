Design review: approve 5662ca188ba1709378f79af44dfa6f65ecd471a1
# R13-FIRST-HOUR: may be built, with the notes below; notes 1 to 3 change what a home is told and are not optional
Read: note, prototype, lab output; main 307d9a2dff; ranking fe6012864d, help page afef334cc5, house card 8ea3c509b6, settings table 94c26a12f. Run by me on the ranking and help-page branches; the prototype itself and its pages in Home Assistant were not rerun (the designer's figures are taken as given).
**Homes of today.** No page, no steps, no new key until an administrator ticks the box (read). Three things do change, all named in the note: Health loses its checklist, a one-floor home gains the floor-return row, the card's files load earlier. **Page and ticked box:** sound; no dashboard is touched, and a factory reset keeps the choice (read).
**One ranking.** Yes: the steps are the first three of `input_rank`, no second list. **No administrator:** sees the page with the card, not the steps; Assign is refused to them in the picker too (read).
**Houses.** 15 kinds, every subset of ranked sensors: by the note's rule one list each (run). One more kind breaks the rule, note 1. Sensors now come in another order than in the note's table: the power meter is third in the plainest house, the floor return is in no list of three.
## Notes for the builder
1. Switch plus set-point, pump type not declared: the three are indoor, power meter, compressor frequency, though either of the last two is enough. They push hot water out, Setup draws the frequency row only once it is assigned, so Assign finds no row to open, and with only the frequency sensor added the meter stays open (run). Cure: one step per need: skip the frequency row where the meter's row names it, tick when either is there; draw the frequency row where the ranking names it; add this house to test 3.
   Carry: R13-FIRST-HOUR (item 1)
2. `help_page.paths` also returns ways that are only watched: a compressor-speed entity in its default mode, pump control on observe, a valve that is read (run). The sentence would say the pump is steered. Cure: count only `commanded`, beside the note's list of ways; one test for each.
   Carry: R13-FIRST-HOUR (item 2)
3. The ranking ships `missing(all_absent=True)` in place of `without`. It leaves the room sensors in, so in all 15 kinds the list moves when rooms are listed (run). Cure: clear that key there too and use this one way; no `without`.
   Carry: R13-FIRST-HOUR (item 3)
4. Three zone groups with radiators only are still told of a floor return (run). `floor_heated` must ask the groups, as the note says; its home is now `_floor_return_helps`.
   Carry: R13-FIRST-HOUR (item 4)
5. `best_first` already stands on both pages, with its own headings, "Needed" among them, and needs `params`. Drop the note's heading "Optional: ..." above it, and do not print it twice.
   Carry: R13-FIRST-HOUR (item 5)
6. An older home that ticks the box gets the three steps too, and keeps them when it unticks (read). Say so in the box's help text in the settings. Both help texts also say that everyone who signs in sees the page; the line for a home that has not started sends people to settings only an administrator can open: "ask an administrator" for the others.
   Carry: R13-FIRST-HOUR (item 6)
7. With three ticks and nothing steering, the box stays for good in a home that wants advice only, in each browser until hidden. End it with the third tick; Health keeps the sentence.
   Carry: R13-FIRST-HOUR (item 7)
8. Pictures of the last page, page and steps (light, dark, phone, desktop) are owed by the contract and wait for the new front: due with commits 2 and 3, before the code review.
   Carry: R13-FIRST-HOUR (item 8)
9. decision: orchestrator, before dispatch. The roster still lacks the edge after R13-HELP-PAGE and the extra files, and lists `setup_page.py`. Add R13-ALL-WELL as well: the checklist's price and weather rows go because its line tells them. Serial after R13-PRICE-SOURCES, R13-PAUSE and R13-LOOK-BACK, as the note asks.
   Carry: R13-FIRST-HOUR (item 9)
