# Judge, round 12: the D6.M2 catch-up findings

33 findings: 8 verified, 6 weakened, 19 duplicates, 0 refuted, 0 unreproduced. None is void as a whole; one arm of D6-s5-82 is. Every claimed number reproduced and every harness moved under its own perturbation.

Baseline `d8af6f3341834f62e33cd4fb592d1e2929ca4a17`, main `f9d635d981b8afb2b3c771f0dd48fb6ca77b8244`. All 33 still hold at main.

## What differs from the verifier

- **19 are duplicates.** The verifier named nine. Most of the others repeat sentences that this round's late D6 judges already hold in another language or on the card. D6-s4-82 is #4527, D6-s5-83 is #4543 with D6-s5-05, and D6-s2-87 is #4531.
- **The lease arm of D6-s5-82 is void.** It answers `lease` for any script, one that needs none included. The one new sentence stands on my own number.
- **D6-s1-94 drops to low.** An unsaved edit survives the Escape that closes the view.
- D6-s1-83, s1-87, s5-81 and s6-83 are cut to the part no earlier record holds.

## Survivors: the 14 register rows

| id | ruling | severity | class | my number | goes to |
|---|---|---|---|---|---|
| D6-s1-82 | verified | medium | N-fixed-cycle-length | delivered over documented step: 0.5 at 30 min, 0.25 at 60 min; after 3 h at a constant command 0.729 (verify.py, re-run) | Carry: R12-SEAM-actuation-step |
| D6-s1-83 | weakened | medium | P2 | 5 learned quantities survive a successful restore; 3 of them are new to the register | Carry: R12-SEAM-learners-admission-F |
| D6-s1-84 | verified | medium | N-unreleased-hold | 9 of 9 moved actuators not written back on a Home Assistant stop | Carry: R12-SEAM-actuation-release-F |
| D6-s1-85 | verified | low | I5 | 10 actuators changed back on removal; the README names one kind | Carry: R12-TEXT-docs-mechanics |
| D6-s1-86 | verified | medium | I5 | 5.0 kW planned under a 3.68 kW entered fuse; 16 steps over it | Carry: R12-TEXT-docs-mechanics |
| D6-s1-87 | weakened | low | I5 | 7 sentences false; 6 count | Carry: R12-TEXT-docs-mechanics |
| D6-s1-88 | verified | medium | N-fixed-cycle-length | no house sample at 95, 100 or 120 min (7 at 90); sweep keeps 5 levels at 30 min, 3 at 60, 1 at 120; probe length wrong in 5 cells | Carry: R12-SEAM-learners-sysid-F |
| D6-s1-91 | verified | low | I5 | 2 of 2 start-up states differ: action 'unknown' at the baseline and None at main, steps 0 | Carry: R12-TEXT-docs-setup |
| D6-s1-94 | weakened | low | P2 | 3 of 3 ways to open the menu: one Escape closes the whole enlarged view | Carry: R12-SEAM-card-visual-F |
| D6-s1-95 | verified | low | N-dead-selector | 6 rows at 375 px, 5 to 8 rows at 320 to 414 px; the phone rule matches 0 elements in the open view | Carry: R12-SEAM-card-visual-F |
| D6-s1-96 | verified | low | I5 | 26 of 46 slots lie on a page other than the one the button names; 1 idle reason missing; 1 hint shown to a non-admin that does nothing | Carry: R12-TEXT-docs-mechanics |
| D6-s5-81 | weakened | low | I5 | 8 false rows; 3 are new | Carry: R12-TEXT-dev-docs |
| D6-s5-82 | weakened | low | I5 | 1 new sentence. By scope file: stress.py lease, harness_headers.py lease, open_meteo.py none | Carry: R12-TEXT-dev-docs |
| D6-s6-83 | weakened | low | I5 | 18 leaves omit a constraint the English states, 16 of them new; 17 leaves name a label the page does not show, 12 of them new | Carry: R12-TEXT-product-strings |

## Duplicates

| id | of | what it adds | goes to |
|---|---|---|---|
| D6-s1-81 | #4439 | nothing new; 0 of 4 texts refused at the head of #4809 | Carry: #4439 |
| D6-s1-89 | #4521 | one sentence: configuration.md:789 says the bare 35 degC hold is written above a lower ceiling; 30 is written under a 30 degC ceiling. Add it to the fix of #4521 | Carry: #4521 |
| D6-s1-90 | #4522 | nothing new | Carry: #4522 |
| D6-s1-92 | #4367 | nothing new | Carry: #4367 |
| D6-s1-93 | D6-s4-01 | the same statement in docs/dashboard-card.md:73; the pill still reads Fallback at main while boost writes the switch | Carry: R12-SEAM-card-visual-F |
| D6-s2-81 | D6-s11-14, D6-s6-13 | the English source of the sentence | Carry: R12-TEXT-product-strings |
| D6-s2-82 | D6-s11-14 | the English source of the sentence | Carry: R12-TEXT-product-strings |
| D6-s2-83 | D6-s10-01 | the full list of kept settings the text leaves out: 7 at the baseline, 14 at main (room source kinds and zones, combi tank flag and type, buffer volume) | Carry: R12-TEXT-product-strings |
| D6-s2-84 | #4444 | nothing new; fixed at the head of #4843, see runs/p4843_room_reset.txt | Carry: #4444 |
| D6-s2-85 | D6-s6-13, D6-s9-01 | the English source of the sentence | Carry: R12-TEXT-product-strings |
| D6-s2-86 | D6-s10-01, D6-s11-14, D6-s8-01, D6-s9-01 | the English source of both sentences | Carry: R12-TEXT-product-strings |
| D6-s2-87 | #4531 | the driven figure: 100 entered adds 100 to a EUR total | Carry: #4531 |
| D6-s4-81 | D6-s4-01 | it happens on the default install: 60 degC is recommended with covers_heaviest_window false, and on 3 of 5 tank sizes with all else default | Carry: R12-SEAM-card-visual-F |
| D6-s4-82 | #4527 | nothing new; the verifier did not name this issue | Carry: #4527 |
| D6-s5-83 | #4543, D6-s5-05, D6-s5-04 | nothing new; the verifier found no duplicate | Carry: #4543 |
| D6-s6-81 | D6-s6-05 | nothing new | Carry: R12-SEAM-money-settlement |
| D6-s6-82 | D6-s6-05 | nothing new; the 2000 is an extreme of a tiny surplus | Carry: R12-SEAM-money-settlement |
| D6-s7-81 | D6-s7-25 | nothing new | Carry: R12-TEXT-docs-setup |
| D6-s7-82 | #4539 | nothing new; also D6-s7-21. The further items marked by run.py only are in #4538 | Carry: #4539 |

## For the owner

- D6-s1-84 needs a choice: write the values back when Home Assistant stops, or correct the three passages that promise it.
- D6-s5-82 changes policy text, so the owner approves it before the merge.

## What placement needs

- Groups ending in `-F` are follow-ons, as the earlier r12 judges used them. The roster does not list them yet; their parents are merged or have an open pull request.
- R12-TEXT-card and R12-TEXT-tests-readme, which the verifier names, are not on the roster. I used R12-TEXT-docs-mechanics, which already owns docs/dashboard-card.md, and R12-TEXT-dev-docs.
- Two classes are new, N-fixed-cycle-length and N-dead-selector; `JUDGE.json` gives the nearest class and the difference. The finder's N-step-grid is about selector steps and does not fit D6-s1-82 or D6-s1-88.
- Open pull requests: #4809 fixes D6-s1-81. D6-s1-83 is not fixed at the head of #4843, nor D6-s1-82, s1-84 and s1-85 at #4854, nor D6-s1-88 at #4843 and #4855.

## Limits

- Items the finder marks `by run.py only` were not measured: configuration.md 404, 1788 and 319, dashboard-card.md 889, buffer_cooling_rate, D7.md, D8.md, D9.md and D10-criteria.md lines.
- The finder's 7 non-findings and its coverage counts were not judged.
- No live pump and no real Home Assistant was used; the stop in D6-s1-84 is the stub's, and the verifier read the released ConfigEntry code.
- The 12 names and 16 leaves of D6-s6-83 are counts after removing the rows I could match by key; #4532 may hold more of them.
- The survivors at main were not run against pull requests other than the four listed.

`leads` in `JUDGE.json` lists the finder's four leads, not judged. No security or privacy matter came up.

`REGISTER-ROWS.json` holds the rows for plan/r12. `harness/` holds my own checks. `runs/` holds the output, with the scratch path cut: `b_` is the baseline tree, `m_` main, `p<number>_` the head of that pull request. The first run of `p4843_findings2.txt` and `p4843_verify.txt` stops on a renamed function; `p4843_room_reset.txt` is the re-run.
