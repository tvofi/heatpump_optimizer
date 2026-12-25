The root cause of five faults released in v11.2.0: three edited settings that a learner owns (#4926, #4927, #4928) and the floor return notice (#4929, #4930). One document, no product change; the repairs belong to R12-OWNER-LEARNED-EDITS and R12-CLASS-CLOSE-PRODUCT part 4. It closes no issue.

**Answer.** One check of under a second would have caught the three learned settings together: edit every field of an options page with everything learned, load, and compare what the model runs on with what the edit asked for. Build it with the repair, as a P2 census; it is red on main until then. For the notice, one table in the repair's own test; two possible new rules are refused with their numbers.

| issue | cause | state |
|---|---|---|
| #4926 | the stored rate is restored without asking which configured rate it started from | (c): class P2 is barriered, its registry never held this fact |
| #4927 | one edit has two rules, on the page and in the action, and no text says so | (c): the same gap |
| #4928 | the learned share is restored onto settings it was not learned against | (a): no rule asked for the other seams when #86 was repaired |
| #4929 | the field was opened to radiators in its text, the limit behind it stayed a floor's | (c): the matrix was made and covered the label only |
| #4930 | the notice asks for the level alone, the use of the reading also for the pump's mode | (c): a test for it was green on a reading that cannot raise the notice |

## Head

06b41ffbb37e9d6f70649ea49dd13dced30893ae

## Mutation proof

The document holds the script. On the unchanged product, at the release and at main, it is red for eight settings in both houses and for two of five notice rows. With the rule "what was learned against the old value is not restored" put in front of the production loader the settings are green; with a hot-water run saying nothing, #4930's row is green. #4929's row stays red until `judge` knows the emitter, which its repair owes.

## Null control

- An unchanged option keeps the learned values (`dhw_cooling_rate`: a learned 0.42 stays).
- A floor loop at 26 °C raises nothing; a buffer return in a floor loop's field still raises the notice.
- The script prints how many settings it reached. Its first version reached one and was green for that reason; the count showed it.

## Figures

- The settings, the notice rows and the run time: the script in `dev/audit/rca/R12-learned-setting-faults.md`, run as its last section says.
- The cost test and its assumption (3 gate runs a merge) are in the document.

## Red checks

`none`: no check run exists for this head. Run here: `tests/layout.py` and `tests/md_tables.mjs`, both green. With the plain group markers this body was also checked against `handoff/audit-r12-roster`: 4 carries, 4 routed. The document is on `tests/closure.py`'s `INERT` list by its folder.

## Unpinned sites

`none`

## Forward-carry

- The nominal COP (`heat_pump_cop_nominal`) has the fault of #4928 and no issue: a learned correction of 1.15 stays on an edited value, on the page and through the action; the COP reads 15 % high when the user corrects it to what was learned. Control: with the correction not restored, the edit lands. `Carry: R12-OWNER-LEARNED-EDITS`. Carry: dismissed: R12-OWNER-LEARNED-EDITS is on the round 12 roster branch only, which this lint does not read, so its marker cannot resolve here; the orchestrator routes it
- The census is that group's to build with its repair, with the list taken from the options pages. Precondition: it asserts how many settings and learned readings it reached. `Carry: R12-OWNER-LEARNED-EDITS`. Carry: dismissed: R12-OWNER-LEARNED-EDITS is on the round 12 roster branch only, which this lint does not read, so its marker cannot resolve here; the orchestrator routes it
- The reset that #4927 proposes was measured against the present law for #86 and rejected (`dev/archive/backlog.md`: 116.4 against 27.1 points of error where each does harm; a value changed and changed back destroys a converged winter). The repair owes an answer to that case, and tvofi should see the numbers before the choice. `Carry: R12-OWNER-LEARNED-EDITS`. Carry: dismissed: R12-OWNER-LEARNED-EDITS is on the round 12 roster branch only, which this lint does not read, so its marker cannot resolve here; the orchestrator routes it
- The radiator row of the notice table is owed green by the repair, and whether standing water behind a stopped pump passes the limit was not measured. `Carry: R12-CLASS-CLOSE-PRODUCT`. Carry: dismissed: R12-CLASS-CLOSE-PRODUCT is on the round 12 roster branch only, which this lint does not read, so its marker cannot resolve here; the orchestrator routes it

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
